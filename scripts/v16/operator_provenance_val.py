"""Validate known EQ operators and their timing on official validation only.

This is an operator/format diagnostic, not a new restoration-branch score.
No clean target is used to estimate parameters, gain, delay or a routing rule.
"""
from common import *
import ast
from collections import Counter
import numpy as np
import soundfile as sf
from scipy.signal import sosfilt, sosfreqz
from threadpoolctl import threadpool_limits
from step0_stream import lag

SR = 44100
SOURCE = OUT/'local-only/degradation-source'
SHELVES = {'bright': 'reduce_brightness', 'dark': 'reduce_darkness',
           'warm': 'reduce_warmth', 'boom': 'reduce_boom', 'airy': 'reduce_air'}


def exact_eq_sections(kind, parameters):
    """Capture coefficients from unchanged, pinned upstream function ASTs."""
    names = set(SHELVES.values()) | {'shelf_filter', 'db_to_gain', 'peaking_eq', 'apply_peak_eq'}
    nodes = [n for n in ast.parse((SOURCE/'deg_functions.py').read_text()).body
             if isinstance(n, ast.FunctionDef) and n.name in names]
    captured = []
    def capture(sections, audio):
        captured.append(np.asarray(sections, dtype=np.float64).copy())
        return sosfilt(sections, audio)
    namespace = dict(np=np, sosfilt=capture)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'pinned-EQ-AST', 'exec'), namespace)
    dummy = np.zeros((2, 8192), dtype=np.float32)
    if kind in SHELVES:
        namespace[SHELVES[kind]](dummy, SR, gain_db=parameters[0])
    elif kind == 'xband':
        count, gains = parameters
        assert count == len(gains)
        bands = np.geomspace(40, 16000, count)
        q = bands[-1]/(bands[-1]-bands[-2])/2
        namespace['apply_peak_eq'](dummy, bands, q, gains, SR)
    else:
        raise ValueError('No validated stable inverse for '+kind)
    return np.concatenate(captured)


def inverse_sections(sections):
    inverse = []
    for section in sections[::-1]:
        b, a = section[:3], section[3:]
        assert b[0] != 0
        inv = np.r_[a/b[0], b/b[0]]
        assert np.max(np.abs(np.roots(inv[3:]))) < 1, 'Unstable inverse'
        inverse.append(inv)
    return np.asarray(inverse)


def main():
    ctx = launch('operator-provenance-val', __file__, parameters=dict(
        split='official_val', seed=20261108, synthetic_frames=131072,
        forward_comparison='fixed true parameters, no fitted normalization',
        inverse_audio_scored=False, new_methods_scored=False, gate_changed=False,
        quantization_reference=2/32768, synthetic_identity_tolerance=1e-8))
    guard = mutex('operator-provenance-val')
    limits = threadpool_limits(limits=2)
    meta_root = OUT/'val64-parameters-headerfix'
    metadata = read(meta_root/'result.json')
    assert metadata['status'] == 'COMPLETE' and metadata['samples'] == 64
    audio_root = OUT/'local-only/kaggle-val64-collected-v2/val64'
    audio_manifest = read(audio_root/'result.json')
    audio_rows = {r['sample_id']: r for r in audio_manifest['rows']}
    dest = OUT/'operator-provenance-val'; dest.mkdir()
    source_files = [SOURCE/n for n in ['deg_functions.py', 'degrade_final_chunks.py', 'compressor.py']]
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        source_commit='ab32b2d456e461b6bbc188d666caf2eabefa2f31',
        sources=[artifact(p) for p in source_files],
        source_urls=['https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/'+p.name for p in source_files],
        metadata=artifact(meta_root/'result.json'), audio=artifact(audio_root/'result.json')))
    rng = np.random.default_rng(20261108)
    synthetic = rng.normal(0, .03, (2, ctx['parameters']['synthetic_frames']))
    # A stationary coloured signal also demonstrates argmax dependence on content.
    coloured = sosfilt(np.array([[.01,.02,.01,1,-1.7,.75]]), synthetic)
    records = []
    for receipt in metadata['records']:
        stop(); assert sha(receipt['path']) == receipt['sha256']
        row = read(receipt['path']); sid = row['sample_id']; meta = row['meta']
        assert row['official_split'] == meta['split'] == 'val'
        tracking = meta['degradation_tracking']; kinds = meta['degradations_specifics']
        record_row = dict(sample_id=sid, source_id=row['source_id'], specifics=kinds,
            hidden_clipping=meta['hidden_clipping'], metadata=receipt,
            normalization_factor_recorded='norm_factor' in meta or 'norm_factor' in tracking)
        if len(kinds) != 1 or kinds[0] not in set(SHELVES) | {'xband'}:
            record_row.update(status='NOT_INVERTED', reason=
                'IR unavailable, nonlinear/stateful effect, or inverse has unit-circle zeros; no substitute fitted.')
            records.append(record_row); continue
        kind, parameters = tracking['EQ']
        sections = exact_eq_sections(kind, parameters)
        inverse = inverse_sections(sections)
        record_row.update(status='OPERATOR_CHECKED', sections=sections.tolist(), inverse_sections=inverse.tolist())
        controls = []
        for label, generated in [('white', synthetic), ('coloured', coloured)]:
            wet = sosfilt(sections, generated)
            recovered = sosfilt(inverse, wet)
            error = float(np.max(np.abs(recovered-generated)))
            controls.append(dict(signal=label, delay_line_inserted=0,
                forward_crosscorr=lag(generated[0],wet[0],128),
                inverse_max_abs_error=error, inverse_identity_pass=error<1e-8))
        record_row['synthetic_controls'] = controls
        # This is only a forward-generator check, not an oracle restoration score.
        waves = {}
        for branch in ['input', 'clean']:
            path = audio_root/'audio'/f'{sid}_{branch}.wav'
            assert sha(path) == audio_rows[sid]['hashes'][branch], 'H9 input hash mismatch'
            waves[branch], sr = sf.read(path, dtype='float32', always_2d=True)
            assert sr == SR
        clean = waves['clean'].T
        predicted = sosfilt(sections, clean-clean.mean(axis=1, keepdims=True))
        predicted = predicted-predicted.mean(axis=1, keepdims=True)
        peak = float(abs(predicted).max())
        record_row['forward_check'] = dict(
            samples=predicted.shape[1], peak_before_optional_normalization=peak,
            upstream_would_randomly_normalize=peak>1,
            no_normalization_rmse=float(np.sqrt(np.mean((predicted.T-waves['input'])**2))),
            no_normalization_max_abs_error=float(np.max(abs(predicted.T-waves['input']))),
            target_gain_fitted=False, target_delay_fitted=False,
            original_float_and_dc_not_available=True)
        freq, response = sosfreqz(sections, worN=4096, fs=SR)
        record_row['transfer'] = dict(minimum_magnitude=float(abs(response).min()),
            maximum_magnitude=float(abs(response).max()),
            phase_span_rad=float(np.ptp(np.unwrap(np.angle(response)))))
        put(dest/f'{sid}.json', record_row); records.append(record_row)
    put(dest/'records.json', records)
    eligible = [r for r in records if r['status']=='OPERATOR_CHECKED']
    controls = [c for r in eligible for c in r['synthetic_controls']]
    result = dict(utc=now(), status='DIAGNOSTIC_COMPLETE', samples=len(records),
        sources=len({r['source_id'] for r in records}),
        specifics_counts=dict(Counter(k for r in records for k in r['specifics'])),
        stable_inverse_operators=len(eligible), synthetic_controls=len(controls),
        synthetic_inverse_pass=sum(c['inverse_identity_pass'] for c in controls),
        no_delay_line_but_crosscorr_over_one=sum(abs(c['forward_crosscorr']['lag_samples'])>1 for c in controls),
        random_normalization_required=sum(r['forward_check']['upstream_would_randomly_normalize'] for r in eligible),
        metadata_records_with_normalization_factor=sum(r['normalization_factor_recorded'] for r in records),
        new_methods_scored=False, gate_changed=False, inverse_audio_saved=False,
        conclusion='Pinned EQ operators can have nonzero cross-correlation lag with no delay line. This does not resolve the locked lag gate or prove the cause of real S/V lags. Full absolute-level inversion also needs missing normalization/DC information.')
    put(dest/'result.json', result)
    record(ctx, 'v16_operator_provenance_val', [dest/'intent.json',dest/'result.json',dest/'records.json'],
        status=result['status'],split='official_val',seed=20261108)
    print(json.dumps(result),flush=True)


if __name__ == '__main__':
    main()
