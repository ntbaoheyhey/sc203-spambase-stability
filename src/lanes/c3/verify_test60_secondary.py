"""Prereg-derived secondary estimator; no C1 analysis imports."""
from collections import Counter
import hashlib
import json
import math
import platform
import time
from pathlib import Path
import numpy as np


def finite(value):
    return value is not None and math.isfinite(value)


def equal_point(a, b):
    if a is None or b is None:
        return a is None and b is None
    return bool(abs(a-b) <= 1e-9*max(abs(a), abs(b)))


def plans_for(cohort, seed):
    rng = np.random.default_rng(seed)
    output = {}
    for label, size in [('vocal', 8), ('no_vocal', 2)]:
        members = [r for r in cohort if r['vocal_class'] == label]
        groups = sorted({r['group'] for r in members})
        assert len(members) == 6*size and len(groups) == 6
        blocks = {}
        for group in groups:
            ix = np.array([i for i, r in enumerate(members) if r['group'] == group])
            assert len(ix) == size
            blocks[group] = ix[rng.integers(size, size=(10000, size))]
        blocks['ALL'] = np.concatenate([blocks[g] for g in groups], axis=1)
        output[label] = (members, blocks)
    return output


def summary(values, members, indices, group):
    selected = [i for i, r in enumerate(members) if group == 'ALL' or r['group'] == group]
    x = np.array([float(v) if finite(v) else np.nan for v in values], dtype=np.float64)
    observed = x[selected]
    ok = np.isfinite(observed)
    n = int(ok.sum())
    missing = [members[i]['source_id'] for i in selected if not np.isfinite(x[i])]
    if not n:
        return dict(mean=None, ci95=None, n=0, expected_n=len(selected), finite_draws=0,
                    missing_ids=missing, status='NA_NO_FINITE_SOURCE')
    draws = x[indices]
    count = np.isfinite(draws).sum(axis=1)
    good = count > 0
    means = np.nansum(draws[good], axis=1)/count[good]
    return dict(mean=float(observed[ok].mean()),
                ci95=np.quantile(means, [.025, .975], method='linear').tolist(),
                n=n, expected_n=len(selected), finite_draws=int(good.sum()),
                missing_ids=missing,
                status='COMPLETE' if n == len(selected) else 'DESCRIPTIVE_AVAILABLE_VALUES_WITH_MISSINGNESS')


def value_for(row, metric):
    if row is None:
        return None
    if metric in ['mel_ssim', 'visqol', 'kl']:
        return row['quality'].get(metric)
    if metric in ['loss_mel_ssim', 'loss_visqol']:
        name = metric.removeprefix('loss_')
        a, b = row['self_quality'].get(name), row['quality'].get(name)
        return a-b if finite(a) and finite(b) else None
    if metric == 'si_sdr':
        s = row.get('si_sdr', {})
        return s.get('value') if s.get('status') == 'FINITE' else None
    if metric == 'delta_pq':
        a, b = row.get('pq_candidate'), row.get('pq_reference')
        return a-b if finite(a) and finite(b) else None
    if metric in row:
        return row[metric]
    features = row.get('vocal_features') or {}
    if metric == 'pitch_median_absolute_cents':
        return features.get(metric) if features.get('jointly_voiced_frames', 0) >= 100 else None
    if metric == 'flatness_mean_absolute_difference':
        return features.get(metric) if features.get('jointly_voiced_frames', 0) >= 1 else None
    return features.get(metric)


def run_secondary(payload):
    assert Path.cwd().parts[:3] == ('/', 'kaggle', 'working'), 'Kaggle only'
    assert np.__version__ == '2.1.3'
    started = time.monotonic()
    cohort = payload['cohort']
    assert len(cohort) == len({r['source_id'] for r in cohort}) == 60
    plans = plans_for(cohort, 20261118)
    plan_hashes = {}
    for label, (members, blocks) in plans.items():
        receipt = payload['draw_receipt']['classes'][label]
        assert [r['source_id'] for r in members] == receipt['source_ids']
        sha = hashlib.sha256(blocks['ALL'].astype('<i8').tobytes()).hexdigest()
        assert sha == receipt['indices_sha256']
        plan_hashes[label] = sha
    index = {}
    fields = ['separator', 'stem', 'aligned', 'region', 'contrast']
    arithmetic = []
    for row in payload['rows']:
        key = tuple(row[k] for k in fields)+(row['source_id'],)
        assert key not in index
        index[key] = row
        checks = {}
        if payload['kind'] == 'core':
            for metric in ['mel_ssim', 'visqol']:
                checks['loss_'+metric] = equal_point(value_for(row, 'loss_'+metric), row['loss'].get(metric))
            if row['separator'] != 'mixture':
                f = max([payload['calibration'][row['separator']],
                         *[v for v in row['cross_separator_c'].values() if finite(v)]])
                checks['floor'] = equal_point(f, row['floor'])
        else:
            checks['delta_pq'] = equal_point(value_for(row, 'delta_pq'), row.get('delta_pq'))
        if not all(checks.values()):
            arithmetic.append(dict(key=list(key), checks=checks))
    stems = ['mixture'] if payload['separator'] == 'mixture' else ['vocal', 'accompaniment']
    source_ids = [r['source_id'] for r in cohort]
    required_rows = {(payload['separator'], stem, aligned, region, contrast, sid)
                     for stem in stems for aligned in [False, True] for region in ['whole','head','tail']
                     for contrast in ['A','B','I','J'] for sid in source_ids}
    assert set(index) == required_rows
    core_metrics = ['candidate_rms','distance','floor','kl','loss_mel_ssim','loss_visqol',
                    'mel_ssim','reference_rms','si_sdr','visqol']
    feature_metrics = ['candidate_voiced_frames','flatness_mean_absolute_difference',
                       'jointly_voiced_frames','pitch_median_absolute_cents','reference_voiced_frames',
                       'total_frames','voiced_disagreement']
    required_tables = set()
    for stem in stems:
        metrics = core_metrics if payload['kind'] == 'core' else (
            ['delta_pq','pq_candidate','pq_reference']+(feature_metrics if stem == 'vocal' else []))
        for aligned in [False, True]:
            for region in ['whole','head','tail']:
                for contrast in ['A','B','I','J']:
                    for metric in metrics:
                        for label, (members, blocks) in plans.items():
                            for group in blocks:
                                required_tables.add((payload['separator'],stem,aligned,region,contrast,metric,label,group))
    actual_tables = {tuple(t[k] for k in fields+['metric','vocal_class','group']) for t in payload['tables']}
    assert actual_tables == required_tables
    comparisons = []
    mc_plans = {}

    def compare(expected, values, selector):
        label, group = expected['vocal_class'], expected['group']
        members, blocks = plans[label]
        got = summary(values, members, blocks[group], group)
        missingness = all(got[k] == expected[k] for k in ['n', 'expected_n', 'finite_draws', 'missing_ids', 'status'])
        point = equal_point(got['mean'], expected['mean'])
        same_ci = got['ci95'] == expected['ci95']
        status = 'MATCH_INDEPENDENT' if point and same_ci and missingness else 'MISMATCH'
        detail = {}
        if point and missingness and not same_ci and got['ci95'] is not None and expected['ci95'] is not None:
            intervals = []
            for seed in range(20263200, 20263220):
                if seed not in mc_plans:
                    mc_plans[seed] = plans_for(cohort, seed)
                intervals.append(summary(values, members, mc_plans[seed][label][1][group], group)['ci95'])
            assert all(x is not None for x in intervals)
            sd = np.std(intervals, axis=0, ddof=1)
            bound = 3*math.sqrt(2)*sd
            difference = np.abs(np.array(got['ci95'])-expected['ci95'])
            if np.all(difference <= bound):
                status = 'MATCH_WITHIN_MC'
            detail = dict(endpoint_mc_sd=sd.tolist(), bound=bound.tolist(), ci_abs_difference=difference.tolist())
        comparisons.append(dict(selector=selector, status=status, point_match=point,
                                missingness_match=missingness, recomputed=got, **detail))

    seen = set()
    for number, table in enumerate(payload['tables']):
        key = tuple(table[k] for k in fields)
        full_key = key+(table['metric'], table['vocal_class'], table['group'])
        assert full_key not in seen
        seen.add(full_key)
        members = plans[table['vocal_class']][0]
        values = [value_for(index.get(key+(r['source_id'],)), table['metric']) for r in members]
        compare(table, values, dict(table_index=number, **{k:table[k] for k in fields+['metric','vocal_class','group']}))
        if number % 1000 == 0:
            print(json.dumps(dict(event='TABLE_PROGRESS', done=number, total=len(payload['tables']))), flush=True)
    leak_index = {}
    for row in payload.get('leakage_rows', []):
        key = (row['separator'], row['version'], row['source_id'])
        assert key not in leak_index
        value = 10*math.log10((row['vocal_energy']+1e-12)/(row['mixture_energy']+1e-12))
        leak_index[key] = value
        if not equal_point(value, row['leakage_db']):
            arithmetic.append(dict(key=list(key), checks=dict(leakage_db=False)))
    for number, table in enumerate(payload.get('leakage_tables', [])):
        values = [leak_index.get((table['separator'], table['version'], r['source_id'])) for r in plans[table['vocal_class']][0]]
        compare(table, values, dict(leakage_table_index=number, **{k:table[k] for k in ['separator','version','vocal_class','group']}))
    dest = Path('c3-test60-secondary')
    dest.mkdir(exist_ok=True)
    partitions = []
    for start in range(0, len(comparisons), 500):
        name = 'comparisons-'+str(start//500).zfill(3)+'.json'
        raw = (json.dumps(comparisons[start:start+500], separators=(',', ':'), allow_nan=False)+'\n').encode()
        (dest/name).write_bytes(raw)
        partitions.append(dict(path=name, start=start, count=len(comparisons[start:start+500]), sha256=hashlib.sha256(raw).hexdigest()))
    result = dict(status='COMPLETE_C3_TEST60_SECONDARY_VERIFICATION', compute_location='Kaggle',
                  kind=payload['kind'], separator=payload['separator'], rows=len(payload['rows']),
                  tables=len(payload['tables']), leakage_tables=len(payload.get('leakage_tables', [])),
                  counts=dict(Counter(r['status'] for r in comparisons)), comparison_partitions=partitions,
                  arithmetic_failures=arithmetic, all_missingness_match=all(r['missingness_match'] for r in comparisons),
                  missingness_statuses=dict(Counter(r['recomputed']['status'] for r in comparisons)),
                  input_region_missing=payload['region_missing'], plan_sha256=plan_hashes,
                  seed=20261118, draws=10000, mc_seeds=sorted(mc_plans),
                  c1_analysis_imported=False, waveform_metrics_recomputed=False,
                  no_tuning=True, official_test_outside_subset_accessed=False, verdict_changed=False,
                  python=platform.python_version(), numpy=np.__version__, wall_s=time.monotonic()-started)
    (dest/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['status','kind','separator','counts','all_missingness_match']}), flush=True)
