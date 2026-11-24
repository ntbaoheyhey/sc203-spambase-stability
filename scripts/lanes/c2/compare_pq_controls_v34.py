"""Compare E3 with both blend and IAD-S at one target PQ on the same DEV_FIT sources."""
import argparse
import csv
import json
import sys
from itertools import islice, product
from math import comb
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources, mean_crossings, resampled_means
from blend_grid_v34 import blend_grid


def compare_with_iads(control, iads, metrics, control_name):
    """Row zero is the panel mean. All later rows use the same sources for both controls."""
    valid_control = np.isfinite(control[1:]).all(axis=1)
    valid_iads = np.isfinite(iads[1:]).all(axis=1)
    both = valid_control & valid_iads
    worst_gap = np.minimum(control, iads)
    supported = worst_gap[1:][both]
    counts = {'draws': len(both), 'both_supported': int(both.sum()),
              f'{control_name}_only': int((valid_control & ~valid_iads).sum()),
              'iads_only': int((~valid_control & valid_iads).sum()),
              'neither': int((~valid_control & ~valid_iads).sum()),
              'both_fidelities_positive': int((supported > 0).all(axis=1).sum())}
    rows = []
    for k, metric in enumerate(metrics):
        lo, hi = np.quantile(supported[:, k], [.025, .975]) if len(supported) else (None, None)
        full_ci = np.isfinite(worst_gap[0, k]) and len(both) > 0 and both.all()
        rows.append(dict(metric=metric,
                         **{f'e3_minus_{control_name}': control[0, k] if np.isfinite(control[0, k]) else None},
                         e3_minus_iads=iads[0, k] if np.isfinite(iads[0, k]) else None,
                         smaller_gap=worst_gap[0, k] if np.isfinite(worst_gap[0, k]) else None,
                         lo=lo if full_ci else None, hi=hi if full_ci else None,
                         conditional_lo=lo, conditional_hi=hi, **counts))
    return rows


def compare_controls(blend, iads, metrics):
    return compare_with_iads(blend, iads, metrics, 'blend')


def support_counts(iads_hit, end_hit):
    n = len(iads_hit)
    n_iads = int(iads_hit.sum())
    n_ends = int(end_hit.sum())
    n_both = int((iads_hit & end_hit).sum())
    return dict(iads_supported=n_iads, s_x_bracketed=n_ends, count_only_lower=max(0, n_iads + n_ends - n),
                paired_endpoint_lower=n_both, joint_lower=n_both, joint_upper=n_iads,
                missing_lower=n - n_iads, missing_upper=n - n_both)


def endpoint_bounds(e3, iads, ends, scope, sources, counts, seed):
    """Bound common support using only measured PQ; row zero is the panel mean."""
    from pq_support_v34 import bracketed

    s, x = ends[:, :, 0].T
    low = iads[:, :, 0].min(axis=1)
    high = iads[:, :, 0].max(axis=1)
    n_draws = len(s) - 1
    rows = []
    for i, strength in enumerate(STRENGTHS):
        target = e3[:, i, 0]
        iads_hit = bracketed(target, low, high)
        end_hit = bracketed(target, s, x)
        if not iads_hit[0]:
            point = 'OUTSIDE_IADS'
        elif end_hit[0]:
            point = 'JOINT_CROSSING_GUARANTEED'
        else:
            point = 'INTERIOR_PQ_NEEDED'
        rows.append(dict(scope=scope, n_sources=len(sources), n_pairs=sum(counts[sid] for sid in sources),
                         arm=f'IAD_SONIC_w{strength:04d}', e3_w=strength / 1000, target_pq=target[0],
                         s_pq=s[0], x_pq=x[0], iads_min_pq=low[0], iads_max_pq=high[0],
                         point_status=point, **support_counts(iads_hit[1:], end_hit[1:]), bound_basis='PAIRED_SOURCE_DRAWS',
                         draws=n_draws, seed=seed if n_draws else None))
    return rows


def paired_curve_rows(e3, iads, control, coordinates, scope, sources, counts, seed, *, name, axis):
    import matched_power_v34
    from matched_power_v34 import METRICS, matched_fidelity

    rows = []
    fractions = getattr(matched_power_v34, 'crossing_fractions', None)
    for i, strength in enumerate(STRENGTHS):
        target = e3[:, i]
        pq = target[0, 0]
        control_hits = mean_crossings(coordinates, control[0, :, 0], pq, crossing_fractions=fractions)
        iads_hits = mean_crossings(np.array(STRENGTHS) / 1000, iads[0, :, 0], pq, crossing_fractions=fractions)
        control_gaps = matched_fidelity(target, control)
        iads_gaps = matched_fidelity(target, iads)
        if (bool(control_hits) != np.isfinite(control_gaps[0]).all()
                or bool(iads_hits) != np.isfinite(iads_gaps[0]).all()):
            raise ValueError('Mean PQ crossing coordinates disagree with fidelity support')
        common = dict(e3_w=strength / 1000, target_pq=pq, n_sources=len(sources),
                      n_pairs=sum(counts[sid] for sid in sources), target_sources=len(counts),
                      target_pairs=sum(counts.values()),
                      **{f'{name}_nodes': len(coordinates), f'{name}_min_pq': control[0, :, 0].min(),
                         f'{name}_max_pq': control[0, :, 0].max()},
                      iads_min_pq=iads[0, :, 0].min(), iads_max_pq=iads[0, :, 0].max(),
                      point_supported_by_both=bool(control_hits and iads_hits),
                      **{f'{name}_{axis}_intervals': json.dumps(control_hits)}, iads_w_intervals=json.dumps(iads_hits),
                      seed=seed if len(e3) > 1 else None, source_ids=' '.join(sources))
        if scope != 'DEV_FIT32':
            common['scope'] = scope
        rows.extend({**common, **row} for row in compare_with_iads(control_gaps, iads_gaps, METRICS[1:], name))
    return rows


def matched_rows(e3, iads, blend, alpha, scope, sources, counts, seed):
    return paired_curve_rows(e3, iads, blend, alpha, scope, sources, counts, seed, name='blend', axis='alpha')


def ordered_bootstrap_batches(n, batch_size=512):
    """Preserve the source addition order used by the C3 bootstrap, including floating-point ties."""
    if n < 1 or batch_size < 1:
        raise ValueError('A positive cohort and batch size are required')
    if n ** n > 1_000_000:
        raise ValueError(f'{n ** n:,} ordered draws exceed the local exact-enumeration limit. '
                         'Omit --exact-support to use the source bootstrap draws.')
    samples = product(range(n), repeat=n)
    while batch := list(islice(samples, batch_size)):
        yield np.asarray(batch, dtype=np.intp)


def exact_joint_rows(sample, scope, sources, counts, grid_points):
    """Evaluate both curves on every ordered resample of a small complete cohort."""
    from matched_power_v34 import matched_fidelity

    n = len(sources)
    totals = np.zeros((len(STRENGTHS), 5), dtype=np.int64)
    supported_compositions = [set() for _ in STRENGTHS]
    boundaries = [len(STRENGTHS), 2 * len(STRENGTHS)]
    for indices in ordered_bootstrap_batches(n):
        e3, iads, blend = np.split(sample[indices].mean(axis=1), boundaries, axis=1)
        for i in range(len(STRENGTHS)):
            blend_gaps = matched_fidelity(e3[:, i], blend)
            iads_gaps = matched_fidelity(e3[:, i], iads)
            blend_hit = np.isfinite(blend_gaps).all(axis=1)
            iads_hit = np.isfinite(iads_gaps).all(axis=1)
            both = blend_hit & iads_hit
            positive = both & (np.minimum(blend_gaps, iads_gaps) > 0).all(axis=1)
            totals[i] += (both.sum(), (blend_hit & ~iads_hit).sum(), (~blend_hit & iads_hit).sum(),
                          (~(blend_hit | iads_hit)).sum(), positive.sum())
            supported_compositions[i].update(map(tuple, np.sort(indices[both], axis=1)))

    total = n ** n
    if not np.all(totals[:, :4].sum(axis=1) == total):
        raise ValueError('Support counts do not exhaust the ordered bootstrap samples')
    rows = []
    for i, strength in enumerate(STRENGTHS):
        joint, blend_only, iads_only, neither, positive = totals[i]
        rows.append(dict(scope=scope, n_sources=n, n_pairs=sum(counts[sid] for sid in sources),
                         grid_points=grid_points, e3_w=strength / 1000, total_compositions=comb(2 * n - 1, n),
                         total_ordered_samples=total, joint_compositions=len(supported_compositions[i]),
                         joint_ordered_samples=joint, blend_only=blend_only, iads_only=iads_only, neither=neither,
                         both_fidelities_positive=positive, joint_fraction=joint / total))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_scores', type=Path, help='C3 source_arm_metric.csv or a scoped source table')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--scope', choices=('DEV_FIT32', 'FOCUS_union', 'vocal_panel'), default='DEV_FIT32',
                        help='FOCUS uses scoped source means. The vocal panel selects entire sources from the full table.')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--support-bounds', action='store_true', help='Bound joint support using only endpoint and IAD PQ')
    mode.add_argument('--exact-support', action='store_true', help='Enumerate all ordered bootstrap samples for a small complete cohort')
    parser.add_argument('--blend-request', type=Path, help='C4 DEV_FIT request specifying the blend coordinates')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import METRICS

    e3_arms = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS]
    iads_arms = [f'IAD_S_SONIC_w{w:04d}' for w in STRENGTHS]
    if args.support_bounds:
        blend_arms, metrics = ['S', 'X'], ('pq',)
    else:
        blend_arms, alpha = blend_grid(args.blend_request)
        metrics = METRICS
    sources, counts, sample = completed_sources(args.source_scores, e3_arms + iads_arms + blend_arms, metrics,
                                                include_pilot=True, scope=args.scope,
                                                require_all_blend_arms=not args.support_bounds)
    if args.exact_support:
        rows = exact_joint_rows(sample, args.scope, sources, counts, len(blend_arms))
    else:
        boundaries = [len(e3_arms), len(e3_arms) + len(iads_arms)]
        e3, iads, blend = np.split(resampled_means(sample, draws), boundaries, axis=1)
        if args.support_bounds:
            rows = endpoint_bounds(e3, iads, blend, args.scope, sources, counts, SEED)
        else:
            rows = matched_rows(e3, iads, blend, alpha, args.scope, sources, counts, SEED)
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
