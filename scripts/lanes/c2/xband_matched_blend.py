"""Use measured source-level EQ contrasts to compare a decoder with blend on locked single-xband clips."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import resampled_means
from blend_grid_v34 import blend_grid
from compare_focus_eq_v34 import EQ_ARM, eq_by_source
from xband_matched_error import measured_panel, summarize
from xband_source_sensitivity import COSINE, ROOT, SCORES, STRENGTHS


def blend_from_eq(path, sources, counts, arms, metrics):
    absolute = eq_by_source(path, sources, counts, metrics)
    source_index = {sid: i for i, sid in enumerate(sources)}
    arm_index = {arm: j for j, arm in enumerate(arms)}
    differences = np.full((len(sources), len(arms), len(metrics)), np.nan)
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if (row['scope'], row['arm']) != ('xband', EQ_ARM):
                continue
            reference, metric = row['reference'], row['metric']
            if reference not in arm_index or metric not in metrics:
                continue
            sid = row['source_id']
            if sid not in source_index or int(row['n_variants']) != counts[sid]:
                raise ValueError(f'Inconsistent xband support for {sid}, {reference}, {metric}')
            key = source_index[sid], arm_index[reference], metrics.index(metric)
            value = float(row['value'])
            if np.isfinite(differences[key]) or not np.isfinite(value):
                raise ValueError(f'Invalid or duplicate EQ contrast for {sid}, {reference}, {metric}')
            differences[key] = value
    if not np.isfinite(differences).all():
        i, j, k = np.argwhere(~np.isfinite(differences))[0]
        raise ValueError(f'Missing xband EQ contrast for {sources[i]}, {arms[j]}, {metrics[k]}')
    return absolute[:, None, :] - differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('eq_scores', type=Path, help='C3 focus_eq_sources.csv with absolute EQ and EQ minus blend')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--scores', type=Path, help='C3 locked xband decoder scores')
    parser.add_argument('--visqol-scores', type=Path, help='Also compare ViSQOL when every blend node has been scored')
    parser.add_argument('--blend-request', type=Path, help='C4 request declaring a refined blend grid')
    parser.add_argument('--target-family', default='IAD_SONIC')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix
    from matched_power_v34 import METRICS, crossing_fractions

    target_arms = [f'{args.target_family}_w{w:04d}' for w in STRENGTHS]
    metrics = (*METRICS, COSINE)
    target, sources, counts = measured_panel(args.scores or args.c3_root / SCORES, target_arms, paired_matrix,
                                             metrics, args.visqol_scores)
    if args.visqol_scores:
        metrics = (*metrics, 'visqol')
    blend_arms, alpha = blend_grid(args.blend_request)
    blend = blend_from_eq(args.eq_scores, sources, counts, blend_arms, metrics)
    means = resampled_means(np.concatenate((target, blend), axis=1), draws)
    header = dict(scope='locked_single_xband', n_sources=len(sources), n_pairs=sum(counts.values()),
                  target_family=args.target_family, control_family='blend', seed=SEED, blend_nodes=len(alpha),
                  blend_arm_alpha=json.dumps(dict(zip(blend_arms, alpha))))
    rows = [dict(**header, **row) for row in summarize(means, np.array(STRENGTHS) / 1000, crossing_fractions,
                                                       blend_coordinates=alpha)]
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
