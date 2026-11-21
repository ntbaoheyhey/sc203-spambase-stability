"""Locate weak matched-blend contrasts across shared DEV_FIT source draws."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources, resampled_means
from blend_grid_v34 import blend_grid


def partition_rows(blend, iads, shuffle, endpoints, metrics, common):
    """Row zero is the population mean. Each subsequent row is one common source draw."""
    blend_hit = np.isfinite(blend).all(axis=1)
    iads_hit = np.isfinite(iads).all(axis=1)
    joint = np.minimum(np.minimum(blend, iads), shuffle)
    all_hit = np.isfinite(joint).all(axis=1)
    if np.any(endpoints & ~blend_hit):
        raise ValueError('A target bracketed by the endpoints must have a blend crossing')
    groups = [('any_blend', blend_hit, blend, True),
              ('endpoints_with_iads', blend_hit & endpoints & iads_hit, blend, False),
              ('endpoints_without_iads', blend_hit & endpoints & ~iads_hit, blend, False),
              ('interior_only_with_iads', blend_hit & ~endpoints & iads_hit, blend, False),
              ('interior_only_without_iads', blend_hit & ~endpoints & ~iads_hit, blend, False),
              ('all_three_controls', all_hit, joint, True)]
    if not np.array_equal(np.sum([hit for _, hit, _, _ in groups[1:5]], axis=0), blend_hit):
        raise ValueError('The four blend groups must partition supported draws')
    for name, hit, gaps, report_point in groups:
        keep = hit[1:]
        selected = gaps[1:][keep]
        bounds = np.quantile(selected, [.025, .5, .975], axis=0) if len(selected) else None
        for k, metric in enumerate(metrics):
            yield dict(**common, metric=metric, group=name,
                       comparison='minimum_over_three' if name == 'all_three_controls' else 'e3_minus_blend',
                       draws=len(keep), blend_supported=int(blend_hit[1:].sum()), group_draws=int(keep.sum()),
                       point=gaps[0, k] if report_point and hit[0] else None,
                       nonpositive_draws=int((selected[:, k] <= 0).sum()),
                       both_fidelities_positive=int((selected > 0).all(axis=1).sum()),
                       p025=bounds[0, k] if bounds is not None else None,
                       median=bounds[1, k] if bounds is not None else None,
                       p975=bounds[2, k] if bounds is not None else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path, help='C3 complete-grid export with full and FOCUS source scores')
    parser.add_argument('--blend-request', type=Path, help='C4 request supplying the coordinates of a refined grid')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import METRICS, matched_fidelity
    from pq_support_v34 import bracketed

    knots, _ = blend_grid(args.blend_request)
    families = ('IAD_SONIC', 'IAD_S_SONIC', 'IAD_SHUFFLE_SONIC')
    arms = [f'{family}_w{w:04d}' for family in families for w in STRENGTHS] + knots
    n = len(STRENGTHS)
    rows = []
    for scope in ('DEV_FIT32', 'FOCUS_union', 'vocal_panel'):
        filename = 'focus_source_arm_metric.csv' if scope == 'FOCUS_union' else 'source_arm_metric.csv'
        ids, counts, scores = completed_sources(args.tables / filename, arms, METRICS, include_pilot=True, scope=scope)
        if ids != sorted(counts):
            raise ValueError(f'This analysis requires the complete joint grid on {scope}')
        e3, iads, shuffle, blend = np.split(resampled_means(scores, draws), (n, 2 * n, 3 * n), axis=1)
        for i, w in enumerate(STRENGTHS):
            target = e3[:, i]
            gaps = [matched_fidelity(target, curve) for curve in (blend, iads, shuffle)]
            endpoints = bracketed(target[:, 0], blend[:, 0, 0], blend[:, -1, 0])
            common = dict(scope=scope, grid_points=len(knots), e3_w=w / 1000, target_pq=target[0, 0],
                          n_sources=len(ids), n_pairs=sum(counts.values()), seed=SEED)
            rows.extend(partition_rows(*gaps, endpoints, METRICS[1:], common))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
