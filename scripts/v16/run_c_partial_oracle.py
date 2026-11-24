"""Execute the committed21-source partial-EQ oracle, isolated from B1 studies."""
from common import *
import math
import traceback


def main():
    stop()
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime-repair', action='store_true')
    args = parser.parse_args()
    name = 'c-partial-oracle'
    if args.runtime_repair:
        previous = read(OUT / 'c-partial-oracle/result.json')
        if (previous.get('status') != 'FAIL' or
                previous.get('error') != "No module named 'torch'" or
                previous.get('completed_samples') != 0 or
                any(previous.get('calls', {}).values()) or
                set(previous.get('calls', {})) != {'new_scalar_pq', 'reused_scalar_pq', 'supplementary', 'controls'} or
                (OUT / 'c-partial-oracle/score-intents').exists()):
            raise RuntimeError('Runtime repair requires the diagnosed pre-metric import failure')
        name = 'c-partial-oracle-runtime-repair'
    from b1_official_plan import committed_json
    from b1_official_controller import committed_source
    from b1_authorized_protocol import require_execution_gates
    plan, plan_pin = committed_json(OUT / 'c-partial-oracle-plan/plan.json')
    require_execution_gates()
    assert artifact(plan['protocol']['path']) == plan['protocol']
    sources = [committed_source('scripts/v16/' + n + '.py') for n in
        ('run_c_partial_oracle', 'operator_provenance_val', 'upstream_runtime',
         'pq_baseline_audit', 'b1_val_memory', 'b1_streaming_scores', 'lossless_float_archive')]
    assert artifact(plan['operator_records']['path']) == plan['operator_records']
    assert artifact(plan['engine_binding']['path']) == plan['engine_binding']
    guard = mutex('c-partial-oracle')
    from b1_realized_storage import RealizedSavings, allocation
    savings = RealizedSavings()
    dest = OUT / name; local = OUT / 'local-only' / name
    def resources():
        stop(); used = allocation(list(dict.fromkeys([
            dest, local, OUT / 'c-partial-oracle', OUT / 'local-only/c-partial-oracle'])))
        if used > plan['budget_bytes']: raise RuntimeError('Partial-oracle1GiB cap exceeded')
        core = savings.capacity()
        if core['free_bytes'] < core['required_free_bytes'] + plan['budget_bytes'] - used + plan['additional_margin_bytes']:
            raise RuntimeError('Core study reservations take precedence over the oracle pilot')
        return dict(core=core, oracle_used_bytes=used, oracle_limit_bytes=plan['budget_bytes'])
    storage = resources()
    dest.mkdir(); local.mkdir()
    ctx = launch(name, __file__, parameters=dict(
        plan=plan_pin, samples=21, source_count=21, threads=2, new_gpu_hours=0,
        selected_B1_trials=0, scope='official_val_partial_oracle'))
    put(dest / 'intent.json', dict(utc=now(), sources=sources, storage=storage, parameters=ctx['parameters']))
    result = None; records = []; calls = dict(new_scalar_pq=0, reused_scalar_pq=0, supplementary=0, controls=0)
    try:
        # Preserve the audited model environment's import and thread ordering.
        import torch
        import numpy as np
        import soundfile as sf
        from scipy.signal import sosfilt
        from threadpoolctl import threadpool_limits
        from pq_baseline_audit import prepare_model
        from b1_streaming_scores import numeric_runtime
        from b1_val_memory import pcm_buffer
        from b1_val_score_cache import hash_value
        from upstream_runtime import scalar
        from sonic_panel.metrics import paired_metrics
        from lossless_float_archive import write_archive
        limits = threadpool_limits(limits=2)
        torch.set_num_threads(2); torch.manual_seed(20261108)
        os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
        predictor, model = prepare_model()
        canonical = read(OUT / 'canonical-runtime-audit-v2/runtime.json')
        if numeric_runtime() != canonical['numeric'] or model != canonical['pq'] or model != plan['model']:
            raise RuntimeError('Partial-oracle scorer must use the canonical numerical runtime')
        engine = read(plan['engine_binding']['path'])
        if any(sha(p) != h for p, h in engine['sources'].items()):
            raise RuntimeError('Validation scorer source changed')
        put(dest / 'runtime.json', dict(numeric=numeric_runtime(), pq=model,
            validation_runtime=plan['runtime'], source_pins=sources))
        def calculate(wave, clean, attrs):
            values = scalar(wave, clean, attrs)
            mono = torch.from_numpy(wave.astype(np.float32).T.copy()).mean(0, keepdim=True)
            pq = predictor.forward([dict(path=mono, sample_rate=44100)])[0]
            score = dict(ssim=float(values['ssim']), pq=float(pq['PQ']), kl=float(values['kl_x1000'] / 1000),
                         errors={a: float(values[a]) for a in attrs})
            if not all(math.isfinite(v) for v in [score['ssim'], score['pq'], score['kl'], *score['errors'].values()]):
                raise RuntimeError('Nonfinite scalar/PQ score')
            return score
        def cached_baseline(entry, branch, pcm_hash):
            sid = entry['row']['sample_id']
            spec = dict(inputs={b: entry['pins'][b] for b in ('X', 'V', 'S')},
                        branch=branch, runtime=hash_value(plan['runtime']), config=None)
            root = OUT / 'local-only/b1-official-validation/execution'
            rp = root / 'renders' / (hash_value(spec) + '.json')
            if not rp.exists(): return None
            rendered = read(rp)
            if rendered['specification'] != spec or rendered['pcm_sha256'] != pcm_hash:
                raise RuntimeError('Existing validation baseline PCM identity differs')
            request = dict(audio=pcm_hash, clean=entry['pins']['C'], attributes=entry['row']['attributes'],
                           runtime=hash_value(plan['runtime']))
            folder = root / 'metrics' / hash_value(request)
            path = folder / 'result.json'
            if not path.exists():
                if (folder / 'intent.json').exists():
                    raise RuntimeError('Ambiguous original baseline is not repeated in oracle pilot')
                return None
            saved = read(path)
            if saved['request'] != request or saved['render'] != artifact(rp):
                raise RuntimeError('Existing validation metric identity differs')
            if (folder / 'complete.json').exists() and read(folder / 'complete.json') != dict(result_sha256=sha(path)):
                raise RuntimeError('Existing validation completion seal differs')
            return dict(scores=saved['scores'], result=artifact(path), render=artifact(rp))

        control_passed = False
        for index, entry in enumerate(plan['rows']):
            resources(); require_execution_gates()
            if any(artifact(p['path']) != p for p in sources): raise RuntimeError('Oracle implementation changed')
            row = entry['row']; sid = row['sample_id']; attrs = row['attributes']
            assert row['official_split'] == 'val'
            clean = None; waves = {}
            for branch in ('C', 'X', 'S'):
                path = Path(entry['paths'][branch])
                assert sha(path) == entry['pins'][branch], 'H9 input hash mismatch'
                wave, sr = sf.read(path, dtype='float64', always_2d=True)
                expected = 1320960 if branch == 'S' else 1323000
                assert sr == 44100 and wave.shape == (expected, 2) and sf.info(path).subtype == 'PCM_16'
                assert np.isfinite(wave).all()
                waves[branch] = wave[:plan['support_frames']].copy()
            clean = waves.pop('C')
            sample_dir = local / sid; sample_dir.mkdir()
            observed = {}
            for branch in ('X', 'S', 'O'):
                stop()
                if branch == 'O':
                    if not control_passed: raise RuntimeError('Baseline identity control required before oracle scoring')
                    coefficients = np.asarray(entry['inverse_sections'], dtype=np.float64)
                    assert coefficients.ndim == 2 and coefficients.shape[1] == 6
                    assert all(np.max(np.abs(np.roots(sos[3:]))) < 1 for sos in coefficients)
                    wave = sosfilt(coefficients, waves['X'].T).T.copy()
                else: wave = waves[branch]
                raw, decoded = pcm_buffer(wave)
                pcm_hash = hashlib.sha256(raw).hexdigest()
                branch_dir = sample_dir / branch; branch_dir.mkdir()
                render = dict(pcm_sha256=pcm_hash, shape=list(wave.shape), dtype=wave.dtype.str,
                    preclamp_peak=float(np.abs(wave).max()), out_of_range_count=int(np.count_nonzero(np.abs(wave) > 1)),
                    out_of_range_fraction=float(np.mean(np.abs(wave) > 1)), target_parameters_fitted=False)
                if branch == 'O':
                    floats, _ = write_archive(branch_dir / 'floats', wave)
                    wav = branch_dir / 'audio.wav'
                    with wav.open('xb') as stream: stream.write(raw)
                    render.update(audio=artifact(wav), float_receipt=artifact(branch_dir / 'floats/result.json'))
                render_path = dest / 'renders' / (sid + '-' + branch + '.json'); put(render_path, render)
                reused = cached_baseline(entry, branch, pcm_hash) if branch != 'O' else None
                score_path = dest / 'scores' / (sid + '-' + branch + '.json')
                put(dest / 'score-intents' / (sid + '-' + branch + '.json'), dict(utc=now(),
                    sample_id=sid, branch=branch, render=artifact(render_path), reused=reused,
                    clean_sha256=entry['pins']['C'], attributes=attrs, runtime=artifact(dest / 'runtime.json')))
                if reused:
                    scores = reused['scores']; calls['reused_scalar_pq'] += 1
                else:
                    scores = calculate(decoded, clean, attrs); calls['new_scalar_pq'] += 1
                if not control_passed:
                    put(dest / 'baseline-control-intent.json', dict(utc=now(), sample_id=sid, branch=branch,
                        pcm_sha256=pcm_hash, reference=scores, reused_reference=reused))
                    repeated = calculate(decoded, clean, attrs); calls['controls'] += 1
                    errors = [abs(repeated[k] - scores[k]) for k in ('ssim', 'pq', 'kl')]
                    errors += [abs(repeated['errors'][a] - scores['errors'][a]) for a in attrs]
                    control_passed = max(errors) <= 1e-12
                    put(dest / 'baseline-control-result.json', dict(utc=now(), status='PASS' if control_passed else 'FAIL',
                        maximum_absolute_error=max(errors), original=scores, repeated=repeated))
                    if not control_passed: raise RuntimeError('Canonical baseline control failed')
                extra = paired_metrics(decoded.T, clean.T); calls['supplementary'] += 1
                scores = dict(scores, mr_stft=float(extra['mr_stft']), lsd=float(extra['lsd']))
                if not all(math.isfinite(scores[k]) for k in ('mr_stft', 'lsd')): raise RuntimeError('Nonfinite fidelity score')
                saved = dict(utc=now(), sample_id=sid, source_id=row['source_id'], branch=branch,
                    scores=scores, render=artifact(render_path), reused=reused,
                    missing_normalization_branch=entry['missing_normalization_branch'], attributes=attrs)
                put(score_path, saved); observed[branch] = artifact(score_path)
            for branch in ('C', 'X', 'S'):
                assert sha(entry['paths'][branch]) == entry['pins'][branch], 'Input changed during score'
            records.append(dict(sample_id=sid, source_id=row['source_id'], scores=observed))
            print(json.dumps(dict(utc=now(), completed=index + 1, total=21, calls=calls)), flush=True)
        result = dict(status='COMPLETE_PARTIAL_ORACLE', samples=len(records), source_count=21,
            records=records, calls=calls, test_audio_read=False, new_gpu_hours=0,
            selection_trials_started=0, fitted_parameters=0, storage=resources())
    except BaseException as exc:
        result = dict(status='STOPPED' if isinstance(exc, InterruptedError) else 'FAIL',
            error=redact(str(exc)), traceback=redact(traceback.format_exc()),
            completed_samples=len(records), calls=calls, automatic_retry=False, new_gpu_hours=0)
        raise
    finally:
        put(dest / 'result.json', dict(utc=now(), **result))
        record(ctx, 'v16_' + name.replace('-', '_'), [dest / 'intent.json', dest / 'result.json'],
               status=result['status'], split='official_val', seed=20261108)
        guard.close()
    print(json.dumps({k:v for k,v in result.items() if k not in ('records', 'storage')}), flush=True)


if __name__ == '__main__': main()
