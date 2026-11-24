"""Pair E3 with blend at matched PQ on the extension cohort or a locked DEV_FIT panel."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from blend_grid_v34 import blend_grid, grid_columns, score_rows


ROOT = Path(__file__).resolve().parents[3]
C2_OUTPUT = ROOT / 'outputs/lanes/c2'
STRENGTHS = (0, 250, 500, 750, 1000)


def completed_sources(table, arms, metrics, *, include_pilot=False, scope='DEV_FIT32',
                      require_all_blend_arms=True):
    request = json.loads((C2_OUTPUT / 'requests/v34_e3_iad_devfit32_full.json').read_text())
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the exploratory E3 DEV_FIT request')
    members = {r['row_id']: r for r in request['items']}
    if scope in ('FOCUS_union', 'vocal_panel'):
        from e0_focus_v34 import population
        _, vocal, focus = population(members)
        eligible = vocal if scope == 'vocal_panel' else focus
    elif scope == 'DEV_FIT32':
        eligible = members.keys()
    else:
        raise ValueError(f'Unknown DEV_FIT population {scope}')
    counts = Counter(members[key]['source_id'] for key in eligible)
    input_scope = scope
    if scope == 'vocal_panel':
        # C3's ordinary source table averages all variants. The locked upstream
        # vocal label covers the entire source, so these are the vocal-panel means.
        whole = Counter(r['source_id'] for r in members.values())
        if any(n != whole[sid] for sid, n in counts.items()):
            raise ValueError('Partial-source vocal labels require variant-level scores')
        input_scope = 'DEV_FIT32'
    if not include_pilot:
        pilot = json.loads((C2_OUTPUT / 'devfit4_coverage_v33.json').read_text())
        for sid in {members[key]['source_id'] for key in pilot['canonical_row_ids']}:
            counts.pop(sid, None)
    scores = {}
    for row in score_rows(table, arms, require_all_blend_arms=require_all_blend_arms):
        if scope == 'FOCUS_union' and 'scope' not in row:
            raise ValueError('FOCUS requires source means explicitly marked scope=FOCUS_union')
        if (row.get('scope') or 'DEV_FIT32') != input_scope:
            continue
        sid, arm, metric = row['source_id'], row['arm'], row['metric']
        if sid not in counts or metric not in metrics:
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
        raise ValueError('No source in the requested cohort has a complete PQ and fidelity grid')
    matrix = np.array([[[scores[sid, arm, k] for k in metrics] for arm in arms] for sid in selected])
    return selected, counts, matrix


def resampled_means(source, draws):
    point = source.mean(axis=0, keepdims=True)
    if len(source) == 1:
        return point
    return np.concatenate((point, source[draws(len(source))].mean(axis=1)))


def mean_crossings(alpha, curve_pq, target, *, crossing_fractions=None):
    """Each [start, end] is a matching point or a complete flat segment on the mean curve."""
    intervals = []
    if crossing_fractions is not None:
        curve = np.asarray(curve_pq, dtype=float)[None, :, None]
        for j, lower, upper in crossing_fractions(np.array([[target]]), curve):
            if not np.isfinite(lower[0]):
                continue
            start, end = [(1 - f) * alpha[j] + f * alpha[j + 1] for f in (lower[0], upper[0])]
            if intervals and intervals[-1][1] == start:
                intervals[-1][1] = end
            else:
                intervals.append([start, end])
        return intervals

    # Earlier C3 pins used a tolerance for a flat segment and did not expose its fractions.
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


def single_curve_estimates(target, controls, coordinates):
    """Use the strongest control at every PQ crossing, independently for each fidelity."""
    import matched_power_v34
    from matched_power_v34 import METRICS, matched_fidelity

    gaps = matched_fidelity(target, controls)
    point, boot = gaps[0], gaps[1:]
    valid = np.isfinite(boot).all(axis=1)
    hits = mean_crossings(coordinates, controls[0, :, 0], target[0, 0],
                          crossing_fractions=getattr(matched_power_v34, 'crossing_fractions', None))
    has_point = bool(np.isfinite(point).all())
    if has_point != bool(hits):
        raise ValueError('Mean crossing and C3 fidelity support disagree')
    estimates = {}
    for k, metric in enumerate(METRICS[1:]):
        lo, hi = np.quantile(boot[valid, k], [.025, .975]) if valid.any() else (None, None)
        full_ci = has_point and len(boot) > 0 and valid.all()
        estimates[metric] = dict(point_supported=has_point, delta=point[k] if has_point else None,
                                 lo=lo if full_ci else None, hi=hi if full_ci else None,
                                 conditional_lo=lo, conditional_hi=hi, supported_draws=int(valid.sum()),
                                 missing_draws=int((~valid).sum()), draws=len(boot))
    return hits, estimates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_scores', type=Path, help='C3 source_arm_metric.csv from the blend checkpoint')
    parser.add_argument('--scope', choices=('extension', 'DEV_FIT32', 'FOCUS_union', 'vocal_panel'), default='extension',
                        help='The extension excludes the four original sources. FOCUS requires its masked source table.')
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='Checkout containing C3 numerical helpers')
    parser.add_argument('--blend-request', type=Path, help='C4 DEV_FIT request with blend_alpha for the scored grid')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import METRICS

    blend_arms, alpha = blend_grid(args.blend_request)
    arms = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS] + blend_arms
    extension = args.scope == 'extension'
    ids, counts, source = completed_sources(args.source_scores, arms, METRICS, include_pilot=not extension,
                                           scope='DEV_FIT32' if extension else args.scope)
    n = len(ids)
    means = resampled_means(source, draws)
    controls = means[:, len(STRENGTHS):, :]
    grid = grid_columns(blend_arms, alpha)
    if not extension:
        grid.update(scope=args.scope, grid_points=len(alpha))
    rows = []
    for i, strength in enumerate(STRENGTHS):
        target = means[:, i, :]
        hits, estimates = single_curve_estimates(target, controls, alpha)
        for metric, estimate in estimates.items():
            rows.append(dict(e3_w=strength / 1000, metric=metric, n_sources=n, target_sources=len(counts),
                             n_pairs=sum(counts[sid] for sid in ids), target_pairs=sum(counts.values()),
                             target_pq=target[0, 0], min_blend_pq=controls[0, :, 0].min(),
                             max_blend_pq=controls[0, :, 0].max(), mean_crossing_intervals=json.dumps(hits),
                             **estimate, seed=SEED if estimate['draws'] else None, source_ids=' '.join(ids), **grid))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
