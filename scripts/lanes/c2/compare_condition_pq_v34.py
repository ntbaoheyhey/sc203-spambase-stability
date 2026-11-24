"""Compare correct-X E3 with individual or simultaneous conditioning controls at the same whole-mix PQ."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, completed_sources, resampled_means, single_curve_estimates
from compare_pq_controls_v34 import paired_curve_rows


FAMILIES = {'shuffled': 'IAD_SHUFFLE_SONIC', 's_reencode': 'IAD_S_SONIC'}
REQUEST = ROOT / 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'


def focus_curve(folder, arms, metrics, expected, draws, *, require_sources=False):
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

    if require_sources:
        raise ValueError(f'Incomplete FOCUS source scores in {source_path}')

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


def joint_rows(scope, counts, means, seed):
    n = len(STRENGTHS)
    e3, iads, shuffle, blend_ends = np.split(means, (n, 2 * n, 3 * n), axis=1)
    coordinates = np.array(STRENGTHS) / 1000
    rows = paired_curve_rows(e3, iads, shuffle, coordinates, scope, sorted(counts), counts, seed,
                             name='shuffle', axis='w')
    target = e3[:, :, 0]

    def brackets(curve):
        quality = curve[:, :, 0]
        return (quality.min(axis=1, keepdims=True) <= target) & (target <= quality.max(axis=1, keepdims=True))

    both = brackets(iads) & brackets(shuffle)
    # Interior blend nodes can add support beyond bracketing by the two endpoints.
    ends_bracket = brackets(blend_ends)
    guaranteed = both & ends_bracket
    for row in rows:
        i = STRENGTHS.index(round(1000 * row['e3_w']))
        if both[0, i] != row['point_supported_by_both'] or int(both[1:, i].sum()) != row['both_supported']:
            raise ValueError('Conditioning PQ ranges disagree with measured crossing support')
        row['scope'] = scope
        row['basis'] = 'paired_source_draws' if row['draws'] else 'panel_mean_only'
        row['s_pq'], row['x_pq'] = blend_ends[0, :, 0]
        row['blend_ends_bracket_point'] = bool(ends_bracket[0, i])
        if not both[0, i]:
            row['three_point_status'] = 'OUTSIDE_CONDITIONING'
        elif guaranteed[0, i]:
            row['three_point_status'] = 'GUARANTEED'
        else:
            row['three_point_status'] = 'INTERIOR_BLEND_PQ_NEEDED'
        row['three_support_lower'] = int(guaranteed[1:, i].sum()) if row['draws'] else None
        row['three_support_upper'] = row['both_supported'] if row['draws'] else None
        if not row['draws']:
            for key in ('both_supported', 'shuffle_only', 'iads_only', 'neither', 'both_fidelities_positive'):
                row[key] = None
    return rows


def conditioning_panels(tables, arms, metrics, draws, *, focus_only, include_vocal, focus_tables=None):
    """Construct paired source draws on complete panels and use the published FOCUS mean when needed."""
    from e0_focus_v34 import population

    scope = 'FOCUS_union' if focus_only else 'DEV_FIT32'
    table = 'focus_source_arm_metric.csv' if focus_only else 'source_arm_metric.csv'
    ids, counts, data = completed_sources(tables / table, arms, metrics, scope=scope,
                                          include_pilot=True, require_all_blend_arms=False)
    if len(ids) != len(counts):
        raise ValueError(f'Incomplete {scope} conditioning grid')
    panels = [(scope, counts, resampled_means(data, draws))]
    if not focus_only:
        members = {r['row_id']: r for r in json.loads(REQUEST.read_text())['items']}
        _, vocal, focus = population(members)
        focus_counts = Counter(members[k]['source_id'] for k in focus)
        focus_means = focus_curve(focus_tables or tables, arms, metrics, focus_counts, draws,
                                  require_sources=focus_tables is not None)
        panels.append(('FOCUS_union', focus_counts, focus_means))
        if include_vocal:
            vocal_counts = Counter(members[key]['source_id'] for key in vocal)
            if any(counts[sid] != n for sid, n in vocal_counts.items()):
                raise ValueError('Whole-source scores cannot represent a partial-source vocal mask')
            vocal_data = data[[i for i, sid in enumerate(ids) if sid in vocal_counts]]
            panels.append(('vocal_panel', vocal_counts, resampled_means(vocal_data, draws)))
    return panels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path, help='C3 directory containing the source score export')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    parser.add_argument('--x-source', choices=(*FAMILIES, 'both'), required=True)
    parser.add_argument('--focus-only', action='store_true', help='Use a complete standalone FOCUS source export')
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import METRICS

    joint = args.x_source == 'both'
    control_keys = ('s_reencode', 'shuffled') if joint else (args.x_source,)
    families = ['IAD_SONIC'] + [FAMILIES[key] for key in control_keys]
    arms = [f'{family}_w{w:04d}' for family in families for w in STRENGTHS]
    if joint:
        arms.extend(('S', 'X'))
    panels = conditioning_panels(args.tables, arms, METRICS, draws, focus_only=args.focus_only, include_vocal=joint)
    rows = []
    coordinates = np.array(STRENGTHS) / 1000
    for scope, sizes, means in panels:
        if joint:
            rows.extend(joint_rows(scope, sizes, means, SEED))
            continue
        controls = means[:, len(STRENGTHS):]
        for i, w in enumerate(coordinates):
            target = means[:, i]
            hits, estimates = single_curve_estimates(target, controls, coordinates)
            for metric, estimate in estimates.items():
                rows.append(dict(scope=scope, n_sources=len(sizes), n_pairs=sum(sizes.values()), e3_w=w,
                                 reference=FAMILIES[args.x_source], metric=metric, target_pq=target[0, 0],
                                 min_control_pq=controls[0, :, 0].min(), max_control_pq=controls[0, :, 0].max(),
                                 mean_control_w_intervals=json.dumps(hits), **estimate,
                                 seed=SEED if estimate['draws'] else None))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
