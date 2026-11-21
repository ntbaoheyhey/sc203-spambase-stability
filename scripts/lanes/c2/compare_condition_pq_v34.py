"""Compare correct-X E3 with one conditioning control at the same PQ on full DEV_FIT panels."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources, resampled_means, single_curve_estimates


FAMILIES = {'shuffled': 'IAD_SHUFFLE_SONIC', 's_reencode': 'IAD_S_SONIC'}
REQUEST = ROOT / 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'


def focus_curve(folder, arms, metrics, expected, draws):
    """Use matched source rows if C3 exports both families; otherwise use complete panel means."""
    source_path = folder / 'focus_source_arm_metric.csv'
    if source_path.is_file():
        with source_path.open(newline='') as stream:
            published = {(r['source_id'], r['arm'], r['metric']) for r in csv.DictReader(stream)
                         if r['scope'] == 'FOCUS_union' and r['value'] and r['source_id'] in expected
                         and int(r['n_eligible']) == int(r['n_variants']) == expected[r['source_id']]}
        if all((sid, arm, metric) in published for sid in expected for arm in arms for metric in metrics):
            ids, counts, data = completed_sources(source_path, arms, metrics, include_pilot=True, scope='FOCUS_union',
                                                  require_all_blend_arms=False)
            if set(ids) != set(expected) or counts != expected:
                raise ValueError('Incomplete source-level grid on the full FOCUS panel')
            return resampled_means(data, draws)

    arm_index = {arm: i for i, arm in enumerate(arms)}
    means = np.full((1, len(arms), len(metrics)), np.nan)
    pairs = sum(expected.values())
    with (folder / 'focus_scores.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            if (r['stratum'], r['label'], r['reference']) != ('population', 'FOCUS_union', 'ABSOLUTE'):
                continue
            if r['arm'] not in arm_index or r['metric'] not in metrics:
                continue
            if int(r['n']) != len(expected) or int(r['eligible_pairs']) != pairs:
                raise ValueError('Incomplete FOCUS aggregate for ' + r['arm'])
            key = 0, arm_index[r['arm']], metrics.index(r['metric'])
            if not np.isnan(means[key]):
                raise ValueError('Duplicate FOCUS mean for ' + r['arm'])
            means[key] = float(r['mean'])
    if not np.isfinite(means).all():
        raise ValueError('Missing FOCUS mean for a conditioning arm')
    return means


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path, help='C3 scalar export with source_arm_metric.csv and focus_scores.csv')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--x-source', choices=FAMILIES, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import population
    from matched_power_v34 import METRICS

    family = FAMILIES[args.x_source]
    arms = [f'{f}_w{w:04d}' for f in ('IAD_SONIC', family) for w in STRENGTHS]
    ids, counts, data = completed_sources(args.tables / 'source_arm_metric.csv', arms, METRICS,
                                          include_pilot=True, require_all_blend_arms=False)
    if len(ids) != len(counts):
        raise ValueError('Incomplete full DEV_FIT32 conditioning grid')
    members = {r['row_id']: r for r in json.loads(REQUEST.read_text())['items']}
    _, _, focus = population(members)
    focus_counts = Counter(members[k]['source_id'] for k in focus)
    panels = [('DEV_FIT32', counts, resampled_means(data, draws)),
              ('FOCUS_union', focus_counts, focus_curve(args.tables, arms, METRICS, focus_counts, draws))]
    rows = []
    coordinates = np.array(STRENGTHS) / 1000
    for scope, sizes, means in panels:
        controls = means[:, len(STRENGTHS):]
        for i, w in enumerate(coordinates):
            target = means[:, i]
            hits, estimates = single_curve_estimates(target, controls, coordinates)
            for metric, estimate in estimates.items():
                rows.append(dict(scope=scope, n_sources=len(sizes), n_pairs=sum(sizes.values()), e3_w=w,
                                 reference=family, metric=metric, target_pq=target[0, 0],
                                 min_control_pq=controls[0, :, 0].min(), max_control_pq=controls[0, :, 0].max(),
                                 mean_control_w_intervals=json.dumps(hits), **estimate,
                                 seed=SEED if estimate['draws'] else None))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
