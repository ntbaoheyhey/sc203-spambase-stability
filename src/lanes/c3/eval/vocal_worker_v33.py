"""Independent HTDemucs vocal supplement; never shares a process with PQ/CLAP."""
import hashlib
import json
import os
from pathlib import Path
import time

FRAMES = 1320960
RATE = 44100


def pcm_sha(wave):
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest()


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir()
    started = time.monotonic()
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    from .extractors import sha, prepare_runtime, ResidualExtractor
    from .devfit_score_worker import mounted
    from .manifest_v33 import validate_request, validate_audio_geometry
    from .msr import multi_mel_snr
    from src.lanes.c3.latent.transport import validate_staged_record
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    membership = {row['row_id']: row for row in spec['membership']}
    assert len(membership) == len(spec['membership'])
    validate_request(spec, membership)
    base = Path('src/lanes/c3/eval')
    pin = json.loads((base / 'separator_pins.json').read_text())
    bundle = json.loads((base / 'separator_sources.json').read_text())
    assets, runtime = prepare_runtime(pin, bundle)
    assert sha('separator_adapters.py') == spec['vocal_pin']['separator_adapter_sha256']
    import numpy as np
    import soundfile as sf
    import torch
    extractor = ResidualExtractor('htdemucs', assets, Path.cwd())
    settings = extractor.settings
    for key, expected in dict(model='htdemucs', seed=20261118, precision='float32', shifts=0,
                              tf32=False, cudnn_benchmark=False, output_clamp=False,
                              normalization='mono_mean_std', split=True, overlap=0.25).items():
        assert settings[key] == expected, 'Extractor recipe changed: ' + key
    assert settings['segment_seconds'] == [7.8]
    assert not torch.backends.cuda.matmul.allow_tf32 and not torch.backends.cudnn.allow_tf32
    out = Path('c3-v33-vocal'); out.mkdir(exist_ok=False)
    rows, failures, controls = [], [], []
    clean_cache = {}
    model_calls = 0
    for item in spec['items']:
        stage = 'reference_transport'; current_arm = None
        try:
            reference = json.loads(mounted(item['reference_record']).read_text())
            validate_staged_record(reference, membership[item['row_id']], spec['split_lock_sha256'])
            waves = {}
            for arm, audio_pin in item['arms'].items():
                current_arm = arm
                if arm in ('C', 'X'):
                    assert audio_pin['sha256'] == reference[arm + '_flac_sha256']
                    assert audio_pin['pcm_float32_sha256'] == reference[arm + '_pcm_float32_sha256']
                path = mounted(audio_pin)
                wave, rate = sf.read(path, dtype='float32', always_2d=True)
                validate_audio_geometry(arm, audio_pin, frames=wave.shape[0], channels=wave.shape[1], sample_rate=rate)
                assert np.isfinite(wave).all()
                assert pcm_sha(wave) == audio_pin['pcm_float32_sha256']
                if arm == 'S':
                    assert sf.info(path).subtype == 'PCM_16'
                waves[arm] = np.ascontiguousarray(wave[:FRAMES].T)
            stage = 'separation'
            key = (item['source_id'], pcm_sha(waves['C']))
            if key not in clean_cache:
                stems, proof = extractor(waves['C']); model_calls += 1
                clean_cache[key] = (stems[0].copy(), proof)
            clean_vocal, clean_proof = clean_cache[key]
            if spec.get('controls_row_id') == item['row_id']:
                repeat, repeat_proof = extractor(waves['C']); model_calls += 1
                delta = float(np.max(np.abs(repeat[0].astype(np.float64) - clean_vocal.astype(np.float64))))
                identity = multi_mel_snr(clean_vocal, clean_vocal, RATE)
                repeated = multi_mel_snr(clean_vocal, repeat[0], RATE)
                silence = multi_mel_snr(np.zeros_like(clean_vocal), np.zeros_like(clean_vocal), RATE)
                rng = np.random.default_rng(20261120)
                noise = rng.standard_normal(clean_vocal.shape).astype(np.float32)
                rms = float(np.sqrt(np.mean(clean_vocal.astype(np.float64) ** 2)))
                low = clean_vocal + noise * np.float32(0.01 * rms)
                high = clean_vocal + noise * np.float32(0.1 * rms)
                low_score = multi_mel_snr(clean_vocal, low, RATE)
                high_score = multi_mel_snr(clean_vocal, high, RATE)
                controls.append(dict(name='separator_repeatability', source_id=item['source_id'],
                                     row_id=item['row_id'], maximum_absolute_delta=delta,
                                     status='PASS' if delta <= 1e-6 else 'REVIEW', tolerance=1e-6,
                                     identity=identity, repeated=repeated, proof=repeat_proof))
                controls.append(dict(name='silent_reference_missingness', score=silence,
                                     status='PASS' if silence['status'] == 'UNDEFINED_SILENT_REFERENCE' else 'FAIL'))
                ordered = all(s['status'] == 'VALID' for s in [identity, low_score, high_score])
                ordered = ordered and identity['value'] > low_score['value'] > high_score['value']
                controls.append(dict(name='nested_gaussian_stem_noise', source_id=item['source_id'],
                                     clean_rms=rms, relative_noise_rms=[0.01, 0.1],
                                     identity=identity, low=low_score, high=high_score,
                                     status='PASS' if ordered else 'REVIEW', seed=20261120,
                                     scope='Known synthetic noise on pseudo-reference stem; no human vocal labels'))
                t = np.arange(FRAMES, dtype=np.float64) / RATE
                ring = waves['C'] * np.cos(2 * np.pi * 50 * t).astype(np.float32)[None, :]
                ring_stems, ring_proof = extractor(np.ascontiguousarray(ring)); model_calls += 1
                controls.append(dict(name='50Hz_ring_modulated_mixture', row_id=item['row_id'],
                                     input_pcm_sha256=pcm_sha(ring), separation=ring_proof,
                                     vocal_mmsnr=multi_mel_snr(clean_vocal, ring_stems[0], RATE),
                                     status='DIAGNOSTIC_ONLY',
                                     scope='Known modulation, not a perceptual robot ground-truth label'))
            for arm in spec['candidate_arms']:
                current_arm = arm
                try:
                    candidate, proof = extractor(waves[arm]); model_calls += 1
                    score = multi_mel_snr(clean_vocal, candidate[0], RATE)
                    row = dict(source_id=item['source_id'], row_id=item['row_id'], split=item['split'],
                               types=item['types'], groups=item['groups'], vocal_label=item['vocal_label'], arm=arm,
                               request_sha256=spec['request_sha256'], split_lock_sha256=spec['split_lock_sha256'],
                               audio_pins=item['arms'], reference_record=item['reference_record'],
                               source_hashes=spec['source_hashes'], score_support=[0, FRAMES],
                               vocal=dict(status='VALID' if score['status'] == 'VALID' else score['status'],
                                          mmsnr=score, extractor=settings, pin=spec['vocal_pin'],
                                          clean_vocal_pcm_sha256=pcm_sha(clean_vocal),
                                          candidate_vocal_pcm_sha256=pcm_sha(candidate[0]),
                                          clean_separation=clean_proof, candidate_separation=proof,
                                          reference_kind='separator_pseudo_reference', separation_support=[0, FRAMES],
                                          warning='Shared separator bias; not true stems or human robot labels'),
                               separate_process_from_pq_clap=True, gate_eligible=False)
                    with (out / 'rows.jsonl').open('a') as stream:
                        stream.write(json.dumps(row, allow_nan=False) + '\n')
                    rows.append(row)
                except Exception as error:
                    failures.append(dict(row_id=item['row_id'], arm=arm, stage='vocal_metric', error_type=type(error).__name__))
        except Exception as error:
            failures.append(dict(row_id=item['row_id'], arm=current_arm, stage=stage, error_type=type(error).__name__))
        print(json.dumps(dict(event='VOCAL_SCORED', row_id=item['row_id'], n_rows=len(rows), n_failures=len(failures))), flush=True)
    result = dict(status='COMPLETE' if not failures else 'PARTIAL_CHECKPOINT', campaign='v33', task='D.3',
                  n_score_rows=len(rows), n_score_rows_requested=len(spec['items']) * len(spec['candidate_arms']),
                  rows=rows, rows_sha256=sha(out / 'rows.jsonl') if rows else None,
                  failures=failures, controls=controls, settings=settings, runtime=runtime,
                  request_sha256=spec['request_sha256'], split_lock_sha256=spec['split_lock_sha256'],
                  source_hashes=spec['source_hashes'], vocal_pin_sha256=spec['vocal_pin_sha256'],
                  model_calls=model_calls, pq_clap_model_calls=0, gate_eligible=False,
                  wall_s=time.monotonic() - started)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
