"""Find blend weights where E3 exceeds both measured fidelities, before PQ matching."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import completed_sources, resampled_means
from blend_grid_v34 import blend_grid, grid_columns, score_rows


ROOT = Path(__file__).resolve().parents[3]
REQUEST = ROOT / 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'
TABLES = Path('outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-iads-scalar32-r1')
STRENGTHS = (0, 250, 500, 750, 1000)
METRICS = ('mel_ssim', 'mmsnr')


def devfit_panel(folder, members, arms, draw_indices):
    counts = Counter(row['source_id'] for row in members.values())
    sources = {sid: i for i, sid in enumerate(sorted(counts))}
    arm_idx = {a: i for i, a in enumerate(arms)}
    by_source = np.full((len(sources), len(arms), len(METRICS)), np.nan)
    for row in score_rows(folder / 'source_arm_metric.csv', arms):
        arm, metric, sid = row['arm'], row['metric'], row['source_id']
        if metric not in METRICS:
            continue
        if int(row['n_variants']) != counts[sid] or int(row['n_eligible']) != counts[sid]:
            raise ValueError(f'Incomplete DEV_FIT coverage for {sid}, {arm}, {metric}')
        key = sources[sid], arm_idx[arm], METRICS.index(metric)
        if not np.isnan(by_source[key]):
            raise ValueError(f'Duplicate DEV_FIT score for {sid}, {arm}, {metric}')
        by_source[key] = float(row['value'])

    if not np.isfinite(by_source).all():
        raise ValueError('Missing or nonfinite DEV_FIT fidelity on the measured grid')

    # The first row gives all sources equal weight. Each remaining row represents
    # one paired bootstrap draw, shared by every system and metric.
    weights = np.zeros((1 + len(draw_indices), len(sources)), dtype=np.int32)
    weights[0] = 1
    np.add.at(weights[1:], (np.arange(len(draw_indices))[:, None], draw_indices), 1)
    means = (weights @ by_source.reshape(len(sources), -1) / len(sources)).reshape(
        len(weights), len(arms), len(METRICS))
    return 'DEV_FIT32', len(sources), len(members), means


def focus_panel(folder, members, focus, arms, focus_draws):
    source_path = folder / 'focus_source_arm_metric.csv'
    if source_path.is_file() and focus_draws is not None:
        ids, counts, values = completed_sources(source_path, arms, METRICS, include_pilot=True, scope='FOCUS_union')
        expected = Counter(members[key]['source_id'] for key in focus)
        if counts != expected or set(ids) != set(expected):
            raise ValueError('Incomplete fidelity grid on the locked FOCUS source panel')
        return 'FOCUS_union', len(ids), len(focus), resampled_means(values, focus_draws)

    # Historical C3 exports have a complete FOCUS mean but no source-level FOCUS rows.
    arm_idx = {arm: i for i, arm in enumerate(arms)}
    focus_n = len({members[k]['source_id'] for k in focus})
    focus_mean = np.full((1, len(arms), len(METRICS)), np.nan)
    for row in score_rows(folder / 'focus_scores.csv', arms):
        if (row['stratum'], row['label'], row['reference']) != ('population', 'FOCUS_union', 'ABSOLUTE'):
            continue
        arm, metric = row['arm'], row['metric']
        if metric not in METRICS:
            continue
        if int(row['n']) != focus_n or int(row['eligible_pairs']) != len(focus):
            raise ValueError(f'Incomplete FOCUS coverage for {arm}, {metric}')
        key = 0, arm_idx[arm], METRICS.index(metric)
        if not np.isnan(focus_mean[key]):
            raise ValueError(f'Duplicate FOCUS mean for {arm}, {metric}')
        focus_mean[key] = float(row['mean'])
    if not np.isfinite(focus_mean).all():
        raise ValueError('Missing or nonfinite FOCUS fidelity on the measured grid')
    return 'FOCUS_union', focus_n, len(focus), focus_mean


def read_means(folder, members, focus, arms, draw_indices, *, focus_draws=None, focus_only=False):
    panels = [] if focus_only else [devfit_panel(folder, members, arms, draw_indices)]
    panels.append(focus_panel(folder, members, focus, arms, focus_draws))
    return panels


def strict_intervals(alpha, gaps):
    """Solve both linear inequalities on every segment; gaps are draw × node × metric."""
    alpha, gaps = np.asarray(alpha, dtype=float), np.asarray(gaps, dtype=float)
    if (alpha.ndim != 1 or len(alpha) < 2 or not np.all(np.diff(alpha) > 0)
            or gaps.ndim != 3 or gaps.shape[1:] != (len(alpha), len(METRICS)) or not len(gaps)
            or not np.isfinite(gaps).all() or not np.isfinite(alpha).all()):
        raise ValueError('Expected two finite fidelity gaps on an increasing alpha grid for each draw')
    positive = gaps > 0
    left, right = gaps[:, :-1], gaps[:, 1:]
    left_ok, right_ok = positive[:, :-1], positive[:, 1:]
    fraction = np.divide(left, left - right, out=np.zeros_like(left), where=left_ok != right_ok)
    enter = np.where(~left_ok & right_ok, fraction, 0).max(axis=2)
    exit_at = np.where(left_ok & ~right_ok, fraction, 1).min(axis=2)
    nonempty = (left_ok | right_ok).all(axis=2) & (enter < exit_at)
    lower = alpha[:-1] + enter * np.diff(alpha)
    upper = alpha[:-1] + exit_at * np.diff(alpha)
    positive_nodes = positive.all(axis=2)

    # First loss when traversing alpha from S. A draw already failing at S
    # gets 0; one winning throughout the observed grid gets 1.
    prefix = np.full(len(gaps), alpha[-1], dtype=float)
    prefix[~positive_nodes[:, 0]] = alpha[0]
    first_loss_node = np.argmax(~positive_nodes, axis=1)
    crossing_rows = np.flatnonzero(positive_nodes[:, 0] & ~positive_nodes.all(axis=1))
    prefix[crossing_rows] = upper[crossing_rows, first_loss_node[crossing_rows] - 1]

    regions = []
    previous_segment = -2
    for j in np.flatnonzero(nonempty[0]):
        if j == previous_segment + 1 and positive_nodes[0, j]:
            regions[-1]['alpha_end'] = upper[0, j]
            regions[-1]['end_included'] = bool(positive_nodes[0, j + 1])
        else:
            regions.append(dict(alpha_start=lower[0, j], start_included=bool(positive_nodes[0, j]),
                                alpha_end=upper[0, j], end_included=bool(positive_nodes[0, j + 1])))
        previous_segment = j
    return regions, prefix, positive_nodes


def summarize(panels, alpha, seed):
    intervals, contrasts = [], []
    for scope, n_sources, n_pairs, means in panels:
        for i, strength in enumerate(STRENGTHS):
            gaps = means[:, i, None, :] - means[:, len(STRENGTHS):, :]
            regions, prefix, positive = strict_intervals(alpha, gaps)
            draws = len(means) - 1
            common = dict(scope=scope, n_sources=n_sources, n_pairs=n_pairs, e3_w=strength / 1000)
            prefix_lo, prefix_hi = np.quantile(prefix[1:], [.025, .975]) if draws else (None, None)
            summary = dict(first_loss_alpha=prefix[0], first_loss_lo=prefix_lo, first_loss_hi=prefix_hi,
                           draws=draws, seed=seed if draws else None,
                           draws_without_gain_at_s=int((~positive[1:, 0]).sum()) if draws else None,
                           draws_winning_at_all_nodes=int(positive[1:].all(axis=1).sum()) if draws else None)
            if not regions:
                intervals.append(dict(**common, n_intervals=0, interval=None, alpha_start=None,
                                      start_included=None, alpha_end=None, end_included=None, **summary))
            for number, region in enumerate(regions, 1):
                intervals.append(dict(**common, n_intervals=len(regions), interval=number, **region, **summary))

            bounds = np.quantile(gaps[1:], [.025, .975], axis=0) if draws else None
            for j, weight in enumerate(alpha):
                row = dict(**common, blend_alpha=weight, both_positive=bool(positive[0, j]),
                           draws=draws, seed=seed if draws else None)
                for k, name in enumerate(METRICS):
                    row['delta_' + name] = gaps[0, j, k]
                    row['lo_' + name] = bounds[0, j, k] if draws else None
                    row['hi_' + name] = bounds[1, j, k] if draws else None
                contrasts.append(row)
    return intervals, contrasts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='Checkout with C3 scoring code and tables')
    parser.add_argument('--tables', type=Path, help='C3 directory containing source_arm_metric.csv and focus_scores.csv')
    parser.add_argument('--blend-request', type=Path, help='C4 DEV_FIT request with blend_alpha for the scored grid')
    parser.add_argument('--focus-only', action='store_true', help='Report the locked FOCUS panel only')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import population

    request = json.loads(REQUEST.read_text())
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the exploratory E3 DEV_FIT request')
    members = {r['row_id']: r for r in request['items']}
    _, _, focus = population(members)
    n = len({r['source_id'] for r in members.values()})
    blend_arms, alpha = blend_grid(args.blend_request)
    arms = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS] + blend_arms
    panels = read_means(args.tables or args.c3_root / TABLES, members, focus, arms, draws(n),
                        focus_draws=draws, focus_only=args.focus_only)
    intervals, nodes = summarize(panels, alpha, SEED)
    grid = grid_columns(blend_arms, alpha)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in [('alpha_intervals.csv', intervals), ('fixed_alpha_contrasts.csv', nodes)]:
        with (args.output_dir / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=[*rows[0], *grid], lineterminator='\n')
            writer.writeheader()
            writer.writerows({**row, **grid} for row in rows)


if __name__ == '__main__':
    main()
