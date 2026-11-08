"""Synthetic-only outer selection, fixed-union final fit and interruption controls."""
from common import *
import copy
import shutil
import warnings
import optuna
from b1_selection_runner import SelectionRunner
from b1_score_cache import hash_value
from test_b1_selection_runner import fixture, FakeProvider


class ChangedHeldOut(FakeProvider):
    def __init__(self,sources):super().__init__();self.sources=set(sources)
    def __call__(self,rows,config,pins,runtime):
        bundle=super().__call__(rows,config,pins,runtime)
        for row in rows:
            if row['source_id'] not in self.sources:continue
            for branch in ('B1-0','B1-C'):
                bundle['scores'][branch][row['sample_id']]['pq']=0.
                bundle['receipts'][branch][row['sample_id']]['metric']['score_sha256']=hash_value(bundle['scores'][branch][row['sample_id']])
        return bundle


class NoGain(FakeProvider):
    def __call__(self,rows,config,pins,runtime):
        bundle=super().__call__(rows,config,pins,runtime)
        for row in rows:
            for branch in ('B1-0','B1-C'):
                bundle['scores'][branch][row['sample_id']]=copy.deepcopy(bundle['scores']['S'][row['sample_id']])
                bundle['receipts'][branch][row['sample_id']]['metric']['score_sha256']=hash_value(bundle['scores'][branch][row['sample_id']])
        return bundle


def main():
    ctx=launch('b1-outer-final-controls',__file__,parameters=dict(scope='synthetic_only',real_trials=0,
        official_audio_read=False,main_trial_allocations=150,fallback_fixture_allocations=30,
        final_comparison_adds_suggestions=False))
    dest=OUT/'b1-outer-final-controls';dest.mkdir()
    local=OUT/'local-only/b1-outer-final-controls';local.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],implementation=artifact('scripts/v16/b1_selection_runner.py')))
    checks=[]
    def check(name,condition):checks.append(dict(name=name,passed=bool(condition)))
    def reject(name,call):
        try:call();ok=False
        except (ValueError,RuntimeError,InterruptedError):ok=True
        check(name,ok)
    args=fixture();p=FakeProvider();p.unavailable_next=True
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    with warnings.catch_warnings(record=True) as notices:
        warnings.simplefilter('always')
        runner=SelectionRunner(local/'campaign',provider=p,**args)
        runner.advance_fold(0,maximum_new_allocations=1)
        reject('partial_budget_cannot_choose_outer',lambda:runner.evaluate_outer(0))
        before=runner.journal.counts();original_stop=runner._check_stop
        def stop_fixture():raise InterruptedError('Injected STOP predicate; no real STOP file written')
        runner._check_stop=stop_fixture
        reject('stop_predicate_blocks_next_allocation',lambda:runner.advance_fold(0))
        check('stop_does_not_consume_or_replace_slot',runner.journal.counts()==before)
        runner._check_stop=original_stop
        for f in range(5):runner.advance_fold(f)
        trial_count=runner.journal.counts();journal_bytes=runner.journal.path.read_bytes()
        check('main_budget_retains_failed_slot',trial_count['allocated']==150 and trial_count['failed']==1)
        reject('final_fit_cannot_precede_outer_evaluation',runner.final_comparison)
        # Clone only generated fake fixtures. The source study is immutable;
        # perturbing outer held-out values must leave its inner choice unchanged.
        runner.close();shutil.copytree(local/'campaign',local/'perturbed')
        runner=SelectionRunner(local/'campaign',provider=p,**args)
        baseline_outer=runner.evaluate_outer(0)
        changed=SelectionRunner(local/'perturbed',provider=ChangedHeldOut(args['folds'][0]['held_out_sources']),**args)
        altered_outer=changed.evaluate_outer(0)
        check('held_out_PQ_cannot_change_choice',baseline_outer['choice']==altered_outer['choice'])
        check('held_out_failure_reported_without_refit',not altered_outer['evaluation']['summary']['feasible'])
        check('held_out_change_cannot_change_training_route_or_normalizer',baseline_outer['evaluation']['fit']==altered_outer['evaluation']['fit'])
        changed.close()
        calls=len(p.calls);check('outer_repeat_returns_same_result',runner.evaluate_outer(0)==baseline_outer)
        check('outer_repeat_does_not_call_provider',len(p.calls)==calls)
        for f in range(1,5):runner.evaluate_outer(f)
        outer=[runner._read_index(f'outer-{f}-result.json') for f in range(5)]
        held=[s for r in outer for s in r['evaluation']['held_out_sources']]
        check('outer_held_out_sources_exactly_once',len(held)==len(set(held))==40)
        check('outer_results_keep_both_variants',sum(r['evaluation']['summary']['samples'] for r in outer)==80)
        check('choices_precede_full_source_provider',all((local/'campaign'/f'outer-{f}-intent.json').exists() for f in range(5)))
        final=runner.final_comparison()
        check('final_has_nontrivial_synthetic_selection',final['status']=='SYNTHETIC_SELECTION' and final['validation_summary']['delta_ssim']>0)
        check('fixed_union_includes_failed_sampled_config',final['sampled_unique_configurations']==final['evaluated']==150)
        check('final_does_not_change_trial_budget',runner.journal.counts()==trial_count and runner.journal.path.read_bytes()==journal_bytes)
        check('final_normalizers_fit_only_invented_validation_sources',set(final['final_fitting']['fitting_sources'])=={r['source_id'] for r in args['rows']})
        check('final_is_not_independent_generalization_estimate',final['independent_generalization_estimate'] is False)
        check('no_frozen_real_selection_created',final['frozen_selection_created'] is False and not Path('FROZEN_SELECTION_v16.json').exists())
        calls=len(p.calls);runner.close()
        runner=SelectionRunner(local/'campaign',provider=p,**args)
        check('final_resume_is_identical',runner.final_comparison()==final)
        check('final_resume_does_not_rescore',len(p.calls)==calls)
        runner.close()
        fallback=SelectionRunner(local/'no-gain',provider=NoGain(),**args)
        fallback.advance_fold(0)
        result=fallback.evaluate_outer(0)
        check('no_positive_gain_falls_back_to_S',result['choice']['status']=='SONICMASTER_FALLBACK' and result['choice']['slot_id'] is None)
        check('fallback_has_exact_zero_held_out_delta',result['evaluation']['summary']['delta_ssim']==result['evaluation']['summary']['delta_pq']==0)
        fallback.close()
    put(dest/'synthetic-selection-summary.json',final)
    put(dest/'outer-procedure-summary.json',dict(scope='synthetic_only_not_scientific_evidence',
        folds=[dict(fold=i,status=r['choice']['status'],summary=r['evaluation']['summary']) for i,r in enumerate(outer)]))
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        real_trials=0,new_scores=0,frozen_selection_created=False,main_synthetic_budget=trial_count,
        warning_categories=sorted({w.category.__name__ for w in notices}))
    put(dest/'result.json',result)
    record(ctx,'v16_b1_outer_final_controls',[dest/'intent.json',dest/'result.json',
        dest/'synthetic-selection-summary.json',dest/'outer-procedure-summary.json'],status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}));assert result['status']=='PASS'


if __name__=='__main__':main()
