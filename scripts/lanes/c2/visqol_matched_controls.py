"""Compare ViSQOL at the target model's mix PQ against two five-strength controls."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, mean_crossings
from compare_condition_pq_v34 import conditioning_panels
from xband_panel_contribution import matched_components


def summarize(scope, counts, means, families, seed, fractions):
    target_grid, first, second = np.split(means, 3, axis=1)
    coordinates = np.array(STRENGTHS) / 1000
    for i, w in enumerate(coordinates):
        target = target_grid[:, i]
        gaps, chosen, roots = {}, {}, {}
        for name, curve in zip(families[1:], (first, second)):
            # matched_components maximizes the endpoint at a PQ root, keeping the earliest exact tie.
            gain, selected = matched_components(target[..., None], curve[..., None], coordinates, fractions)
            gaps[name] = gain[:, 0, 0]
            chosen[name] = selected[0, 0]
            roots[name] = mean_crossings(coordinates, curve[0, :, 0], target[0, 0], crossing_fractions=fractions)
            if bool(roots[name]) != np.isfinite(chosen[name]):
                raise ValueError(f'Inconsistent mean crossing for {name}')
        left, right = gaps.values()
        valid_left, valid_right = np.isfinite(left[1:]), np.isfinite(right[1:])
        gaps['both'] = np.minimum(left, right)
        n = len(valid_left)
        common = dict(scope=scope, n_sources=len(counts), n_pairs=sum(counts.values()), target_w=w,
                      target_family=families[0], first_family=families[1], second_family=families[2],
                      target_pq=target[0, 0], target_visqol=target[0, 1], mean_pq_roots=json.dumps(roots),
                      draws=n, seed=seed if n else None, both_draws=int((valid_left & valid_right).sum()) if n else None,
                      first_only=int((valid_left & ~valid_right).sum()) if n else None,
                      second_only=int((~valid_left & valid_right).sum()) if n else None,
                      neither=int((~valid_left & ~valid_right).sum()) if n else None)
        for name, gain in gaps.items():
            point = np.isfinite(gain[0])
            supported = np.isfinite(gain[1:])
            boot = gain[1:][supported]
            lo, hi = np.quantile(boot, [.025, .975]) if len(boot) else (None, None)
            winners = {family: chosen[family] for family in families[1:]
                       if point and (family == name or (name == 'both' and gaps[family][0] == gain[0]))}
            unconditional = point and n > 0 and supported.all()
            yield dict(**common, reference=name, point_supported=bool(point), point_control_w=json.dumps(winners),
                       matched_control_visqol=target[0, 1] - gain[0] if point else None,
                       delta_visqol=gain[0] if point else None, lo=lo if unconditional else None,
                       hi=hi if unconditional else None, conditional_lo=lo, conditional_hi=hi,
                       supported_draws=len(boot) if n else None, missing_draws=n-len(boot) if n else None,
                       positive_draws=int((boot > 0).sum()) if n else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path, help='C3 scalar export with PQ and ViSQOL')
    parser.add_argument('--families', nargs=3, metavar=('TARGET', 'FIRST', 'SECOND'),
                        default=('IAD_SONIC', 'IAD_S_SONIC', 'IAD_SHUFFLE_SONIC'))
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    focus = parser.add_mutually_exclusive_group()
    focus.add_argument('--focus-only', action='store_true', help='Use a standalone complete FOCUS source table')
    focus.add_argument('--focus-tables', type=Path, help='Read complete masked FOCUS scores from this C3 export')
    args = parser.parse_args()
    if len(set(args.families)) != 3 or 'both' in args.families:
        parser.error('Choose a target and two distinct control families')
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import crossing_fractions

    arms = [f'{family}_w{w:04d}' for family in args.families for w in STRENGTHS]
    metrics = ('pq', 'visqol')
    panels = conditioning_panels(args.tables, arms, metrics, draws, focus_only=args.focus_only,
                                include_vocal=True, focus_tables=args.focus_tables)
    rows = [r for scope, counts, means in panels
            for r in summarize(scope, counts, means, args.families, SEED, crossing_fractions)]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
