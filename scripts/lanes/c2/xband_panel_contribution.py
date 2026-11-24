"""Decompose a paired conditioning contrast into single-xband and remaining variants."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import completed_sources, mean_crossings, resampled_means
from xband_source_sensitivity import ARMS, ROOT, SCORES, STRENGTHS, read_panel


def weighted_xband(sources, counts, matrix, xband_sources, xband_counts, xband_matrix):
    """Use the original within-source denominator after the panel mask has been applied."""
    result = np.zeros_like(matrix, dtype=float)
    weights = np.zeros(len(sources))
    index = {sid: i for i, sid in enumerate(xband_sources)}
    for i, sid in enumerate(sources):
        if sid not in index:
            continue
        if not 0 < xband_counts[sid] <= counts[sid]:
            raise ValueError(f'Incompatible xband and panel variant counts for {sid}')
        weights[i] = xband_counts[sid] / counts[sid]
        result[i] = xband_matrix[index[sid]] * weights[i]
    return result, weights


def matched_components(target, curve, coordinates, crossing_fractions):
    """Keep both components from the same strongest panel crossing for each fidelity."""
    # Arrays end with (metric, component). Component 0 is the full score, 1 its xband part.
    best = np.full_like(target[:, 1:], np.nan)
    best[:, :, 0] = -np.inf
    chosen = np.full(best.shape[:2], np.nan)
    for j, lower, upper in crossing_fractions(target[:, :, 0], curve[:, :, :, 0]):
        for fraction in (lower, upper):
            f = fraction[:, None, None]
            matched = (1 - f) * curve[:, j, 1:] + f * curve[:, j + 1, 1:]
            better = matched[:, :, 0] > best[:, :, 0]
            best[better] = matched[better]
            coordinate = (1 - fraction) * coordinates[j] + fraction * coordinates[j + 1]
            # Scanning in increasing w and retaining the first tie makes the split reproducible.
            chosen = np.where(better, coordinate[:, None], chosen)
    best[~np.isfinite(chosen)] = np.nan
    return target[:, 1:] - best, chosen


def contrast_rows(gaps, chosen_w, metrics, common):
    valid = np.isfinite(gaps).all(axis=(1, 2))
    boot = valid[1:]
    if not boot.any():
        ci_basis = 'no_supported_draws'
    elif boot.all():
        ci_basis = 'all_draws'
    else:
        ci_basis = 'supported_draws'
    for k, metric in enumerate(metrics):
        whole, band = gaps[:, k, 0], gaps[:, k, 1]
        remaining = whole - band
        difference = remaining - band
        components = np.column_stack((whole, band, remaining, difference))
        row = dict(**common, metric=metric, point_supported=bool(valid[0]),
                   control_w=chosen_w[0, k] if valid[0] else None, supported_draws=int(boot.sum()),
                   missing_draws=int((~boot).sum()), ci_basis=ci_basis,
                   remaining_larger_draws=int((difference[1:][boot] > 0).sum()))
        bounds = np.quantile(components[1:][boot], [.025, .975], axis=0) if boot.any() else None
        for j, name in enumerate(('panel_gap', 'xband_contribution', 'remaining_contribution', 'remaining_minus_xband')):
            row[name] = components[0, j] if valid[0] else None
            row[name + '_lo'] = bounds[0, j] if bounds is not None else None
            row[name + '_hi'] = bounds[1, j] if bounds is not None else None
        yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_scores', type=Path, help='Full DEV_FIT source_arm_metric.csv')
    parser.add_argument('focus_scores', type=Path, help='FOCUS source_arm_metric.csv after the locked mask')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--scores', type=Path, help='C3 scores for the locked single-xband variants')
    parser.add_argument('--families', nargs=2, metavar=('TARGET', 'CONTROL'),
                        help='Use the two named five-strength families from a shared export')
    args = parser.parse_args()
    if args.families and args.families[0] == args.families[1]:
        parser.error('The two arm families must differ')
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix
    from matched_power_v34 import METRICS, crossing_fractions

    scores = args.scores or args.c3_root / SCORES
    if args.families:
        arms = [f'{family}_w{w:04d}' for family in args.families for w in STRENGTHS]
        xband, band_sources, band_counts = read_panel(scores, paired_matrix, METRICS, arms=arms)
    else:
        arms = ARMS[:-1]
        # The original exact export also contains S as its last arm.
        full_grid, band_sources, band_counts = read_panel(scores, paired_matrix, METRICS)
        xband = full_grid[:, :-1]
    coordinates = np.array(STRENGTHS) / 1000
    rows = []
    for scope in ('DEV_FIT32', 'FOCUS_union', 'vocal_panel'):
        table = args.focus_scores if scope == 'FOCUS_union' else args.source_scores
        sources, counts, matrix = completed_sources(table, arms, METRICS, include_pilot=True,
                                                    scope=scope, require_all_blend_arms=False)
        if sources != sorted(counts):
            raise ValueError(f'Incomplete conditioning source grid on {scope}')
        band, weights = weighted_xband(sources, counts, matrix, band_sources, band_counts, xband)
        means = resampled_means(np.stack((matrix, band), axis=-1), draws)
        e3, iads = np.split(means, 2, axis=1)
        pairs = sum(counts.values())
        band_pairs = sum(band_counts[s] for s in sources)
        common = dict(scope=scope, n_sources=len(sources), n_pairs=pairs,
                      xband_sources=int((weights > 0).sum()), xband_pairs=band_pairs,
                      remaining_sources=int((weights < 1).sum()), remaining_pairs=pairs - band_pairs,
                      xband_weight=weights.mean(), draws=len(means) - 1, seed=SEED)
        for i, strength in enumerate(coordinates):
            target = e3[:, i]
            hits = mean_crossings(coordinates, iads[0, :, 0, 0], target[0, 0, 0], crossing_fractions=crossing_fractions)
            axis = (dict(target_family=args.families[0], control_family=args.families[1], target_w=strength)
                    if args.families else dict(e3_w=strength))
            common_w = dict(**common, **axis, target_pq=target[0, 0, 0])
            fixed = target - iads[:, i]
            rows.extend(contrast_rows(fixed, np.full(fixed.shape[:2], strength), METRICS,
                                      dict(**common_w, comparison='same_w', mean_pq_intervals=None)))
            matched, selected = matched_components(target, iads, coordinates, crossing_fractions)
            if bool(hits) != np.isfinite(selected[0]).all():
                raise ValueError('Selected control and PQ interval disagree')
            rows.extend(contrast_rows(matched, selected, METRICS[1:],
                                      dict(**common_w, comparison='matched_pq', mean_pq_intervals=json.dumps(hits))))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
