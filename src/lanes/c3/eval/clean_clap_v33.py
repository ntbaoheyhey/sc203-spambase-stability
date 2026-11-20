"""Extract source-matched clean CLAP vectors using the unchanged C1 CPU recipe."""
import hashlib
import json
from pathlib import Path
import time


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Scientific work runs on Kaggle'
    started = time.monotonic()
    from .devfit_score_worker import mounted
    from .scorer_v33 import configure_runtime, FRAMES, RATE
    from .manifest_v33 import validate_audio_geometry
    from src.lanes.c3.latent.transport import validate_staged_record
    for path, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    pins = configure_runtime(spec['account'], full=True)
    from metric_runtime import Metrics, load_clap, checkpoint
    import numpy as np
    import soundfile as sf
    import torch
    # The pinned load_clap function explicitly runs its original branch on CPU.
    # Construct only the unlearned metric binding and the CLAP model, never PQ.
    engine = Metrics(pins, learned=False)
    clap = load_clap(checkpoint(next(pin for pin in pins['metric_pins'] if 'clap' in pin['repo'])))
    bound = json.loads(mounted(spec['reference_result']).read_text())
    assert bound['request_sha256'] == spec['reference_request_sha256']
    assert bound['split_lock_sha256'] == spec['split_lock_sha256']
    anchors = {(row['row_id'], row['arm']): row for row in bound['rows']}
    out = Path('c3-v33-clean-clap'); out.mkdir(exist_ok=False)
    rows, failures = [], []
    model_calls = 0
    membership = {row['row_id']: row for row in spec['membership']}
    for item in spec['items']:
        try:
            record = json.loads(mounted(item['reference_record']).read_text())
            validate_staged_record(record, membership[item['row_id']], spec['split_lock_sha256'])
            vectors, pcm = {}, {}
            for arm in ['C', 'S']:
                pin = item['arms'][arm]
                path = mounted(pin)
                wave, rate = sf.read(path, dtype='float32', always_2d=True)
                validate_audio_geometry(arm, pin, frames=wave.shape[0], channels=wave.shape[1], sample_rate=rate)
                assert rate == RATE and np.isfinite(wave).all()
                digest = hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest()
                assert digest == pin['pcm_float32_sha256']
                if arm == 'C':
                    assert pin['sha256'] == record['C_flac_sha256'] and digest == record['C_pcm_float32_sha256']
                else:
                    assert sf.info(path).subtype == 'PCM_16'
                model_calls += 1
                vectors[arm] = clap(wave[:FRAMES].astype(np.float64))
                assert len(vectors[arm]) == 512 and np.isfinite(vectors[arm]).all()
                pcm[arm] = digest
            anchor = anchors[(item['row_id'], 'S')]
            observed = np.asarray(vectors['S'], dtype=np.float64)
            expected = np.asarray(anchor['clap_embedding'], dtype=np.float64)
            assert expected.shape == (512,) and np.isfinite(expected).all()
            assert anchor['audio_pins']['C'] == item['arms']['C']
            assert anchor['audio_pins']['S'] == item['arms']['S']
            assert anchor['score_support'] == [0, FRAMES]
            assert anchor['scorer_binding'] == engine.binding
            exact = bool(np.array_equal(observed, expected))
            row = dict(source_id=item['source_id'], row_id=item['row_id'], embedding=vectors['C'],
                       clean_pin=item['arms']['C'], clean_pcm_sha256=pcm['C'],
                       score_support=[0, FRAMES], sample_rate=RATE,
                       scorer_binding=engine.binding, clap_recipe=anchor['clap_recipe'],
                       anchor=dict(arm='S', audio_pin=item['arms']['S'], pcm_sha256=pcm['S'],
                                   result_sha256=spec['reference_result']['sha256'],
                                   exact_embedding=exact,
                                   maximum_absolute_delta=float(np.max(np.abs(observed - expected))),
                                   observed_embedding=vectors['S']),
                       gate_eligible=False)
            rows.append(row)
            with (out / 'rows.jsonl').open('a') as stream:
                stream.write(json.dumps(row, allow_nan=False) + '\n')
        except Exception as error:
            failures.append(dict(source_id=item['source_id'], row_id=item['row_id'], error_type=type(error).__name__))
        print(json.dumps(dict(event='CLEAN_CLAP_SOURCE', source_id=item['source_id'], rows=len(rows), failures=len(failures))), flush=True)
    result = dict(status='COMPLETE' if not failures else 'PARTIAL_CHECKPOINT', rows=rows, failures=failures,
                  n_sources=len(rows), n_sources_requested=len(spec['items']),
                  rows_sha256=hashlib.sha256((out / 'rows.jsonl').read_bytes()).hexdigest() if rows else None,
                  split_lock_sha256=spec['split_lock_sha256'], reference_result=spec['reference_result'],
                  numerical_source_hashes=spec['numerical_source_hashes'], source_hashes=spec['source_hashes'],
                  anchor_all_exact=bool(rows) and all(row['anchor']['exact_embedding'] for row in rows),
                  scorer_binding=engine.binding, model_calls=model_calls, pq_calls=0, gpu_calls=0,
                  runtime=dict(torch=torch.__version__, numpy=np.__version__, device='cpu'),
                  wall_s=time.monotonic() - started, gate_eligible=False,
                  scope='C1 CLAP clean references and unchanged S anchor repeats; distinct from MSR FAD-CLAP')
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
