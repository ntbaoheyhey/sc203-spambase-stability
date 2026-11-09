"""Analyze one complete official fixed-test campaign after original gates pass.

The public command has no alternate table, cohort, gate, seed or formula flag.
It does not render audio, call learned evaluators, or select a configuration.
Official numerical execution remains unverified until actual evidence exists.
"""
import fcntl
import json
import os
from pathlib import Path
import sys
import time
import traceback

from common import OUT, artifact, launch, now, read, record, redact, stop
from b1_official_plan import committed_json
from b1_official_controller import (RUN_ROOT, LOCAL_ROOT, prepare, verify_binding,
                                   committed_source, atomic_document, digest)
from b1_collected_evidence import EvidenceReader, verify_collection

DEST = OUT / 'b1-official-analysis'


def prepare_analysis():
    binding = prepare()  # Actual gates first; no numerical imports or data reads.
    verify_binding(binding)
    clip, clip_pin = committed_json(OUT / 'clip-audit-dtypefix/result.json')
    if clip['status'] != 'PASS' or any(r[support]['same_wav_abs_difference'] != 0
            for r in clip['records'] for support in ('common_support', 'original_support')):
        raise RuntimeError('Canonical clipping equivalence is not verified')
    pins = [clip_pin] + [committed_source('scripts/v16/' + n + '.py') for n in (
        'b1_official_analysis', 'b1_collected_evidence', 'b1_complete_analysis',
        'b1_analysis_contract', 'b1_aggregate_statistics', 'b1_statistics',
        'b1_decision_rules', 'target_guard', 'baseline_analysis', 'b1_report_export',
        'b1_group_cache', 'b1_authorized_protocol', 'b1_parallel_aggregates')]
    reader = EvidenceReader()
    saved = reader.document(artifact(RUN_ROOT / 'binding.json'))
    if saved != binding:
        raise RuntimeError('Controller identity differs from current committed protocol')
    runtime = reader.document(artifact(RUN_ROOT / 'runtime.json'))
    if runtime['controller_sha256'] != digest(binding):
        raise RuntimeError('Runtime was not bound to this official controller')
    for key, path in (
        ('scorer', LOCAL_ROOT / 'scores/binding.json'),
        ('renderer', LOCAL_ROOT / 'renders/binding.json'),
        ('campaign', LOCAL_ROOT / 'campaign/binding.json')):
        if reader.document(artifact(path)) != runtime[key]:
            raise RuntimeError('Runtime lineage differs from controller receipt')
    if runtime['renderer']['manifest'] != binding['plan']['rows']:
        raise RuntimeError('Official original identities differ')
    table_path = LOCAL_ROOT / 'campaign/tables.json'
    complete = []
    for path in sorted((RUN_ROOT / 'attempts').glob('*/result.json')):
        result = reader.document(artifact(path))
        if result['status'] == 'SCORES_COMPLETE_ANALYSIS_PENDING':
            if (result['output_identity'] != digest(binding) or
                    result['tables']['path'] != str(table_path) or
                    result['completed_samples'] != 1400 or result['expected_samples'] != 1400):
                raise RuntimeError('Completed attempt identity/count differs')
            reader.verify(result['tables'])
            complete.append(artifact(path))
    if not complete:
        raise RuntimeError('No completed official scoring receipt; partial campaigns cannot be analyzed')
    return binding, pins, reader, complete


def run():
    binding, sources, reader, completed = prepare_analysis()
    # The scoring controller lock prevents concurrent receipt changes.
    lock = (RUN_ROOT / '.controller.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        verify_binding(binding)
        DEST.mkdir(exist_ok=True)
        attempts=DEST/'attempts';attempts.mkdir(exist_ok=True)
        number=len(list(attempts.iterdir()))
        attempt=attempts/f'{number:04d}';attempt.mkdir()
        ctx = launch('b1-official-analysis-'+str(number), __file__, device='cpu-statistics',
            parameters=dict(seed=20261108, source_resamples=1000, threads=2,
                group_workers=4, threads_per_worker=2,
                scope='official_test', selection=False, new_metric_calls=0, new_gpu_hours=0))
        atomic_document(attempt / 'intent.json', dict(utc=now(), sources=sources,
            controller_binding=artifact(RUN_ROOT / 'binding.json'), completed_attempts=completed,
            parameters=ctx['parameters']))
        atomic_document(DEST/'binding.json',dict(sources=sources,
            controller_binding=artifact(RUN_ROOT/'binding.json'),parameters=ctx['parameters']))
        result = None
        cache = None
        try:
            tables, evidence = verify_collection(LOCAL_ROOT / 'campaign', LOCAL_ROOT / 'scores',
                LOCAL_ROOT / 'renders', scope='official_test', reader=reader)
            verify_binding(binding)
            if tables['manifest'] != binding['plan']['rows']:
                raise RuntimeError('Collected manifest differs from official protocol')
            atomic_document(attempt / 'collection-evidence.json', evidence)
            # Numerical imports occur after actual evidence checks, never before.
            from threadpoolctl import threadpool_limits
            from b1_complete_analysis import complete_analysis
            from b1_decision_rules import evaluate_rules
            from b1_report_export import export_report
            from b1_group_cache import GroupCache
            from b1_parallel_aggregates import precompute
            from baseline_analysis import frechet
            import importlib.metadata
            import platform
            atomic_document(DEST / 'statistical-runtime.json', dict(
                python=platform.python_version(), machine=platform.machine(),
                packages={name: importlib.metadata.version(name) for name in ('numpy', 'scipy', 'matplotlib')},
                threads=2, group_workers=4, threads_per_worker=2,
                seed=20261108, source_resamples=1000))
            cache=GroupCache(DEST/'groups',binding=dict(scope='official_test',
                tables=artifact(LOCAL_ROOT/'campaign/tables.json'),sources=sources,
                runtime=artifact(DEST/'statistical-runtime.json'),
                parameters=dict(include_clip=True,seed=20261108,source_resamples=1000)))
            summary = read(OUT / 'step0-summary/result.json')
            external = summary['parity']
            step0 = dict(status=summary['status'], ready_for_B1=summary['ready_for_B1'],
                expected=1400, completed=summary['samples'], lag_flagged_files=summary['lag_flags'],
                stochasticity_status=read(summary['vae_stochasticity']['path'])['status'])
            parity = dict(status=external['status'], samples=external['samples'],
                failed_checks=sum(external['failed_by_metric'].values()), relative_tolerance=1e-6)
            def checkpoint():
                verify_binding(binding)
                for pin in sources:
                    if artifact(pin['path']) != pin:
                        raise RuntimeError('Analysis implementation changed during computation')
            with threadpool_limits(limits=2):
                analysis = complete_analysis(tables['manifest'], tables['scores'], tables['embeddings'],
                    frechet, scope='official_test', include_clip=True,
                    step0=step0, parity=parity, checkpoint=checkpoint,aggregate_cache=cache,
                    aggregate_precompute=precompute)
            analysis['verified_collection'] = artifact(attempt / 'collection-evidence.json')
            analysis['controller_binding'] = artifact(RUN_ROOT / 'binding.json')
            checkpoint()
            decisions = evaluate_rules(analysis, scope='official_test')
            atomic_document(attempt / 'analysis.json', analysis)
            atomic_document(attempt / 'decisions.json', decisions)
            exported = export_report(attempt / 'report', analysis, decisions, tables)
            checkpoint()
            result = dict(status='COMPLETE_PENDING_VISUAL_QA', scientific_verdict=decisions['scientific_verdict'],
                table=artifact(LOCAL_ROOT / 'campaign/tables.json'), exports=exported,
                analysis=artifact(attempt / 'analysis.json'), decisions=artifact(attempt / 'decisions.json'),
                collection=artifact(attempt / 'collection-evidence.json'),
                statistical_runtime=artifact(DEST / 'statistical-runtime.json'),
                metric_calls=0, model_calls=0, new_gpu_hours=0, selection_performed=False)
        except BaseException as exc:
            result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
                error_type=type(exc).__name__, error=redact(str(exc)),
                traceback=redact(traceback.format_exc()), scientific_verdict=None,
                metric_calls=0, model_calls=0, new_gpu_hours=0)
            raise
        finally:
            result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
            if cache is not None:
                result.update(groups_computed=cache.computed,groups_reused=cache.reused)
                cache.close()
            atomic_document(attempt / 'result.json', result)
            record(ctx, 'v16_official_fixed_analysis_'+str(number), [attempt / 'intent.json', attempt / 'result.json'],
                status=result['status'], split='official_test', seed=20261108)
        return result
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()


def main():
    if len(sys.argv) != 1:
        print(json.dumps(dict(status='REFUSED', error='No alternate paths or gate overrides accepted')))
        return 3
    try:
        result = run()
    except (RuntimeError, ValueError, InterruptedError) as exc:
        print(json.dumps(dict(status='REFUSED_OR_FAILED', error=redact(str(exc)), scientific_verdict=None)))
        return 3
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
