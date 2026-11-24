"""Measure changes in E3 mix quality and fidelity relative to w=0.25 on matched DEV_FIT sources."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources
from compare_condition_pq_v34 import REQUEST


ARMS = tuple(f'IAD_SONIC_w{w:04d}' for w in STRENGTHS)
METRICS = ('pq', 'mel_ssim', 'mmsnr', 'visqol')
REFERENCE = STRENGTHS.index(250)


def read_visqol(path, members):
    scores = {}
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            arm, key = row['arm'], row['row_id']
            if row['component'] != 'visqol' or arm not in ARMS:
                continue
            if key not in members or row['source_id'] != members[key]['source_id']:
                raise ValueError(f'ViSQOL row outside DEV_FIT32: {key}')
            value = row['values']['visqol']
            if (key, arm) in scores or (value is not None and not np.isfinite(value)):
                raise ValueError(f'Duplicate or nonfinite ViSQOL score: {key}, {arm}')
            scores[key, arm] = {'visqol': value}
    return scores


def summarize(scope, sources, counts, values, indices, seed):
    # Compare all candidates with the first operating point, then the remaining adjacent increases.
    pairs = [(j, REFERENCE) for j in range(len(ARMS))]
    pairs.extend((j, j - 1) for j in range(REFERENCE + 2, len(ARMS)))
    candidate_indices, reference_indices = zip(*pairs)
    gains = values[:, candidate_indices] - values[:, reference_indices]
    point = gains.mean(axis=0)
    means = values.mean(axis=0)
    lo, hi = np.quantile(gains[indices].mean(axis=1), [.025, .975], axis=0)
    for j, (candidate, reference) in enumerate(pairs):
        pq = gains[:, j, METRICS.index('pq')]
        visqol = gains[:, j, METRICS.index('visqol')]
        for k, metric in enumerate(METRICS):
            yield dict(scope=scope, n_sources=len(sources), n_pairs=sum(counts.values()), arm=ARMS[candidate],
                       w=STRENGTHS[candidate] / 1000, reference=ARMS[reference], metric=metric,
                       mean=means[candidate, k], reference_mean=means[reference, k], delta=point[j, k],
                       lo=lo[j, k], hi=hi[j, k], higher_sources=int((gains[:, j, k] > 0).sum()),
                       lower_sources=int((gains[:, j, k] < 0).sum()),
                       visqol_up_pq_down_sources=int(((visqol > 0) & (pq < 0)).sum()),
                       visqol_down_pq_down_sources=int(((visqol < 0) & (pq < 0)).sum()),
                       draws=len(indices), seed=seed, source_ids=' '.join(sources))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('visqol_scores', type=Path, help='C3 per-variant E3 ViSQOL scores.jsonl')
    parser.add_argument('tables', type=Path, help='C3 source score directory with the locked FOCUS table')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix, population

    request = json.loads(REQUEST.read_text())
    members = {row['row_id']: row for row in request['items']}
    scores = read_visqol(args.visqol_scores, members)
    _, vocal, focus = population(members)
    rows = []
    for scope, keys in [('DEV_FIT32', members.keys()), ('FOCUS_union', focus), ('vocal_panel', vocal)]:
        filename = 'focus_source_arm_metric.csv' if scope == 'FOCUS_union' else 'source_arm_metric.csv'
        sources, counts, scalar = completed_sources(args.tables / filename, ARMS, METRICS[:-1],
                include_pilot=True, scope=scope, require_all_blend_arms=False)
        visqol, ids = paired_matrix(members, scores, keys, ARMS, ('visqol',), return_sources=True)
        if sources != ids or sources != sorted(counts):
            raise ValueError(f'Missing a complete source from the {scope} comparison')
        values = np.concatenate((scalar, visqol), axis=2)
        rows.extend(summarize(scope, sources, counts, values, draws(len(sources)), SEED))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
