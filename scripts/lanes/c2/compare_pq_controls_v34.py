"""Compare E3 with both blend and IAD-S at one target PQ on the same DEV_FIT sources."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources, mean_crossings, resampled_means
from blend_grid_v34 import blend_grid


def compare_controls(blend, iads, metrics):
    """Row zero is the panel mean. All later rows use the same sources for both controls."""
    valid_blend = np.isfinite(blend[1:]).all(axis=1)
    valid_iads = np.isfinite(iads[1:]).all(axis=1)
    both = valid_blend & valid_iads
    worst_gap = np.minimum(blend, iads)
    supported = worst_gap[1:][both]
    counts = dict(draws=len(both), both_supported=int(both.sum()),
                  blend_only=int((valid_blend & ~valid_iads).sum()),
                  iads_only=int((~valid_blend & valid_iads).sum()),
                  neither=int((~valid_blend & ~valid_iads).sum()),
                  both_fidelities_positive=int((supported > 0).all(axis=1).sum()))
    rows = []
    for k, metric in enumerate(metrics):
        lo, hi = np.quantile(supported[:, k], [.025, .975]) if len(supported) else (None, None)
        full_ci = np.isfinite(worst_gap[0, k]) and len(both) > 0 and both.all()
        rows.append(dict(metric=metric,
                         e3_minus_blend=blend[0, k] if np.isfinite(blend[0, k]) else None,
                         e3_minus_iads=iads[0, k] if np.isfinite(iads[0, k]) else None,
                         smaller_gap=worst_gap[0, k] if np.isfinite(worst_gap[0, k]) else None,
                         lo=lo if full_ci else None, hi=hi if full_ci else None,
                         conditional_lo=lo, conditional_hi=hi, **counts))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_scores', type=Path, help='C3 source_arm_metric.csv')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--blend-request', type=Path, help='C4 DEV_FIT request specifying the blend coordinates')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import METRICS, matched_fidelity

    blend_arms, alpha = blend_grid(args.blend_request)
    e3_arms = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS]
    iads_arms = [f'IAD_S_SONIC_w{w:04d}' for w in STRENGTHS]
    sources, counts, sample = completed_sources(args.source_scores, e3_arms + iads_arms + blend_arms,
                                                METRICS, include_pilot=True)
    means = resampled_means(sample, draws)
    e3, iads, blend = np.split(means, [len(e3_arms), len(e3_arms) + len(iads_arms)], axis=1)
    rows = []
    for i, strength in enumerate(STRENGTHS):
        target = e3[:, i]
        pq = target[0, 0]
        blend_hits = mean_crossings(alpha, blend[0, :, 0], pq)
        iads_hits = mean_crossings(np.array(STRENGTHS) / 1000, iads[0, :, 0], pq)
        blend_gaps = matched_fidelity(target, blend)
        iads_gaps = matched_fidelity(target, iads)
        if (bool(blend_hits) != np.isfinite(blend_gaps[0]).all()
                or bool(iads_hits) != np.isfinite(iads_gaps[0]).all()):
            raise ValueError('Mean PQ crossing coordinates disagree with fidelity support')
        common = dict(e3_w=strength / 1000, target_pq=pq, n_sources=len(sources),
                      n_pairs=sum(counts[sid] for sid in sources), target_sources=len(counts),
                      target_pairs=sum(counts.values()), blend_nodes=len(alpha),
                      blend_min_pq=blend[0, :, 0].min(), blend_max_pq=blend[0, :, 0].max(),
                      iads_min_pq=iads[0, :, 0].min(), iads_max_pq=iads[0, :, 0].max(),
                      point_supported_by_both=bool(blend_hits and iads_hits),
                      blend_alpha_intervals=json.dumps(blend_hits), iads_w_intervals=json.dumps(iads_hits),
                      seed=SEED if len(sources) > 1 else None, source_ids=' '.join(sources))
        rows.extend({**common, **row} for row in compare_controls(blend_gaps, iads_gaps, METRICS[1:]))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
