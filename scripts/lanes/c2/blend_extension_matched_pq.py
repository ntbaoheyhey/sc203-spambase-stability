"""Pair E3 with blend on completed DEV_FIT sources outside the original four-source cohort."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
C2_OUTPUT = ROOT / 'outputs/lanes/c2'
STRENGTHS = (0, 250, 500, 750, 1000)


def completed_sources(table, arms, metrics):
    request = json.loads((C2_OUTPUT / 'requests/v34_e3_iad_devfit32_full.json').read_text())
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the exploratory E3 DEV_FIT request')
    members = {r['row_id']: r['source_id'] for r in request['items']}
    pilot = json.loads((C2_OUTPUT / 'devfit4_coverage_v33.json').read_text())
    original = {members[key] for key in pilot['canonical_row_ids']}
    counts = Counter(sid for sid in members.values() if sid not in original)
    scores = {}
    with table.open(newline='') as stream:
        for row in csv.DictReader(stream):
            sid, arm, metric = row['source_id'], row['arm'], row['metric']
            if sid not in counts or arm not in arms or metric not in metrics:
                continue
            if (not row['value'] or int(row['n_eligible']) != counts[sid]
                    or int(row['n_variants']) != counts[sid]):
                continue
            key = sid, arm, metric
            value = float(row['value'])
            if key in scores or not np.isfinite(value):
                raise ValueError(f'Invalid or duplicate score for {key}')
            scores[key] = value
    selected = sorted(sid for sid in counts if all((sid, a, k) in scores for a in arms for k in metrics))
    if not selected:
        raise ValueError('No additional source has a complete PQ and fidelity grid')
    matrix = np.array([[[scores[sid, arm, k] for k in metrics] for arm in arms] for sid in selected])
    return selected, counts, matrix


def mean_crossings(alpha, curve_pq, target):
    """Each [start, end] is a matching point or a complete flat segment on the mean curve."""
    intervals = []
    for j, (left, right) in enumerate(zip(curve_pq, curve_pq[1:])):
        if abs(right - left) < 1e-12:
            if abs(target - left) >= 1e-12:
                continue
            start, end = alpha[j], alpha[j + 1]
        elif min(left, right) <= target <= max(left, right):
            start = end = alpha[j] + (target - left) / (right - left) * (alpha[j + 1] - alpha[j])
        else:
            continue
        if intervals and abs(intervals[-1][1] - start) < 1e-12:
            intervals[-1][1] = end
        else:
            intervals.append([start, end])
    return intervals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_scores', type=Path, help='C3 source_arm_metric.csv from the blend checkpoint')
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='Checkout containing C3 numerical helpers')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import GRID, METRICS, matched_fidelity

    arms = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS] + GRID
    ids, counts, source = completed_sources(args.source_scores, arms, METRICS)
    n = len(ids)
    means = source.mean(axis=0, keepdims=True)
    if n > 1:
        means = np.concatenate((means, source[draws(n)].mean(axis=1)))
    controls = means[:, len(STRENGTHS):, :]
    alpha = np.arange(len(GRID)) / (len(GRID) - 1)
    rows = []
    for i, strength in enumerate(STRENGTHS):
        target = means[:, i, :]
        gaps = matched_fidelity(target, controls)
        point, boot = gaps[0], gaps[1:]
        valid = np.isfinite(boot).all(axis=1)
        hits = mean_crossings(alpha, controls[0, :, 0], target[0, 0])
        has_point = bool(np.isfinite(point).all())
        if has_point != bool(hits):
            raise ValueError('Mean crossing and C3 fidelity support disagree')
        for k, metric in enumerate(METRICS[1:]):
            lo, hi = np.quantile(boot[valid, k], [.025, .975]) if valid.any() else (None, None)
            full_ci = has_point and len(boot) and valid.all()
            rows.append(dict(e3_w=strength / 1000, metric=metric, n_sources=n, target_sources=len(counts),
                             n_pairs=sum(counts[sid] for sid in ids), target_pairs=sum(counts.values()),
                             target_pq=target[0, 0], min_blend_pq=controls[0, :, 0].min(),
                             max_blend_pq=controls[0, :, 0].max(), mean_crossing_intervals=json.dumps(hits),
                             point_supported=has_point, delta=point[k] if has_point else None,
                             lo=lo if full_ci else None, hi=hi if full_ci else None,
                             conditional_lo=lo, conditional_hi=hi, supported_draws=int(valid.sum()),
                             missing_draws=int((~valid).sum()), draws=len(boot),
                             seed=SEED if len(boot) else None, source_ids=' '.join(ids)))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
