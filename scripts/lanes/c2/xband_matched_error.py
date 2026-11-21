"""Compare fidelity and the range of xband cosine errors over every supported control strength."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import mean_crossings, resampled_means
from xband_panel_contribution import matched_components
from xband_source_sensitivity import COSINE, FAMILIES, ROOT, SCORES, STRENGTHS, read_panel


DELTAS = ('mel_ssim', 'mmsnr', 'cosine_vs_min_control', 'cosine_vs_max_control')


def summarize(means, coordinates, fractions, *, blend_coordinates=None):
    # Maximize each column at PQ roots. Negating error selects the minimum control error.
    names = DELTAS + (('visqol',) if means.shape[2] == 5 else ())
    extended = np.concatenate((means[:, :, :3], -means[:, :, 3:4], means[:, :, 3:]), axis=2)
    targets, control = np.split(extended, [len(coordinates)], axis=1)
    control_grid = coordinates if blend_coordinates is None else blend_coordinates
    for i, strength in enumerate(coordinates):
        target = targets[:, i]
        matched, chosen = matched_components(target[..., None], control[..., None], control_grid, fractions)
        roots = mean_crossings(control_grid, control[0, :, 0], target[0, 0], crossing_fractions=fractions)
        if bool(roots) != bool(np.isfinite(chosen[0]).all()):
            raise ValueError('Control extrema and mean PQ crossings disagree')
        comparisons = [('matched_pq', matched[:, :, 0])]
        if blend_coordinates is None:
            comparisons.insert(0, ('same_w', target[:, 1:] - control[:, i, 1:]))
        for comparison, values in comparisons:
            # Return target minus control in native units for both error bounds.
            delta = values.copy()
            delta[:, 2] *= -1
            supported = np.isfinite(delta[1:]).all(axis=1)
            boot = delta[1:][supported]
            if np.any(boot[:, 3] > boot[:, 2]):
                raise ValueError('Maximum control error must bound the minimum control error')
            fidelity_up = (boot[:, 0] > 0) & (boot[:, 1] > 0)
            worse_everywhere = boot[:, 3] > 0
            point = np.isfinite(delta[0]).all()
            row = dict(comparison=comparison, target_w=strength, target_pq=target[0, 0],
                       same_w_control_pq=control[0, i, 0] if blend_coordinates is None else None,
                       point_supported=bool(point),
                       mean_pq_roots=json.dumps(roots) if comparison == 'matched_pq' else None,
                       draws=len(supported), supported_draws=len(boot), missing_draws=int((~supported).sum()),
                       both_fidelities_higher_draws=int(fidelity_up.sum()),
                       higher_error_than_all_controls_draws=int(worse_everywhere.sum()),
                       both_fidelities_higher_and_error_higher_draws=int((fidelity_up & worse_everywhere).sum()))
            if 'visqol' in names:
                visqol_up = boot[:, -1] > 0
                row['all_three_fidelities_higher_draws'] = int((fidelity_up & visqol_up).sum())
                row['all_three_fidelities_higher_and_error_higher_draws'] = int(
                    (fidelity_up & visqol_up & worse_everywhere).sum())
            for j, name in enumerate(names):
                lo, hi = np.quantile(boot[:, j], [.025, .975]) if len(boot) else (None, None)
                row['delta_' + name] = delta[0, j] if point else None
                row[name + '_conditional_lo'], row[name + '_conditional_hi'] = lo, hi
            yield row


def measured_panel(path, arms, paired_matrix, metrics, visqol_path=None):
    data, sources, counts = read_panel(path, paired_matrix, metrics, arms=arms)
    if visqol_path:
        values, ids, sizes = read_panel(visqol_path, paired_matrix, ('visqol',), arms=arms)
        if ids != sources or sizes != counts:
            raise ValueError('ViSQOL must use the same sources and variants as the locked xband panel')
        data = np.concatenate((data, values), axis=2)
    return data, sources, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--scores', type=Path, help='C3 scores for the locked single-xband variants')
    parser.add_argument('--families', nargs=2, default=FAMILIES, metavar=('TARGET', 'CONTROL'))
    visqol = parser.add_mutually_exclusive_group()
    visqol.add_argument('--with-visqol', action='store_true', help='Also compare the ViSQOL column of the score export')
    visqol.add_argument('--visqol-scores', type=Path, help='Separate masked export of the same variants and arm grids')
    args = parser.parse_args()
    if args.families[0] == args.families[1]:
        parser.error('The two arm families must differ')
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix
    from matched_power_v34 import METRICS, crossing_fractions

    arms = [f'{family}_w{w:04d}' for family in args.families for w in STRENGTHS]
    metrics = (*METRICS, COSINE, 'visqol') if args.with_visqol else (*METRICS, COSINE)
    data, sources, counts = measured_panel(args.scores or args.c3_root / SCORES, arms, paired_matrix,
                                           metrics, args.visqol_scores)
    means = resampled_means(data, draws)
    cohort = dict(scope='locked_single_xband', n_sources=len(sources), n_pairs=sum(counts.values()),
                  target_family=args.families[0], control_family=args.families[1], seed=SEED)
    rows = [dict(**cohort, **row) for row in summarize(means, np.asarray(STRENGTHS) / 1000, crossing_fractions)]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
