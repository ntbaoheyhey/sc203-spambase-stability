"""Pair DeepAFx-ST and IAD stem distances on C4's locked single-error vocal variants."""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS
from compare_condition_pq_v34 import FAMILIES
from compare_focus_eq_v34 import EQ_ARM
from compare_vocal_operating_points import E3, MODELS, measured_distances, source_mean_distances


def vocal_groups(request):
    if request['split'] != 'DEV_FIT' or request['gate_eligible'] or EQ_ARM not in request['candidate_arms']:
        raise ValueError('Expected the exploratory C4 EQ request')
    groups = {label: defaultdict(list) for label in ('dark', 'xband')}
    for item in request['items']:
        if item['vocal_label'] != 'vocal':
            continue
        labels = item['types']
        if len(labels) != 1 or labels[0] not in groups or item['hidden_clipping'][0] or EQ_ARM not in item['arms']:
            raise ValueError(f'Unexpected variant on the locked EQ mask: {item["row_id"]}')
        keys = groups[labels[0]][item['source_id']]
        if item['row_id'] in keys:
            raise ValueError(f'Duplicate EQ variant: {item["row_id"]}')
        keys.append(item['row_id'])
    return groups


def compare(records, groups, arms, seed, draws):
    for label, source_keys in groups.items():
        observed, distances = [], []
        for sid, keys in sorted(source_keys.items()):
            values = source_mean_distances(records, sid, keys, (EQ_ARM, *arms))
            if values is not None:
                observed.append(sid)
                distances.append(values)
        n = len(observed)
        indices = draws(n) if n > 1 else []
        if n:
            data = np.stack(distances)
            gains = data[:, :, :1] - data[:, :, 1:]
            point = gains.mean(axis=0)
            measured = data.mean(axis=0)
            closer = (gains > 0).sum(axis=0)
        if len(indices):
            lo, hi = np.quantile(gains[indices].mean(axis=1), [.025, .975], axis=0)
        for j, arm in enumerate(arms):
            for m, model in enumerate(MODELS):
                yield dict(scope=label, model=model, arm=arm, w=int(arm.rsplit('_w', 1)[1]) / 1000,
                           reference=EQ_ARM, n_sources=n, n_pairs=sum(len(source_keys[s]) for s in observed),
                           target_sources=len(source_keys), target_pairs=sum(map(len, source_keys.values())),
                           eq_distance=measured[m, 0] if n else None, arm_distance=measured[m, j + 1] if n else None,
                           eq_minus_arm=point[m, j] if n else None, lo=lo[m, j] if len(indices) else None,
                           hi=hi[m, j] if len(indices) else None, arm_closer_sources=int(closer[m, j]) if n else None,
                           draws=len(indices), seed=seed if len(indices) else None, source_ids=' '.join(observed),
                           row_ids=' '.join(k for s in observed for k in sorted(source_keys[s])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('focus_request', type=Path)
    parser.add_argument('eq_distances', type=Path)
    parser.add_argument('iad_distances', type=Path, nargs='+')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws

    groups = vocal_groups(json.loads(args.focus_request.read_text()))
    arms = list(E3)
    for family in FAMILIES.values():
        arms.extend(f'{family}_w{w:04d}' for w in STRENGTHS)
    inputs = [(args.eq_distances, {EQ_ARM})]
    inputs.extend((path, set(arms)) for path in args.iad_distances)
    sources = {sid for group in groups.values() for sid in group}
    records = measured_distances(inputs, sources)
    rows = list(compare(records, groups, arms, SEED, draws))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
