"""Independent raw waveform diagnostics, never applied to scored waveforms."""
import hashlib
import json
from pathlib import Path
import time


def lag_diagnostic(candidate, reference, rate=44100):
    import numpy as np
    from scipy.signal import correlate, correlation_lags, resample_poly
    assert candidate.shape == reference.shape and candidate.ndim == 2
    down = 8
    y = resample_poly(candidate - candidate.mean(axis=0), 1, down, axis=0,
                      window=('kaiser', 5.0), padtype='constant')
    c = resample_poly(reference - reference.mean(axis=0), 1, down, axis=0,
                      window=('kaiser', 5.0), padtype='constant')
    y -= y.mean(axis=0); c -= c.mean(axis=0)
    base = dict(method='stereo-summed overlap-energy-normalized cross-correlation',
                positive_lag='candidate delayed relative to C', search_seconds=0.25,
                native_sample_resolution=down, filter='resample_poly1/8 Kaiser5 constant-zero padding',
                alignment_applied=False)
    if np.mean(c * c) <= 1e-24:
        return dict(base, status='UNDEFINED_REFERENCE_SILENCE_OR_CONSTANT', lag_samples=None)
    if np.mean(y * y) <= 1e-24:
        return dict(base, status='UNDEFINED_CANDIDATE_SILENCE_OR_CONSTANT', lag_samples=None)
    n = len(c)
    all_lags = correlation_lags(n, n, mode='full')
    limit = min(int(np.floor(0.25 * rate / down)), n - 1)
    keep = np.abs(all_lags) <= limit
    lags = all_lags[keep]
    corr = sum(correlate(y[:, channel], c[:, channel], mode='full', method='fft')[keep]
               for channel in range(c.shape[1]))
    y_energy = np.r_[0.0, np.cumsum(np.sum(y * y, axis=1))]
    c_energy = np.r_[0.0, np.cumsum(np.sum(c * c, axis=1))]
    y_start, y_end = np.maximum(lags, 0), np.minimum(n + lags, n)
    c_start, c_end = np.maximum(-lags, 0), np.minimum(n - lags, n)
    denominator = np.sqrt((y_energy[y_end] - y_energy[y_start]) *
                          (c_energy[c_end] - c_energy[c_start]))
    valid = denominator > 1e-24
    if not valid.any():
        return dict(base, status='UNDEFINED_OVERLAP_ENERGY', lag_samples=None)
    normalized = np.zeros(len(lags)); normalized[valid] = corr[valid] / denominator[valid]
    # Numerical FFT/cumulative-sum error can exceed the correlation bound slightly.
    assert np.max(np.abs(normalized)) <= 1.0 + 1e-8
    normalized = np.clip(normalized, -1.0, 1.0)
    best = int(np.argmax(np.where(valid, np.abs(normalized), -np.inf)))
    coefficient = float(normalized[best]); lag = int(lags[best]) * down
    return dict(base, status='DIAGNOSTIC_ONLY', lag_samples=lag, lag_seconds=lag / rate,
                correlation_at_peak=coefficient, peak_at_search_boundary=abs(int(lags[best])) == limit,
                weak_peak=abs(coefficient) < 0.1, polarity_inverted_peak=coefficient < 0)


def raw_diagnostic(candidate, reference):
    import numpy as np
    y, c = np.asarray(candidate, dtype=np.float64), np.asarray(reference, dtype=np.float64)
    assert y.shape == c.shape and np.isfinite(y).all() and np.isfinite(c).all()
    rms = float(np.sqrt(np.mean(y * y))); ref_rms = float(np.sqrt(np.mean(c * c)))
    ratio = rms / ref_rms if ref_rms > 1e-12 else None
    return dict(peak=float(np.max(np.abs(y))), rms=rms, reference_rms=ref_rms,
                rms_ratio_to_C=ratio, rms_ratio_status='VALID' if ratio is not None else 'UNDEFINED_REFERENCE_SILENCE',
                full_scale_fraction=float(np.mean(np.abs(y) >= 1.0)),
                out_of_range_fraction=float(np.mean(np.abs(y) > 1.0)),
                clipping_inference='Threshold counts only; not a detector of flat-top clipping',
                lag=lag_diagnostic(y, c), gain_fit=False, alignment_applied=False)


def controls():
    import numpy as np
    source = np.random.default_rng(20333).normal(0, 0.1, size=(32768, 2))
    identity = raw_diagnostic(source, source)
    gain = raw_diagnostic(source * 2, source)
    delayed = np.concatenate([np.zeros((32, 2)), source[:-32]])
    advanced = np.concatenate([source[32:], np.zeros((32, 2))])
    assert identity['lag']['lag_samples'] == 0 and abs(identity['rms_ratio_to_C'] - 1) < 1e-12
    assert gain['lag']['lag_samples'] == 0 and abs(gain['rms_ratio_to_C'] - 2) < 1e-12
    assert lag_diagnostic(delayed, source)['lag_samples'] == 32
    assert lag_diagnostic(advanced, source)['lag_samples'] == -32
    assert lag_diagnostic(-source, source)['polarity_inverted_peak']
    assert lag_diagnostic(source, np.zeros_like(source))['lag_samples'] is None
    assert lag_diagnostic(np.zeros_like(source), source)['lag_samples'] is None
    assert lag_diagnostic(source, np.ones_like(source))['lag_samples'] is None
    assert lag_diagnostic(np.ones_like(source), source)['lag_samples'] is None
    return dict(status='PASS', identity=True, gain2=True, delay_positive32=True,
                delay_negative32=True, polarity=True, silent_reference=True, silent_candidate=True,
                constant_reference=True, constant_candidate=True)


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Audio diagnostics run only on Kaggle'
    import numpy as np
    import scipy
    import soundfile as sf
    from src.lanes.c3.eval.devfit_score_worker import mounted, sha
    from src.lanes.c3.eval.manifest_v33 import validate_request, validate_audio_geometry
    from src.lanes.c3.latent.transport import validate_staged_record
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest
    membership = {row['row_id']: row for row in spec['membership']}
    validate_request(spec, membership)
    checks = controls()
    out = Path('c3-v33-waveform-diagnostics'); out.mkdir(exist_ok=False)
    rows, failures = [], []
    for item in spec['items']:
        try:
            record = json.loads(mounted(item['reference_record']).read_text())
            validate_staged_record(record, membership[item['row_id']], spec['split_lock_sha256'])
            assert item['arms']['C']['sha256'] == record['C_flac_sha256']
            reference, rate = sf.read(mounted(item['arms']['C']), dtype='float32', always_2d=True)
            validate_audio_geometry('C', item['arms']['C'], frames=len(reference), channels=reference.shape[1], sample_rate=rate)
            assert hashlib.sha256(reference.astype('<f4').tobytes()).hexdigest() == record['C_pcm_float32_sha256']
        except Exception as error:
            failures.append(dict(row_id=item['row_id'], arm='C', stage='reference', error_type=type(error).__name__))
            continue
        for arm in spec['candidate_arms']:
            try:
                pin = item['arms'][arm]
                wave, rate = sf.read(mounted(pin), dtype='float32', always_2d=True)
                validate_audio_geometry(arm, pin, frames=len(wave), channels=wave.shape[1], sample_rate=rate)
                assert np.isfinite(wave).all()
                pcm_hash = hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
                if pin.get('pcm_float32_sha256'):
                    assert pcm_hash == pin['pcm_float32_sha256']
                result = raw_diagnostic(wave[:1320960], reference[:1320960])
                rows.append(dict(row_id=item['row_id'], source_id=item['source_id'], arm=arm,
                                 native_frames=len(wave), sample_rate=rate, channels=wave.shape[1],
                                 support=[0, 1320960], audio_pin=pin, pcm_float32_sha256=pcm_hash,
                                 reference_record=item['reference_record'], diagnostics=result))
            except Exception as error:
                failures.append(dict(row_id=item['row_id'], arm=arm, stage='candidate', error_type=type(error).__name__))
        print(json.dumps(dict(row_id=item['row_id'], n_rows=len(rows), n_failures=len(failures))), flush=True)
    result = dict(status='COMPLETE' if not failures else 'PARTIAL_CHECKPOINT', rows=rows,
                  n_rows=len(rows), n_requested=len(spec['items']) * len(spec['candidate_arms']), failures=failures,
                  source_hashes=spec['source_hashes'], request_sha256=spec['request_sha256'],
                  split_lock_sha256=spec['split_lock_sha256'], split='DEV_FIT', controls=checks,
                  scorer_calls=0, model_calls=0, waveform_alignment_or_gain_applied=False,
                  arrays_read_on_mac=False, gate_eligible=False,
                  packages=dict(numpy=np.__version__, scipy=scipy.__version__, soundfile=sf.__version__),
                  wall_s=time.monotonic() - started)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
