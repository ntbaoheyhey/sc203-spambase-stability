"""Numerical diagnosis of cached baseline vectors; never a replacement score."""
from common import *
from decimal import Decimal, localcontext
import csv
import numpy as np


def decimal_kl(a, b, precision):
    # Convert binary float values exactly before doing high precision arithmetic.
    with localcontext() as ctx:
        ctx.prec = precision
        tiny = Decimal('1e-10')
        a = [Decimal.from_float(float(x)) for x in a]
        b = [Decimal.from_float(float(x)) for x in b]
        p = [x / (sum(a) + tiny) for x in a]
        q = [x / (sum(b) + tiny) for x in b]
        return float(sum(x * ((x + tiny) / (y + tiny)).ln() for x, y in zip(p, q)) * 1000)


def arithmetic(a, b, dtype):
    a, b = a.astype(dtype), b.astype(dtype)
    tiny = dtype(1e-10)
    p = a / (np.sum(a) + tiny)
    q = b / (np.sum(b) + tiny)
    terms = p * np.log((p + tiny) / (q + tiny))
    standard = float(np.sum(terms)) * 1000
    stable_terms = p * np.log1p((p - q) / (q + tiny))
    stable = float(np.sum(stable_terms)) * 1000
    return dict(standard=standard, log1p_diagnostic=stable,
                sum_p=float(np.sum(p, dtype=np.float64)),
                sum_q=float(np.sum(q, dtype=np.float64)),
                sum_abs_terms_x1000=float(np.sum(np.abs(terms), dtype=np.float64)) * 1000)


def main():
    ctx = launch('kl-precision-audit', __file__, parameters=dict(
        cached_baselines_only=True, new_audio_scored=False, new_methods_scored=False,
        decimal_precision=[50, 80], dtype=['float32', 'float64'],
        gate_relative=1e-6, gate_absolute_floor=1e-12,
        purpose='Quantify arithmetic sensitivity at fixed cached mel means; no gate amendment'))
    dest = OUT / 'kl-precision-audit'; dest.mkdir()
    source = OUT / 'local-only/kaggle-cpu-parity-collected-v2/parity50/mean_mel_vectors.npz'
    score_path = OUT / 'local-only/run1400_handoff_light/raw_metrics/evaluation/per_sample.csv'
    vec = np.load(source, allow_pickle=False)
    expected = {(r['sample_id'], r['branch']): float(r['value'])
        for r in csv.DictReader(score_path.open(encoding='utf-8-sig')) if r['metric'] == 'kl_x1000'}
    ids = sorted({k.rsplit('_', 1)[0] for k in vec.files})
    assert len(ids) == 50 and len(vec.files) == 200
    put(dest / 'intent.json', dict(utc=now(), inputs=[artifact(source), artifact(score_path)],
        parameters=ctx['parameters'], sample_ids=ids))
    records = []
    for sid in ids:
        stop()
        for branch in ['input', 'vae', 'sonicmaster']:
            a, b = vec[sid+'_'+branch], vec[sid+'_clean']
            assert a.dtype == b.dtype == np.float32
            assert np.isfinite(a).all() and np.isfinite(b).all()
            assert np.all(a < 0) and np.all(b < 0)
            ref50, ref80 = [decimal_kl(a, b, p) for p in [50, 80]]
            f32, f64 = [arithmetic(a, b, dtype) for dtype in [np.float32, np.float64]]
            target = expected[sid, branch]
            tol = max(abs(target) * 1e-6, 1e-12)
            records.append(dict(sample_id=sid, branch=branch, original=target,
                tolerance=tol, decimal50_x1000=ref50, decimal80_x1000=ref80,
                float32=f32, float64=f64,
                float32_abs_error_at_fixed_means=abs(f32['standard']-ref80),
                float64_abs_error_at_fixed_means=abs(f64['standard']-ref80),
                float32_error_exceeds_original_tolerance=abs(f32['standard']-ref80)>tol,
                float32_log1p_error=abs(f32['log1p_diagnostic']-ref80),
                original_abs_difference_from_cached_reference=abs(target-ref80)))
    checks = dict(decimal_precision_converged=all(r['decimal50_x1000']==r['decimal80_x1000'] for r in records),
        float64_matches_decimal_within_1e_minus9_x1000=all(r['float64_abs_error_at_fixed_means']<1e-9 for r in records))
    result = dict(utc=now(), status='DIAGNOSTIC_COMPLETE' if all(checks.values()) else 'FAIL',
        samples=50, pairs=len(records), checks=checks,
        float32_error_exceeds_original_tolerance=sum(r['float32_error_exceeds_original_tolerance'] for r in records),
        max_float32_abs_error_at_fixed_means=max(r['float32_abs_error_at_fixed_means'] for r in records),
        median_float32_abs_error_at_fixed_means=float(np.median([r['float32_abs_error_at_fixed_means'] for r in records])),
        max_float64_abs_error_at_fixed_means=max(r['float64_abs_error_at_fixed_means'] for r in records),
        max_float32_normalization_sum_error=max(abs(r['float32'][k]-1.) for r in records for k in ['sum_p','sum_q']),
        float32_log1p_more_accurate_pairs=sum(r['float32_log1p_error']<r['float32_abs_error_at_fixed_means'] for r in records),
        original_negative_values=sum(r['original']<0 for r in records),
        original_gate='FAIL_UNCHANGED', replacement_metric_authorized=False,
        original_runtime_cause_identified=False, new_methods_scored=False,
        limitation='Fixed means isolate downstream arithmetic only. Original full mel matrices/builds are unavailable; this does not identify original runtime differences or establish float64 as the canonical metric.')
    put(dest / 'records.json', records); put(dest / 'result.json', result)
    record(ctx, 'v16_kl_precision_audit', [dest/'intent.json', dest/'records.json', dest/'result.json'],
           status=result['status'], split='official_test_cached_baselines')
    print(json.dumps(result), flush=True)
    assert all(checks.values())


if __name__ == '__main__': main()
