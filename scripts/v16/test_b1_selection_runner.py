"""End-to-end orchestration using invented sources/scores only."""
from common import *
import copy
import warnings
from dataclasses import asdict
import optuna
from b1_selection_runner import SelectionRunner,TrialUnavailable
from b1_selection_cv import BRANCHES
from b1_score_cache import hash_value,RUNTIME_PINS


def fixture():
    rows=[dict(sample_id=f'fake-{i}-{j}',source_id=f'fake-source-{i}',official_split='synthetic',
        attributes=['dark' if i%2 else 'comp']) for i in range(40) for j in range(2)]
    pins={r['sample_id']:{b:hash_value([r['sample_id'],b]) for b in ('X','V','S','C')} for r in rows}
    runtime={k:hash_value(k) for k in RUNTIME_PINS}
    runtime.update(support_frames=4096,sample_rate=44100,channels=2,pcm_subtype='PCM_16')
    folds=[]
    for outer in range(5):
        fit=[f'fake-source-{i}' for i in range(40) if (i//2)%5!=outer]
        held=[f'fake-source-{i}' for i in range(40) if (i//2)%5==outer]
        # Pairs contain one source per label, assigned together only for
        # balance; all waveform variants of a source always stay together.
        parts=[dict(fitting_sources=[s for j,s in enumerate(fit) if (j//2)%4!=inner],
                    held_out_sources=[s for j,s in enumerate(fit) if (j//2)%4==inner]) for inner in range(4)]
        folds.append(dict(outer_fold=outer,fitting_sources=fit,held_out_sources=held,inner_partitions=parts))
    return dict(rows=rows,folds=folds,input_pins=pins,runtime=runtime,
        scope='synthetic',protocol_sha256=hash_value('synthetic nested selection fixture'),include_clip=True)


class FakeProvider:
    def __init__(self):self.calls=[];self.unavailable_next=False;self.corrupt_next=False

    def __call__(self,rows,config,pins,runtime):
        self.calls.append(dict(sources=sorted({r['source_id'] for r in rows}),config=asdict(config)))
        if self.unavailable_next:
            self.unavailable_next=False
            raise TrialUnavailable('Deliberate unavailable fixture, not a real metric failure')
        scores={b:{} for b in BRANCHES};receipts={b:{} for b in BRANCHES}
        for r in rows:
            sid=r['sample_id'];attr=r['attributes'][0]
            offset=(int(hash_value(sid)[:4],16)/65535-.5)*.02
            scores['X'][sid]=dict(ssim=.75+offset,pq=6.9,kl=1.2,errors={attr:10.})
            scores['S'][sid]=dict(ssim=.6+offset,pq=7.5,kl=1.,errors={attr:1.})
            for branch in ('B1-0','B1-C'):
                a=config.alpha;gain=(.12 if branch=='B1-0' else .18)
                scores[branch][sid]=dict(ssim=.6+offset+a*(gain-.001*(config.time_width+config.frequency_width)),
                    pq=7.5-a*(.04 if branch=='B1-0' else .15),kl=1.+a*.02,
                    errors={attr:1.+a*(-.05 if branch=='B1-0' else .8)})
            for branch in BRANCHES:
                cfg=(dict(baseline=branch) if branch in ('X','S') else dict(config=asdict(config),resolved_variant=branch))
                render=dict(config_sha256=hash_value(cfg),
                    transform_inputs_sha256=hash_value({b:pins[sid][b] for b in ('X','V','S')}),
                    runtime_sha256=hash_value(runtime),pcm_sha256=hash_value([sid,'S' if config.alpha==0 and branch!='X' else branch]))
                metric=dict(render_receipt_sha256=hash_value(render),audio_pcm_sha256=render['pcm_sha256'],
                    clean_input_sha256=pins[sid]['C'],runtime_sha256=hash_value(runtime),score_sha256=hash_value(scores[branch][sid]))
                receipts[branch][sid]=dict(render=render,metric=metric)
        bundle=dict(schema=1,scope='synthetic',manifest_sha256=hash_value(rows),config=asdict(config),
            input_pins=pins,runtime=runtime,scores=scores,receipts=receipts)
        if self.corrupt_next:
            self.corrupt_next=False;bundle['scores']['B1-0'][rows[0]['sample_id']]['pq']+=.1
        return bundle


def main():
    ctx=launch('b1-selection-runner-controls',__file__,parameters=dict(scope='synthetic_only',
        official_audio_read=False,real_trials=0,nested_source_cv=True,interruption_injection=True))
    dest=OUT/'b1-selection-runner-controls';dest.mkdir()
    local=OUT/'local-only/b1-selection-runner-controls';local.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_selection_runner.py')))
    checks=[]
    def check(name,condition):checks.append(dict(name=name,passed=bool(condition)))
    def reject(name,call):
        try:call();ok=False
        except (ValueError,RuntimeError,InterruptedError):ok=True
        check(name,ok)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    args=fixture();provider=FakeProvider()
    with warnings.catch_warnings(record=True) as notices:
        warnings.simplefilter('always')
        full=SelectionRunner(local/'uninterrupted',provider=provider,**args)
        full.advance_fold(0,maximum_new_allocations=4)
        expected=copy.deepcopy(full.journal.state['slots']);full.close()
        p=FakeProvider();runner=SelectionRunner(local/'resumed',provider=p,**args)
        runner.advance_fold(0,maximum_new_allocations=3)
        original=runner.journal.store_result
        def interrupted(*a,**kw):
            original(*a,**kw);raise InterruptedError('Injected stop after durable result, before completion')
        runner.journal.store_result=interrupted
        reject('injected_interruption_surfaces',lambda:runner.advance_fold(0,maximum_new_allocations=1))
        check('interruption_retains_ready_result',runner.journal.counts()['pending']==1)
        runner.close();calls=len(p.calls)
        runner=SelectionRunner(local/'resumed',provider=p,**args)
        runner.advance_fold(0,maximum_new_allocations=0)
        check('stored_result_resume_does_not_rescore',len(p.calls)==calls)
        check('resumed_sequence_matches_uninterrupted',runner.journal.state['slots']==expected)
        check('provider_only_sees_outer_fitting_sources',all(set(c['sources'])==set(args['folds'][0]['fitting_sources']) for c in p.calls))
        for slot in runner.journal.state['slots']:
            payload=runner.read_artifact(slot['result']['evidence']['evaluation'])
            result=payload['evaluation']
            check(f'slot{slot["slot_id"]}_source_disjoint',all(set(f['fit']['fitting_sources']).isdisjoint(f['held_out_sources']) for f in result['folds']))
            check(f'slot{slot["slot_id"]}_two_variants_retained',result['summary']['samples']==64 and result['summary']['sources']==32)
        runner.close()
        p=FakeProvider();p.corrupt_next=True
        runner=SelectionRunner(local/'corrupt-provider',provider=p,**args)
        reject('untrusted_score_cache_stops_runner',lambda:runner.advance_fold(0,maximum_new_allocations=1))
        check('cache_error_leaves_same_intent_pending',runner.journal.counts()['allocated']==runner.journal.counts()['pending']==1)
        before=copy.deepcopy(runner.journal.state['slots'][0]);runner.close()
        runner=SelectionRunner(local/'corrupt-provider',provider=p,**args)
        runner.advance_fold(0,maximum_new_allocations=0)
        after=runner.journal.state['slots'][0]
        check('repaired_fixture_finishes_same_configuration',after['config']==before['config'] and after['slot_id']==before['slot_id'] and after['status']=='COMPLETE')
        runner.close()
        p=FakeProvider();p.unavailable_next=True
        runner=SelectionRunner(local/'budget',provider=p,**args)
        for fold in range(5):runner.advance_fold(fold,maximum_new_allocations=30)
        counts=runner.journal.counts()
        check('all_150_slots_counted',counts['allocated']==150 and counts['per_fold']==[30]*5)
        check('diagnosed_failure_not_replaced',counts['failed']==1 and counts['complete']==149)
        calls=len(p.calls)
        for fold in range(5):runner.advance_fold(fold,maximum_new_allocations=100)
        check('exhausted_budget_never_calls_provider',len(p.calls)==calls==150)
        check('all_completed_trials_have_four_constraints',all(len(s['result']['constraints'])==4 for s in runner.journal.state['slots'] if s['status']=='COMPLETE'))
        check('infeasible_trials_retained',any(any(v>0 for v in s['result']['constraints']) for s in runner.journal.state['slots'] if s['status']=='COMPLETE'))
        check('zero_real_trials_and_no_freeze',counts['real_trials']==0 and not (Path('FROZEN_SELECTION_v16.json')).exists())
        runner.close()
        reject('official_val_not_connected',lambda:SelectionRunner(local/'forbidden',provider=p,**dict(args,scope='official_val')))
        check('real_rejection_has_no_files',not (local/'forbidden').exists())
        changed=copy.deepcopy(args);changed['folds'][0]['inner_partitions'][0]['held_out_sources'].append(args['folds'][0]['held_out_sources'][0])
        reject('outer_source_cannot_enter_inner_fold',lambda:SelectionRunner(local/'bad-folds',provider=p,**changed))
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        synthetic_main_budget=counts,real_trials=0,new_scores=0,frozen_selection_created=False,
        warning_categories=sorted({w.category.__name__ for w in notices}))
    put(dest/'result.json',result)
    record(ctx,'v16_b1_selection_runner_controls',[dest/'intent.json',dest/'result.json'],status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}));assert result['status']=='PASS'


if __name__=='__main__':main()
