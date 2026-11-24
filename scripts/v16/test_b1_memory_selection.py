"""Actual generated-signal validation of bounded memory scoring and retention."""
from common import *
import copy
import traceback
import torch
from threadpoolctl import threadpool_limits
from b1_memory_selection import MemorySelection
from b1_score_cache import hash_value
from b1_selection_transform import SelectionConfig
from pq_baseline_audit import prepare_model
from lossless_float_archive import decode_verified


def main():
    ctx = launch('b1-memory-selection-controls', __file__, parameters=dict(
        scope='synthetic', seed=20261108, threads=2, support_frames=131072,
        official_audio_read=False, real_trials=0, new_gpu_hours=0))
    dest = OUT/'b1-memory-selection-controls'
    dest.mkdir()
    local = OUT/'local-only/b1-memory-selection-controls'
    local.mkdir()
    checks, engine, result = [], None, {}
    limits = threadpool_limits(limits=2)
    torch.set_num_threads(2)
    torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    fixture_path = OUT/'b1-file-execution-controls/fixture.json'
    fixture = read(fixture_path)
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        fixture=artifact(fixture_path), implementation=artifact('scripts/v16/b1_memory_selection.py'),
        retention_policy=artifact(DOCS/'WS5_STREAMING_RETENTION.md'),
        prior_file_scores=artifact(OUT/'b1-file-execution-controls/candidate-bundle.json')))
    def check(name, condition):
        checks.append(dict(name=name, passed=bool(condition)))
    def reject(name, fn):
        try:
            fn()
            ok = False
        except (RuntimeError, ValueError, BlockingIOError, FileExistsError):
            ok = True
        check(name, ok)
    try:
        predictor, coverage = prepare_model()
        put(dest/'model-coverage.json', coverage)
        kwargs = dict(rows=fixture['rows'], paths=fixture['paths'], input_pins=fixture['input_pins'],
            predictor=predictor, model_coverage=coverage, support_frames=131072, scope='synthetic')
        reject('official_scope_refused', lambda: MemorySelection(local/'never-official', **dict(kwargs, scope='official_val')))
        check('official_refusal_creates_nothing', not (local/'never-official').exists())
        engine = MemorySelection(local/'execution', **kwargs)
        reject('second_writer_refused', lambda: MemorySelection(local/'execution', **kwargs))
        identity = SelectionConfig('route', 0., 1, 1, 30)
        config = SelectionConfig('route', .5, 3, 5, 10)
        identity_bundle, _ = engine.bundle(identity)
        check('identity_four_unique_scores', engine.metric_calls == 4)
        previous_identity = read(OUT/'b1-file-execution-controls/identity-bundle.json')
        check('all_identity_scores_match_prior_file_execution', identity_bundle['scores'] == previous_identity['scores'])
        bundle, lineage = engine.bundle(config)
        check('candidate_adds_four_unique_scores', engine.metric_calls == 8)
        previous = read(OUT/'b1-file-execution-controls/candidate-bundle.json')
        check('all_candidate_scores_match_prior_file_execution', bundle['scores'] == previous['scores'])
        check('all_pcm_hashes_match_prior_file_exports', all(
            bundle['receipts'][b][r['sample_id']]['render']['pcm_sha256'] ==
            previous['receipts'][b][r['sample_id']]['render']['pcm_sha256']
            for b in bundle['receipts'] for r in fixture['rows']))
        check('trial_audio_files_never_written', not any(
            p.suffix in ('.wav', '.npy', '.gz') for p in (local/'execution').rglob('*')))
        sid = fixture['rows'][0]['sample_id']
        retained = engine.retain(local/'retained-chosen-fixture', sid, 'B1-C', config)
        check('retaining_does_not_rescore', engine.metric_calls == 8 and not retained['rescored'])
        floats = read(retained['floats']['path'])
        restored = decode_verified(floats['archive']['path'], floats)
        original_render = read(retained['original_render']['path'])
        check('retained_float_hash_matches_trial', floats['uncompressed_sha256'] == original_render['float_sha256'])
        check('retained_pcm_hash_matches_trial', retained['audio']['sha256'] == original_render['pcm_sha256'])
        check('retained_shape_and_dtype', list(restored.shape) == original_render['shape'] and restored.dtype.str == original_render['dtype'])
        direct = predictor.forward([dict(path=retained['audio']['path'])])[0]
        check('file_api_equals_memory_tensor_PQ', direct['PQ'] == bundle['scores']['B1-C'][sid]['pq'])
        metric_path = Path(lineage['executions'][-1]['metric']['path'])
        completion = metric_path.with_name('complete.json')
        completion_raw = completion.read_bytes()
        (local/'retained_completion_before_interruption.json').write_bytes(completion_raw)
        completion.unlink()  # Synthetic crash injection; original bytes retained above.
        engine.close()
        engine = MemorySelection(local/'execution', **kwargs)
        reopened, reopen_lineage = engine.bundle(config)
        check('resume_reuses_scores_without_transform', reopened == bundle and engine.metric_calls == 0 and engine.renders == 0)
        check('durable_score_completes_without_call', completion.read_bytes() == completion_raw and
            all(not r['metric_called'] for r in reopen_lineage['executions']))
        original = metric_path.read_bytes()
        changed = read(metric_path)
        changed['scores']['pq'] += 1
        metric_path.write_text(json.dumps(changed))
        try:
            reject('changed_score_refused', lambda: engine.bundle(config))
        finally:
            metric_path.write_bytes(original)
        rp = Path(retained['original_render']['path'])
        original = rp.read_bytes()
        changed = read(rp)
        changed['float_sha256'] = '0'*64
        rp.write_text(json.dumps(changed))
        try:
            reject('changed_float_receipt_refused', lambda: engine.bundle(config))
            reject('changed_float_refuses_retention', lambda: engine.retain(local/'never-retain', sid, 'B1-C', config))
            check('failed_reconstruction_created_no_artifact', not (local/'never-retain').exists())
        finally:
            rp.write_bytes(original)
        original_input = Path(fixture['paths'][sid]['X']).read_bytes()
        Path(fixture['paths'][sid]['X']).write_bytes(original_input+b'test-corruption')
        try:
            reject('changed_input_refused_on_cache_hit', lambda: engine.bundle(config))
        finally:
            Path(fixture['paths'][sid]['X']).write_bytes(original_input)
        torch.set_num_threads(1)
        try:
            reject('changed_thread_setting_refused', lambda: engine.bundle(config))
        finally:
            torch.set_num_threads(2)
        ambiguous = SelectionConfig('route', .75, 3, 5, 10)
        _, _, _, pending_render, pending_path = engine.materialize(sid, 'B1-0', ambiguous)
        request = dict(audio=pending_render['pcm_sha256'], clean=fixture['input_pins'][sid]['C'],
            attributes=fixture['rows'][0]['attributes'], runtime=hash_value(engine.runtime))
        pending = engine.directory/'metrics'/hash_value(request)
        pending.mkdir()
        engine.write(pending/'intent.json', dict(utc=now(), request=request, synthetic_interruption=True))
        reject('ambiguous_metric_never_reinvoked', lambda: engine.bundle(ambiguous))
        check('no_model_calls_after_resume', engine.metric_calls == 0)
        check('external_parity_not_claimed', lineage['external_parity_verified'] is False)
        put(dest/'identity-bundle.json', identity_bundle)
        put(dest/'candidate-bundle.json', bundle)
        put(dest/'lineage.json', lineage)
        put(dest/'runtime-binding.json', engine.binding)
        put(dest/'retained-artifact.json', retained)
        metadata = [p for p in engine.directory.rglob('*') if p.is_file()]
        result = dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            checks=checks, total=len(checks), passed=sum(c['passed'] for c in checks),
            unique_scalar_and_pq_calls=8, additional_PQ_file_repeat=1,
            durable_execution_bytes=sum(p.stat().st_size for p in metadata),
            largest_metadata_file_bytes=max(p.stat().st_size for p in metadata),
            actual_generated_signal_execution=True, intermediate_audio_files_created=0,
            source_audio_preserved=True, official_audio_read=False, real_trials=0,
            new_gpu_hours=0, external_parity_verified=False)
    except BaseException as exc:
        result = dict(status='FAIL', checks=checks, total=len(checks),
            passed=sum(c['passed'] for c in checks), error_type=type(exc).__name__,
            message=redact(str(exc)), traceback=redact(traceback.format_exc()),
            official_audio_read=False, real_trials=0, new_gpu_hours=0)
    finally:
        if engine is not None:
            engine.close()
        result.update(utc=now(), wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json', result)
        record(ctx, 'v16_b1_memory_selection_controls',
            [p for p in sorted(dest.iterdir()) if p.is_file()], status=result['status'],
            split='generated_synthetic_audio', seed=20261108)
    print(json.dumps({k: v for k, v in result.items() if k not in ('checks', 'traceback')}), flush=True)
    assert result['status'] == 'PASS'


if __name__ == '__main__':
    main()
