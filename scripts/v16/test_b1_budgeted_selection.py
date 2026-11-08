"""End-to-end synthetic audio/CV integration; no independent-source evidence."""
from common import *
import copy
import resource
import traceback
import warnings
import torch
import optuna
from threadpoolctl import threadpool_limits
from b1_budgeted_selection import BudgetMemorySelection, BudgetSelectionRunner, MemoryProvider
from b1_study_budget import StudyBudget, FIXED_LIMIT, VALIDATION_LIMIT, HEADROOM
from b1_selection_transform import SelectionConfig
from b1_score_cache import hash_value
from b1_importance import report_journal
from pq_baseline_audit import prepare_model


def main():
    ctx = launch('b1-budgeted-selection-controls', __file__, parameters=dict(
        scope='synthetic', source_identity_aliases=10, distinct_generated_signals=2,
        official_audio_read=False, real_trials=0, maximum_fixture_allocations=150,
        seed_policy='unchanged five journal seeds', threads=2, new_gpu_hours=0))
    dest = OUT/'b1-budgeted-selection-controls'
    dest.mkdir()
    local = OUT/'local-only/b1-budgeted-selection-controls'
    existing = OUT/'local-only/b1-memory-selection-controls/execution'
    fixture = read(OUT/'b1-file-execution-controls/fixture.json')
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        prior_execution=artifact(existing/'binding.json'),
        implementations=[artifact('scripts/v16/'+p) for p in (
            'b1_study_budget.py', 'b1_budgeted_selection.py', 'b1_selection_runner.py')],
        no_new_independent_sources=True, original_scientific_gates_closed=True))
    checks, engine, budget, runner = [], None, None, None
    result = {}
    def check(name, ok):
        checks.append(dict(name=name, passed=bool(ok)))
        if not ok:
            raise AssertionError(name)
    def reject(name, fn):
        try:
            fn()
        except (ValueError, RuntimeError, BlockingIOError):
            check(name, True)
        else:
            check(name, False)
    limits = threadpool_limits(limits=2)
    torch.set_num_threads(2)
    torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    try:
        roots = dict(validation=[local, existing], fixed_test=[local.with_name('synthetic-unused-fixed-allocation')])
        kwargs = dict(roots=roots, limits=dict(validation=VALIDATION_LIMIT, fixed_test=FIXED_LIMIT),
                      headroom=HEADROOM, scope='synthetic')
        reject('official_budget_scope_creates_nothing', lambda: StudyBudget(local/'never-official.lock', **dict(kwargs, scope='official_val')))
        check('official_scope_did_not_create_directory', not local.exists())
        budget = StudyBudget(local/'budget.lock', **kwargs)
        reject('second_study_writer_refused', lambda: StudyBudget(local/'budget.lock', **kwargs))
        reject('outside_output_root_refused', lambda: budget.before_write('validation', OUT/'outside.json', 1))
        reject('category_overrun_refused_before_write', lambda: budget.before_write('validation', local/'never-big.json', VALIDATION_LIMIT+1))
        actual_free = budget.free
        budget.free = lambda: HEADROOM-1
        reject('external_disk_pressure_stops_writes', lambda: budget.before_write('validation', local/'never-low.json', 1))
        budget.free = actual_free
        check('rejected_writes_leave_no_artifact', not (local/'never-big.json').exists() and not (local/'never-low.json').exists())
        predictor, model = prepare_model()
        engine_kwargs = dict(rows=fixture['rows'], paths=fixture['paths'], input_pins=fixture['input_pins'],
            predictor=predictor, model_coverage=model, support_frames=131072, scope='synthetic', budget=budget)
        engine = BudgetMemorySelection(existing, **engine_kwargs)
        rows, aliases, folds = [], {}, []
        for i in range(10):
            source = fixture['rows'][i%2]
            row = dict(sample_id=f'synthetic-cv-alias-{i}', source_id=f'synthetic-cv-source-{i}',
                       official_split='synthetic', attributes=source['attributes'])
            rows.append(row)
            aliases[row['sample_id']] = source['sample_id']
        for outer in range(5):
            fit = [r['source_id'] for i, r in enumerate(rows) if i//2 != outer]
            held = [r['source_id'] for i, r in enumerate(rows) if i//2 == outer]
            parts = [dict(fitting_sources=[s for i, s in enumerate(fit) if i//2 != inner],
                          held_out_sources=[s for i, s in enumerate(fit) if i//2 == inner]) for inner in range(4)]
            folds.append(dict(outer_fold=outer, fitting_sources=fit, held_out_sources=held, inner_partitions=parts))
        provider = MemoryProvider(engine, rows=rows, identities=aliases, directory=local/'provider', budget=budget)
        identity = provider(rows, SelectionConfig('route', 0., 1, 1, 30), provider.pins, engine.runtime)
        previous = read(OUT/'b1-memory-selection-controls/identity-bundle.json')
        check('prior_scores_reused_without_metric_calls', engine.metric_calls == 0 and engine.renders == 0)
        check('alias_scores_equal_existing_two_signal_scores', all(
            identity['scores'][b][r['sample_id']] == previous['scores'][b][aliases[r['sample_id']]]
            for b in identity['scores'] for r in rows))
        args = dict(rows=rows, folds=folds, input_pins=provider.pins, runtime=engine.runtime,
                    provider=provider, scope='synthetic', include_clip=True, budget=budget,
                    protocol_sha256=hash_value(dict(purpose='generated-audio integration only', fixture=ctx['parameters'])))
        runner = BudgetSelectionRunner(local/'study', **args)
        provider.calls.clear()
        runner.advance_fold(0, maximum_new_allocations=1)
        check('inner_provider_receives_only_fitting_source_aliases',
              len(provider.calls) == 1 and set(provider.calls[0]['sources']) == set(folds[0]['fitting_sources']))
        before = copy.deepcopy(runner.journal.state['slots'])
        before_calls = (engine.metric_calls, engine.renders, len(provider.calls))
        runner.close()
        runner = BudgetSelectionRunner(local/'study', **args)
        runner.advance_fold(0, maximum_new_allocations=0)
        check('real_audio_scores_resume_without_calls', before == runner.journal.state['slots'] and
              before_calls == (engine.metric_calls, engine.renders, len(provider.calls)))
        with warnings.catch_warnings(record=True) as notices:
            warnings.simplefilter('always')
            for fold in range(5):
                for _ in range(3):
                    runner.advance_fold(fold, maximum_new_allocations=10)
                    print(json.dumps(dict(phase='generated-CV-integration', fold=fold,
                        counts=runner.journal.counts(), metric_calls=engine.metric_calls)), flush=True)
                budget.audit()
        counts = runner.journal.counts()
        check('full_fixture_budget_exactly_150_across_five_seeds', counts['allocated'] == 150 and counts['per_fold'] == [30]*5 and counts['pending'] == 0)
        check('all_scores_complete_or_explicit_fail', counts['complete']+counts['failed'] == 150)
        metric_count = engine.metric_calls
        outer = [runner.evaluate_outer(f) for f in range(5)]
        held = [s for r in outer for s in r['evaluation']['held_out_sources']]
        check('heldout_identity_partition_exactly_once', len(held) == len(set(held)) == 10)
        check('outer_selection_does_not_use_heldout_scores', all(not r['choice']['selection_uses_outer_scores'] for r in outer))
        final = runner.final_comparison()
        check('outer_final_reuses_all_generated_waveform_scores', engine.metric_calls == metric_count)
        check('final_comparison_allocates_no_new_trials', runner.journal.counts() == counts and final['new_optuna_suggestions'] == 0)
        check('synthetic_summary_has_no_real_freeze', not final['frozen_selection_created'] and not Path('FROZEN_SELECTION_v16.json').exists())
        importance = report_journal(runner.journal)
        check('both_importance_methods_report_each_seed', len(importance['folds']) == 5 and all(
            all(m in r for m in ('fanova', 'ped_anova')) for r in importance['folds']))
        config = SelectionConfig(**final['chosen_config']) if final['chosen_config'] else SelectionConfig('route', 0., 1, 1, 30)
        retained = engine.retain(local/'retained-fixture-artifact', fixture['rows'][0]['sample_id'], 'B1-0', config)
        check('artifact_reconstruction_keeps_trial_hashes', retained['all_float_and_pcm_hashes_match'] and not retained['rescored'])
        check('retention_never_adds_metric_calls', engine.metric_calls == metric_count)
        before_calls = (engine.metric_calls, engine.renders, len(provider.calls))
        runner.close()
        runner = BudgetSelectionRunner(local/'study', **args)
        check('complete_study_resume_is_identical', runner.final_comparison() == final)
        check('complete_study_resume_repeats_no_provider_transform_or_metric',
              before_calls == (engine.metric_calls, engine.renders, len(provider.calls)))
        report = budget.report()
        check('both_allocation_envelopes_remain_reserved', report['free_bytes'] >= report['required_free_bytes'] and report['headroom_bytes'] == HEADROOM)
        check('intermediate_audio_not_written', not any(p.suffix in ('.wav', '.npy', '.gz') for p in existing.rglob('*')))
        put(dest/'provider-binding.json', provider.binding)
        put(dest/'study-counts.json', counts)
        put(dest/'synthetic-final.json', final)
        put(dest/'synthetic-importance.json', importance)
        put(dest/'resource-report.json', report)
        put(dest/'retained-artifact.json', retained)
        put(dest/'outer-procedure.json', dict(scope='synthetic', independent_sources=False, folds=outer))
        result = dict(status='PASS', checks=checks, total=len(checks), passed=len(checks),
            new_generated_scalar_PQ_calls=metric_count, renders=engine.renders,
            actual_generated_waveforms=2, source_aliases=10, aliases_are_independent=False,
            fixture_allocations=counts, peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            peak_is_generated_fixture_not_music=True, official_audio_read=False, real_trials=0,
            new_gpu_hours=0, official_freeze_created=False, gates_unchanged=True)
    except BaseException as exc:
        result = dict(status='FAIL', checks=checks, total=len(checks), passed=sum(c['passed'] for c in checks),
            error_type=type(exc).__name__, message=redact(str(exc)), traceback=redact(traceback.format_exc()),
            official_audio_read=False, real_trials=0, new_gpu_hours=0)
    finally:
        for item in (runner, engine, budget):
            if item is not None:
                item.close()
        result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json', result)
        record(ctx, 'v16_b1_budgeted_selection_controls', [p for p in sorted(dest.iterdir()) if p.is_file()],
               status=result['status'], split='generated_synthetic_audio_not_independent_sources', seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}), flush=True)
    assert result['status'] == 'PASS'


if __name__ == '__main__':
    main()
