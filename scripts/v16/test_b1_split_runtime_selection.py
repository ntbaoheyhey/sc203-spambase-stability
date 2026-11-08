"""Real generated-waveform scores through all 150 synthetic CV allocations.

Two old generated signals have ten explicit identity aliases for plumbing only.
They are not independent observations, official trials or scientific evidence.
"""
from common import *
import copy
import importlib.metadata
import resource
import sys
import traceback
import warnings
from dataclasses import asdict
import optuna
from b1_budgeted_journal import BudgetSelectionRunner
from b1_study_budget import StudyBudget, FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM
from b1_remote_memory_provider import RemoteMemoryProvider
from b1_score_cache import hash_value
from b1_selection_transform import SelectionConfig
from b1_importance import report_journal


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else 'b1-split-runtime-selection-controls'
    if name not in ('b1-split-runtime-selection-controls', 'b1-split-runtime-selection-controls-v2'):
        raise ValueError('Only recorded initial attempt or import-order recovery allowed')
    ctx = launch(name, __file__, parameters=dict(
        scope='synthetic', source_identity_aliases=10, distinct_generated_signals=2,
        official_audio_read=False, real_trials=0, maximum_fixture_allocations=150,
        original_failure_preserved=True, environments_modified=False, new_gpu_hours=0))
    dest = OUT/name
    dest.mkdir()
    local = OUT/'local-only'/name
    existing = OUT/'local-only/b1-memory-selection-controls/execution'
    fixture_path = OUT/'b1-file-execution-controls/fixture.json'
    fixture = read(fixture_path)
    rows, aliases, folds = [], {}, []
    for i in range(10):
        source = fixture['rows'][i%2]
        rows.append(dict(sample_id=f'synthetic-cv-alias-{i}', source_id=f'synthetic-cv-source-{i}',
                         official_split='synthetic', attributes=source['attributes']))
        aliases[rows[-1]['sample_id']] = source['sample_id']
    for outer in range(5):
        fit = [r['source_id'] for i,r in enumerate(rows) if i//2 != outer]
        held = [r['source_id'] for i,r in enumerate(rows) if i//2 == outer]
        folds.append(dict(outer_fold=outer, fitting_sources=fit, held_out_sources=held,
            inner_partitions=[dict(fitting_sources=[s for i,s in enumerate(fit) if i//2 != inner],
                held_out_sources=[s for i,s in enumerate(fit) if i//2 == inner]) for inner in range(4)]))
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        prior_failure=artifact(OUT/'b1-budgeted-selection-controls/result.json'),
        import_order_diagnostic=artifact(OUT/'memory-binding-import-order/result.json') if name.endswith('-v2') else None,
        inherited_fixture=artifact(fixture_path), rows=rows, aliases=aliases, folds=folds,
        source_pins=[artifact('scripts/v16/'+name) for name in (
            'b1_memory_worker.py','b1_remote_memory_provider.py','b1_study_budget.py',
            'b1_budgeted_journal.py','b1_budgeted_selection.py','b1_selection_runner.py')]))
    checks, runner, provider, budget = [], None, None, None
    result = {}
    def check(name, ok):
        checks.append(dict(name=name, passed=bool(ok)))
        if not ok:
            raise AssertionError(name)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    try:
        budget = StudyBudget(local/'budget.lock', roots=dict(validation=[local, existing],
            fixed_test=[local.with_name('synthetic-unused-fixed-allocation')]),
            limits=dict(validation=VALIDATION_LIMIT, fixed_test=FIXED_LIMIT), headroom=HEADROOM, scope='synthetic')
        provider = RemoteMemoryProvider(budget=budget, directory=local/'provider',
            fixture=fixture_path, execution=existing, rows=rows, aliases=aliases)
        check('original_two_runtimes_preserved', optuna.__version__ == '4.5.0' and provider.worker_optuna == '4.9.0')
        put(dest/'runtime-binding.json', dict(selection_packages={p:importlib.metadata.version(p) for p in
            ('optuna','numpy','scipy','librosa','scikit-learn')}, metric_packages=provider.metric_packages,
            score_runtime=provider.runtime, provider_binding=provider.binding, environments_modified=False))
        old_stats = provider.request('stats')
        identity = provider(rows, SelectionConfig('route',0.,1,1,30), provider.pins, provider.runtime)
        new_stats = provider.request('stats')
        previous = read(OUT/'b1-memory-selection-controls/identity-bundle.json')
        check('rpc_reuses_existing_exact_scores_without_model_calls', new_stats['metric_calls'] == old_stats['metric_calls'] == 0 and
            all(identity['scores'][b][r['sample_id']] == previous['scores'][b][aliases[r['sample_id']]] for b in identity['scores'] for r in rows))
        args = dict(rows=rows, folds=folds, input_pins=provider.pins, runtime=provider.runtime,
                    provider=provider, scope='synthetic', include_clip=True, budget=budget,
                    protocol_sha256=hash_value(read(dest/'intent.json')))
        with warnings.catch_warnings(record=True) as notices:
            warnings.simplefilter('always')
            runner = BudgetSelectionRunner(local/'study', **args)
            runner.advance_fold(0, maximum_new_allocations=1)
            first_stats = provider.request('stats')
            check('inner_score_request_has_only_fitting_aliases',
                  set(first_stats['provider_calls'][-1]['sources']) == set(folds[0]['fitting_sources']))
            first = copy.deepcopy(runner.journal.state['slots'])
            runner.close()
            runner = BudgetSelectionRunner(local/'study', **args)
            runner.advance_fold(0, maximum_new_allocations=0)
            resumed = provider.request('stats')
            check('partial_study_resume_preserves_scores_and_slots', runner.journal.state['slots'] == first and
                  all(resumed[k] == first_stats[k] for k in ('metric_calls','renders','provider_calls')))
            for fold in range(5):
                for _ in range(3):
                    runner.advance_fold(fold, maximum_new_allocations=10)
                    stats = provider.request('stats')
                    print(json.dumps(dict(phase='generated-audio-CV', fold=fold,
                        counts=runner.journal.counts(), metric_calls=stats['metric_calls'])), flush=True)
            counts = runner.journal.counts()
            check('150_allocations_five_seeds_no_pending', counts['allocated'] == 150 and counts['per_fold'] == [30]*5 and counts['pending'] == 0)
            check('every_allocation_keeps_complete_or_fail_state', counts['complete']+counts['failed'] == 150)
            after_search = provider.request('stats')
            outer = [runner.evaluate_outer(f) for f in range(5)]
            held = [s for r in outer for s in r['evaluation']['held_out_sources']]
            check('heldout_partition_covers_each_alias_once', len(held) == len(set(held)) == 10)
            check('outer_choices_are_not_heldout_selections', all(not r['choice']['selection_uses_outer_scores'] for r in outer))
            final = runner.final_comparison()
            after_final = provider.request('stats')
            check('outer_final_reuses_generated_audio_scores', after_final['metric_calls'] == after_search['metric_calls'])
            check('final_comparison_does_not_consume_more_trials', runner.journal.counts() == counts and final['new_optuna_suggestions'] == 0)
            importance = report_journal(runner.journal)
            check('both_importance_methods_report_all_five_seeds', len(importance['folds']) == 5 and all(
                all(m in r for m in ('fanova','ped_anova')) for r in importance['folds']))
            config = SelectionConfig(**final['chosen_config']) if final['chosen_config'] else SelectionConfig('route',0.,1,1,30)
            retained = provider.request('retain', directory=str(local/'retained-fixture-artifact'),
                sample_id=fixture['rows'][0]['sample_id'], branch='B1-0', config=asdict(config))
            after_retention = provider.request('stats')
            check('retained_audio_matches_trial_without_rescoring', retained['all_float_and_pcm_hashes_match'] and
                  not retained['rescored'] and after_retention['metric_calls'] == after_search['metric_calls'])
            runner.close()
            runner = BudgetSelectionRunner(local/'study', **args)
            check('completed_resume_returns_identical_summary', runner.final_comparison() == final)
            after_resume = provider.request('stats')
            check('completed_resume_calls_no_provider_or_model', all(after_resume[k] == after_retention[k] for k in ('metric_calls','renders','provider_calls')))
        report = budget.report()
        check('whole_study_capacity_and_15GiB_headroom_fit', report['free_bytes'] >= report['required_free_bytes'] and report['headroom_bytes'] == HEADROOM)
        check('trial_audio_files_not_written', not any(p.suffix in ('.wav','.npy','.gz') for p in existing.rglob('*')))
        check('no_official_freeze_or_method_evidence', not final['frozen_selection_created'] and not Path('FROZEN_SELECTION_v16.json').exists() and provider.binding['independent_sources'] is False)
        for artifact_name,value in [('synthetic-final',final),('synthetic-importance',importance),('resource-report',report),
                ('retained-artifact',retained),('outer-procedure',dict(scope='synthetic',independent_sources=False,folds=outer)),
                ('worker-statistics',after_resume)]:
            put(dest/(artifact_name+'.json'),value)
        result = dict(status='PASS', checks=checks, total=len(checks), passed=len(checks),
            new_generated_scalar_PQ_calls=after_resume['metric_calls'], fixture_allocations=counts,
            distinct_generated_signals=2, source_aliases=10, independent_sources=False,
            official_audio_read=False, real_trials=0, new_gpu_hours=0, environments_modified=False,
            parent_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            worker_peak_rss_bytes=after_resume['peak_rss_bytes'], peak_is_not_music_estimate=True,
            original_gates_unchanged=True, original_failure_preserved=True,
            warning_categories=sorted({w.category.__name__ for w in notices}))
    except BaseException as exc:
        result = dict(status='FAIL', checks=checks, total=len(checks), passed=sum(c['passed'] for c in checks),
            error_type=type(exc).__name__, message=redact(str(exc)), traceback=redact(traceback.format_exc()),
            official_audio_read=False, real_trials=0, new_gpu_hours=0)
    finally:
        for item in (runner, provider, budget):
            if item is not None:
                item.close()
        result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_'+name.replace('-','_'), [p for p in sorted(dest.iterdir()) if p.is_file()],
               status=result['status'], split='synthetic_aliases_not_independent_sources', seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}),flush=True)
    assert result['status'] == 'PASS'


if __name__ == '__main__':
    main()
