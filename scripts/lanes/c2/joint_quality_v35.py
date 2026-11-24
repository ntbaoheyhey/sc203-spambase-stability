"""Compare frozen ViSQOL with the stronger of two ablations at the same panel PQ."""
import json

import numpy as np


def pq_crossing_summary(target, curve, grid, crossings):
    """Count disjoint solution intervals, merging a shared knot or contiguous plateau."""
    strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
    components = np.zeros(len(target), dtype=int)
    reached_right = np.zeros(len(target), dtype=bool)
    plateau = np.zeros(len(target), dtype=bool)
    first = np.full(len(target), np.nan)
    last = np.full(len(target), np.nan)
    point = []
    for i, lower, upper in crossings(target, curve):
        hit = np.isfinite(lower)
        connected = reached_right & (lower == 0)
        components += hit & ~connected
        plateau |= hit & (upper > lower)
        start, end = strengths[i:i + 2]
        left, right = start + (end - start) * lower, start + (end - start) * upper
        first = np.where(hit & ~np.isfinite(first), left, first)
        last = np.where(hit, right, last)
        if hit[0]:
            bounds = [float(left[0]), float(right[0])]
            if connected[0]:
                point[-1][1] = bounds[1]
            else:
                point.append(bounds)
        reached_right = hit & (upper == 1)
    sampled = components[1:]
    summary = dict(point_w_intervals=json.dumps(point, separators=(',', ':')),
                   no_crossing_draws=int((sampled == 0).sum()), one_component_draws=int((sampled == 1).sum()),
                   multiple_component_draws=int((sampled > 1).sum()), plateau_draws=int(plateau[1:].sum()))
    for name, values in [('first_w', first), ('last_w', last)]:
        supported = values[1:][sampled > 0]
        lo, hi = np.quantile(supported, [.025, .975]) if len(supported) else (None, None)
        summary['conditional_' + name + '_lo'], summary['conditional_' + name + '_hi'] = lo, hi
    return components > 0, summary


def joint_visqol_panel(scope, counts, cube, spec, draws, match, crossings):
    """Count PQ crossings on shared draws and estimate ViSQOL only on measured grids."""
    # The first column is the frozen candidate, followed by the two registered grids.
    arms = [spec['selected_arm'], *(a for grid in spec['control_grids'].values() for a in grid)]
    indices = draws(len(counts))
    means = np.concatenate((cube.mean(axis=0, keepdims=True), cube[indices].mean(axis=1)))
    target = means[:, 0]
    row = dict(scope=scope, n_sources=len(counts), n_pairs=sum(counts), target_w=spec['selected_w'],
               target_pq=float(target[0, 0]) if np.isfinite(target[0, 0]) else None,
               seed=spec['seed'], planned_draws=len(indices), pq_draws=0, quality_draws=0,
               both_pq_draws=None, only_no_prompt=None, only_no_vocal=None, neither=None,
               point_both_pq=None, point_stronger_control=None, delta_visqol=None,
               conditional_lo=None, conditional_hi=None, wins_against_both=None)
    hits, gaps = {}, {}
    paired = np.ones(len(counts), dtype=bool)
    for control, grid in spec['control_grids'].items():
        cols = [arms.index(a) for a in grid]
        panel = cube[:, [0, *cols]]
        pq_ready = np.isfinite(panel[:, :, 0]).all(axis=1)
        quality_ready = np.isfinite(panel).all(axis=(1, 2))
        key = control.replace('-', '_')
        row[key + '_pq_grid_sources'] = int(pq_ready.sum())
        row[key + '_quality_grid_sources'] = int(quality_ready.sum())
        paired &= quality_ready
        if pq_ready.all():
            curve = means[:, cols]
            hits[control], support = pq_crossing_summary(target, curve, grid, crossings)
            row.update({key + '_' + name: value for name, value in support.items()})
            if quality_ready.all():
                gaps[control] = match(target, curve)[:, 0]
    row.update(joint_quality_sources=int(paired.sum()), joint_quality_pairs=int(np.asarray(counts)[paired].sum()))
    if len(hits) != 2:
        return dict(row, status='INCOMPLETE_PQ_GRID')
    prompt, vocal = hits['no-prompt'], hits['no-vocal']
    common = prompt & vocal
    row.update(pq_draws=len(indices), point_both_pq=bool(common[0]), both_pq_draws=int(common[1:].sum()),
               only_no_prompt=int((prompt & ~vocal)[1:].sum()), only_no_vocal=int((~prompt & vocal)[1:].sum()),
               neither=int((~prompt & ~vocal)[1:].sum()))
    if len(gaps) != 2:
        return dict(row, status='INCOMPLETE_VISQOL_GRID')
    # Choose the stronger control separately in every source draw.
    joint = np.minimum(gaps['no-prompt'], gaps['no-vocal'])
    if not np.array_equal(np.isfinite(joint), common):
        raise ValueError('Paired ViSQOL scores and common PQ support disagree on ' + scope)
    sampled = joint[1:][common[1:]]
    row.update(status='COMPLETE' if common[0] else 'NO_JOINT_PANEL_PQ_CROSSING', quality_draws=len(indices),
               wins_against_both=int((sampled > 0).sum()))
    if common[0]:
        row['delta_visqol'] = float(joint[0])
        row['point_stronger_control'] = ' '.join(c for c, gap in gaps.items() if gap[0] == joint[0])
    if len(sampled):
        row['conditional_lo'], row['conditional_hi'] = np.quantile(sampled, [.025, .975])
    return row


def joint_source_quality(spec, files, draws, match, crossings, read_source_scores):
    target = spec['selected_arm']
    arms = [target, *(a for grid in spec['control_grids'].values() for a in grid)]
    panels, full = read_source_scores(files['target.csv'], {target})
    control_counts, controls = read_source_scores(files['round_two_source_arm_metric.csv'], set(arms),
                                                  require_all_panels=False)
    rows = []
    for scope, counts in panels.items():
        if any(counts.get(s) != n for s, n in control_counts[scope].items()):
            raise ValueError('Joint comparison source membership differs on ' + scope)
        ids = sorted(counts)
        values = controls[scope].copy()
        values.update({key: value for key, value in full[scope].items() if np.isfinite(value)})
        cube = np.array([[[values.get((s, a, m), np.nan) for m in ('pq', 'visqol')] for a in arms] for s in ids])
        rows.append(joint_visqol_panel(scope, [counts[s] for s in ids], cube, spec, draws, match, crossings))
    return rows
