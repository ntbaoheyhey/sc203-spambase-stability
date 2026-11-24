"""Summarize C3's paired DEV_FIT32 donor scores within degradation-label strata."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


REQUEST = Path(__file__).resolve().parents[3] / 'outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json'
METRICS = ('donor_projection', 'delta_mse_to_donor', 'delta_mse_to_clean')
SEED = 20261120
DRAWS = 10000


def overlap(target, donor):
    target_types, donor_types = set(target['types']), set(donor['types'])
    if target_types == donor_types:
        return 'identical'
    if target_types & donor_types:
        return 'partial'
    return 'disjoint'


def summarize(request, rows):
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the exploratory DEV_FIT shuffle request')
    items = {item['row_id']: item for item in request['items']}
    arms = request['candidate_arms']
    groups = defaultdict(lambda: defaultdict(list))
    for key, target in items.items():
        donor = items[target['conditioning']['row_id']]
        if target['source_id'] == donor['source_id'] or target['conditioning']['x_source'] != 'shuffled':
            raise ValueError(f'Expected a different conditioning source for {key}')
        groups[overlap(target, donor)][target['source_id']].append(key)

    scores = {}
    for row in rows:
        key, arm = row['row_id'], row['arm']
        item = items[key]
        if (arm not in arms or (key, arm) in scores or row['source_id'] != item['source_id']
                or row['donor_id'] != item['conditioning']['row_id']):
            raise ValueError(f'Unmatched or duplicate donor score for {key} at {arm}')
        values = [float(row[name]) if row[name] else np.nan for name in METRICS]
        if not np.isfinite(values[1:]).all() or (not np.isfinite(values[0])
                and (row['donor_projection'] or float(row['donor_target_energy']) != 0)):
            raise ValueError(f'Invalid donor measurement for {key} at {arm}')
        scores[key, arm] = values
    if len(scores) != len(items) * len(arms):
        raise ValueError('Incomplete set of paired scores across strengths')

    for group, sources in sorted(groups.items()):
        source_keys = [keys for _, keys in sorted(sources.items())]
        pair_counts = np.array([len(keys) for keys in source_keys])
        for arm in arms:
            # Equal source weights. An undefined projection removes that source
            # from this metric only, while both of its MSE contrasts remain usable.
            means = np.array([np.mean([scores[key, arm] for key in keys], axis=0)
                              for keys in source_keys])
            for column, metric in enumerate(METRICS):
                valid = np.isfinite(means[:, column])
                values = means[valid, column]
                n = len(values)
                lo, hi = None, None
                if n > 1:
                    indices = np.random.default_rng(SEED).integers(n, size=(DRAWS, n))
                    lo, hi = np.quantile(values[indices].mean(axis=1), [0.025, 0.975])
                yield dict(label_overlap=group, arm=arm, metric=metric, n_sources=n,
                           target_sources=len(sources), n_pairs=int(pair_counts[valid].sum()),
                           target_pairs=int(pair_counts.sum()), mean=values.mean() if n else None,
                           lo=lo, hi=hi, source_median=np.median(values) if n else None,
                           positive_sources=int((values > 0).sum()), negative_sources=int((values < 0).sum()),
                           draws=DRAWS if n > 1 else 0, seed=SEED)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scores', type=argparse.FileType('r'), help='C3 donor_variants.csv, or - for stdin')
    parser.add_argument('--request', type=Path, default=REQUEST)
    args = parser.parse_args()
    with args.scores as stream:
        rows = list(summarize(json.loads(args.request.read_text()), csv.DictReader(stream)))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
