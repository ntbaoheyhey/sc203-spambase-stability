"""Source-paired K1 statistics on Kaggle; no audio decoding or new labels."""
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time
import unittest


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_summary(values, source_ids, draws=10000, seed=20261115):
    import numpy as np
    grouped = {}
    missing = 0
    for value, source in zip(values, source_ids):
        if value is None or not np.isfinite(value):
            missing += 1
            continue
        grouped.setdefault(source, []).append(float(value))
    means = np.array([np.mean(grouped[s]) for s in sorted(grouped)])
    count = sum(len(v) for v in grouped.values())
    if not len(means):
        return dict(mean=None, ci_low=None, ci_high=None, n_sources=0,
                    n_items=0, missing_items=missing, min=None, max=None)
    all_values = [v for row in grouped.values() for v in row]
    indices = np.random.default_rng(seed).integers(0, len(means), (draws, len(means)))
    low, high = np.quantile(means[indices].mean(axis=1), [.025, .975])
    return dict(mean=float(means.mean()), ci_low=float(low), ci_high=float(high),
                n_sources=len(means), n_items=count, missing_items=missing,
                min=min(all_values), max=max(all_values))


class Fixtures(unittest.TestCase):
    def test_source_weighting(self):
        row = source_summary([0, 0, 0, 10], ['a', 'a', 'a', 'b'], 100)
        self.assertEqual(row['mean'], 5)
        self.assertEqual(row['n_sources'], 2)

    def test_paired_sign_and_identity(self):
        self.assertEqual(source_summary([-2, -2], ['a', 'b'], 100)['ci_high'], -2)
        self.assertEqual(source_summary([0, 0], ['a', 'b'], 100)['ci_low'], 0)

    def test_missing_is_not_zero(self):
        row = source_summary([None, 4], ['a', 'b'], 100)
        self.assertEqual((row['mean'], row['n_items'], row['missing_items']), (4, 1, 1))
        self.assertIsNone(source_summary([None], ['a'], 100)['mean'])


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only statistics'
    import numpy as np
    from runlog import append_run, FIELDS
    start = time.perf_counter()
    out = Path('k1-synthesis'); out.mkdir()
    with (out/'tests.log').open('w') as stream:
        tests = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(Fixtures))
    assert tests.wasSuccessful()
    regions, diagnostics = [], []
    input_receipts = []
    for pin in spec['parts']:
        matches = [p for p in Path('/kaggle/input').rglob('k1-score/result.json')
                   if sha(p) == pin['result_sha256']]
        assert len(matches) == 1
        root = matches[0].parent
        result = json.loads(matches[0].read_text())
        assert result['status'] == 'COMPLETE_K1_PINNED_SCORE_PART'
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['n_items'] == 12 and result['n_sources'] == 6
        for name in ['per_region.jsonl', 'diagnostics.jsonl', 'local_1s.jsonl']:
            assert sha(root/name) == pin[name+'_sha256']
        regions.extend(json.loads(s) for s in (root/'per_region.jsonl').read_text().splitlines())
        diagnostics.extend(json.loads(s) for s in (root/'diagnostics.jsonl').read_text().splitlines())
        input_receipts.append(pin)
    expected = {r['id']: r for r in spec['cohort_rows']}
    assert len(expected) == 24
    assert {r['item_id'] for r in regions} == set(expected)
    assert {r['source_id'] for r in regions} == {r['source_id'] for r in expected.values()}
    assert len(regions) == 1200 and len(diagnostics) == 72
    index = {(r['item_id'], r['arm'], r['region'], r['aligned']): r for r in regions}
    assert len(index) == len(regions), 'Duplicate score observation'
    for row in regions:
        assert row['source_id'] == expected[row['item_id']]['source_id']
    metrics = ['si_sdr_local', 'lsd_local', 'mel_ssim', 'kl_x1000', 'pq', 'visqol']
    grouped = {}
    for row in regions:
        grouped.setdefault((row['arm'], row['region'], row['aligned']), []).append(row)
    absolute = []
    for (arm, region, aligned), rows in sorted(grouped.items()):
        for metric in metrics:
            absolute.append(dict(arm=arm, region=region, aligned=aligned, metric=metric,
                **source_summary([r.get(metric) for r in rows], [r['source_id'] for r in rows])))
    contrasts, item_deltas = [], []
    names = sorted({r['region'] for r in regions})
    for candidate, reference in [('S_off', 'S_on'), ('S_fix', 'S_on'),
                                 ('S_fix', 'S_off'), ('chunk2', 'S_on')]:
        for region in names:
            if candidate == 'chunk2' and region != '20_30':
                continue
            for aligned in [False, True]:
                for metric in metrics:
                    values, sources = [], []
                    for item_id in sorted(expected):
                        a = index.get((item_id, candidate, region, aligned))
                        b = index.get((item_id, reference, region, aligned))
                        if a is None or b is None:
                            value = None
                        else:
                            u, v = a.get(metric), b.get(metric)
                            value = float(u-v) if u is not None and v is not None and np.isfinite([u, v]).all() else None
                        values.append(value); sources.append(expected[item_id]['source_id'])
                        item_deltas.append(dict(item_id=item_id, source_id=sources[-1],
                            candidate=candidate, reference=reference, region=region,
                            aligned=aligned, metric=metric, delta=value,
                            candidate_frames=a['support']['common_frames'] if a else None,
                            reference_frames=b['support']['common_frames'] if b else None))
                    contrasts.append(dict(candidate=candidate, reference=reference, region=region,
                        aligned=aligned, metric=metric, **source_summary(values, sources)))
    def contrast(candidate, region, metric, aligned=False):
        return next(r for r in contrasts if r['candidate'] == candidate and r['reference'] == 'S_on'
                    and r['region'] == region and r['metric'] == metric and r['aligned'] == aligned)
    early = contrast('S_off', '0_19.9', 'si_sdr_local')
    early_items = [r for r in item_deltas if r['candidate'] == 'S_off' and r['reference'] == 'S_on'
                   and r['region'] == '0_19.9' and r['metric'] == 'si_sdr_local' and not r['aligned']]
    early_violations = [r['item_id'] for r in early_items if r['delta'] is not None and abs(r['delta']) >= .05]
    fix_metrics = {m: contrast('S_fix', '20_30', m) for m in ['si_sdr_local', 'mel_ssim']}
    fixed_thresholds = {'si_sdr_local': 1., 'mel_ssim': .01}
    fix_complete = all(r['n_items'] == 24 and r['n_sources'] == 12 for r in fix_metrics.values())
    fix_pass = fix_complete and all(abs(r['mean']) <= fixed_thresholds[m] for m, r in fix_metrics.items())
    tail = {m: contrast('S_off', '20_30', m) for m in ['pq', 'visqol']}
    tail_checks = {m: 'PASS' if r['n_items'] == 24 and r['ci_high'] < 0 else
                   'FAIL' if r['n_items'] == 24 else 'INCONCLUSIVE' for m, r in tail.items()}
    hypotheses = {
        'H-K1a': dict(verdict='INCONCLUSIVE' if early['n_items'] != 24 else 'FAIL' if early_violations else 'PASS',
                      statistic=early, violations=early_violations, margin_db=.05, rule='every_clip_raw'),
        'H-K1b': dict(verdict='INCONCLUSIVE', reason='E9 audio validation/threshold not available; peaks descriptive'),
        'H-K1c': dict(verdict='INCONCLUSIVE' if not fix_complete else 'PASS' if fix_pass else 'FAIL',
                      rule='raw source-paired mean', metrics=fix_metrics, margins=fixed_thresholds,
                      item_violations={m: sum(r['delta'] is not None and abs(r['delta']) > limit
                          for r in item_deltas if r['candidate'] == 'S_fix' and r['reference'] == 'S_on'
                          and r['region'] == '20_30' and r['metric'] == m and not r['aligned'])
                          for m, limit in fixed_thresholds.items()}),
        'H-K1d': dict(verdict='INCONCLUSIVE', reason='E9 validated fire rates unavailable',
                      metric_criteria=tail_checks, metrics=tail, E9_fire_rates=None),
    }
    peak_rows = []
    for row in diagnostics:
        for method in ['xcorr', 'gcc_phat']:
            peaks = row['seam_peaks'][method]['peaks']
            near0 = [p for p in peaks if abs(p['lag_samples']) <= 44]
            near2040 = [p for p in peaks if abs(p['lag_samples']+2040) <= 44]
            windows = row['E9_vs_C']['windows']
            tail_features = [w['target_excess'] for w in windows
                             if w['start_s'] >= 21 and w['end_s'] <= 29 and w.get('available')]
            peak_rows.append(dict(item_id=row['item_id'], source_id=row['source_id'], arm=row['arm'],
                method=method, zero_peak=bool(near0), minus2040_peak=bool(near2040),
                both_peaks=bool(near0 and near2040), peak_lags=[p['lag_samples'] for p in peaks],
                E9_tail_target_excess=float(np.median(tail_features)) if tail_features else None,
                E9_status='UNVALIDATED_FEATURE_ONLY'))
    def write_csv(name, rows):
        with (out/name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    write_csv('absolute.csv', absolute); write_csv('contrasts.csv', contrasts)
    write_csv('item_deltas.csv', item_deltas); write_csv('seam_peaks.csv', peak_rows)
    (out/'hypotheses.json').write_text(json.dumps(hypotheses, indent=2, allow_nan=False)+'\n')
    @dataclass
    class Config:
        mode: str = 'DIAGNOSTIC_CPU'; persistent: bool = False; two_gpu: bool = False
        vae_fp16: bool = False; amp: bool = False; skip_redundant: bool = False
        steps: int = 0; solver: str = 'none'; guidance: float = 1.; seed: int = 20261115
        vae_mode: str = 'none'; prompt_mode: str = 'none'; input_gain: str = 'none'
        clamp: bool = False; stitch: str = 'none'
    elapsed = time.perf_counter()-start
    append_run(out/'RUN_REGISTRY.csv', spec, Config(),
        dict(id='K1_24_source_paired_statistics', source_id='12_locked_sources', official_split='train'), elapsed,
        dict(operation='K1_source_bootstrap',n_items=24,n_sources=12,draws=10000,
             audio_calls=0,model_calls=0,scoring_gpu_h=0,detector_labels_produced=0))
    with (out/'RUN_REGISTRY.csv').open() as stream: registry = list(csv.DictReader(stream))
    for row in registry: row['gpu_h']='0'; row['metrics_ref']=spec['kernel_ref']+'/k1-synthesis/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    result = dict(status='COMPLETE_K1_SHORT_SYNTHESIS', n_items=24, n_sources=12,
        n_region_rows=len(regions), n_tests=tests.testsRun, tests_pass=True,
        hypotheses=hypotheses, inputs=input_receipts, cohort_sha256=spec['cohort_sha256'],
        bootstrap=dict(draws=10000,seed=20261115,method='percentile',unit='source',
                       within_source='mean of paired item differences',ci='unadjusted descriptive 95%'),
        long_proxy_status='SEPARATE_JOB_PENDING', audio_calls=0, model_calls=0, training_steps=0,
        detector_labels_produced=0, wall_s=elapsed, gpu_h=0,
        outputs=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file()])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],n_items=24,wall_s=elapsed,
                         hypotheses={k:v['verdict'] for k,v in hypotheses.items()})),flush=True)
