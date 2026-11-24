"""Separate the locked xband contribution at FOCUS PQ from the contrast at xband's own PQ."""
import csv
import io
from collections import Counter

import numpy as np

from blend_extension_matched_pq import resampled_means
from xband_matched_error import summarize as error_contrasts
from xband_panel_contribution import contrast_rows, matched_components, weighted_xband
from xband_source_sensitivity import COSINE


METRICS = ('pq', 'mel_ssim', 'mmsnr', COSINE, 'visqol', 'kl')


def variant_cube(spec, files, arms):
    members = spec['xband_members']
    counts = Counter(members.values())
    sources = sorted(counts)
    scores = {}
    for filename, wanted in [('xband_target.csv', {arms[0]}), ('xband_controls.csv', set(arms[1:]))]:
        for row in csv.DictReader(io.StringIO(files[filename])):
            arm, key = row['arm'], row['row_id']
            if arm not in wanted:
                continue
            if members.get(key) != row['source_id'] or (key, arm) in scores:
                raise ValueError(f'Unpaired or duplicate locked xband variant {key}, {arm}')
            values = [float(row[m]) if row.get(m) else np.nan for m in METRICS]
            if any(row.get(m) and not np.isfinite(v) for m, v in zip(METRICS, values)):
                raise ValueError(f'Nonfinite measured xband score for {key}, {arm}')
            scores[key, arm] = values
    missing = [np.nan] * len(METRICS)
    per_source = []
    for sid in sources:
        variants = [[scores.get((key, arm), missing) for arm in arms]
                    for key in sorted(members) if members[key] == sid]
        per_source.append(np.mean(variants, axis=0))
    return sources, counts, np.array(per_source)


def component_row(panel, part, weights, counts, common, metric, coordinates, draws, crossings):
    # A missing xband value also makes that source's additive decomposition incomplete.
    paired = np.isfinite(panel).all(axis=(1, 2)) & np.isfinite(part).all(axis=(1, 2))
    target_pq = float(panel[:, 0, 0].mean()) if np.isfinite(panel[:, 0, 0]).all() else None
    row = dict(common, metric=metric, target_pq=target_pq, paired_sources=int(paired.sum()),
               paired_pairs=int(np.asarray(counts)[paired].sum()), xband_weight=float(weights.mean()))
    if not paired.all():
        return dict(row, status='INCOMPLETE_MEASUREMENTS', point_supported=None, draws=0)
    means = resampled_means(np.stack((panel, part), axis=-1), draws)
    target, curve = means[:, 0], means[:, 1:]
    if common['comparison'] == 'same_w':
        gaps = target[:, 1:] - curve[:, 0, 1:]
        w = np.full(gaps.shape[:2], coordinates[0])
    else:
        # Choose the lowest KL or highest ViSQOL by the whole panel, and use that root for both parts.
        direction = -1 if metric == 'kl' else 1
        means[:, :, 1, :] *= direction
        gaps, w = matched_components(target, curve, coordinates, crossings)
        gaps *= direction
    result, = contrast_rows(gaps, w, (metric,), dict(draws=len(means) - 1))
    row.update(result, status='COMPLETE' if result['point_supported'] else 'NO_PANEL_PQ_CROSSING')
    if common['scope'] == 'locked_single_xband':
        # Only the panel gap has a separate meaning within the xband-only population.
        for key in list(row):
            if key.startswith(('xband_contribution', 'remaining_contribution', 'remaining_minus_xband')) or key == 'remaining_larger_draws':
                del row[key]
    return row


def joint_band_row(panel, counts, common, control_w, draws, crossings):
    core = np.isfinite(panel[:, :, :4]).all(axis=(1, 2))
    quality = core & np.isfinite(panel[:, :, 4]).all(axis=1)
    row = dict(common, core_sources=int(core.sum()), visqol_sources=int(quality.sum()),
               visqol_pairs=int(np.asarray(counts)[quality].sum()))
    if not core.all():
        return dict(row, status='INCOMPLETE_CORE', draws=0)
    count_metrics = 5 if quality.all() else 4
    means = resampled_means(panel[:, :, :count_metrics], draws)
    # A same-w comparison only needs the single frozen knot of the control.
    grid = None if common['comparison'] == 'same_w' else control_w
    outputs = error_contrasts(means, [common['target_w']], crossings, blend_coordinates=grid)
    selected = next(r for r in outputs if r['comparison'] == common['comparison'])
    row.update(selected, status='COMPLETE' if quality.all() else 'INCOMPLETE_VISQOL')
    return row


def xband_quality_tables(spec, files, draws, match, crossings, read_source_scores):
    from joint_quality_v35 import joint_visqol_panel
    target = spec['selected_arm']
    arms = [target, *(a for grid in spec['control_grids'].values() for a in grid)]
    band_sources, band_counts, band = variant_cube(spec, files, arms)
    target_counts, target_values = read_source_scores(files['target.csv'], {target})
    control_counts, control_values = read_source_scores(files.get('round_two_source_arm_metric.csv', ''), set(arms[1:]),
                                                        require_all_panels=False)
    scope = 'FOCUS_union'
    counts = target_counts[scope]
    if any(counts.get(s) != n for s, n in control_counts[scope].items()):
        raise ValueError('FOCUS control and target source membership disagree')
    focus_sources = sorted(counts)
    focus_values = {**target_values[scope], **control_values[scope]}
    focus_cube = np.array([[[focus_values.get((s, a, m), np.nan) for m in ('pq', 'kl', 'visqol')]
                            for a in arms] for s in focus_sources])
    results, joint = [], []
    for control, grid in spec['control_grids'].items():
        grid_w = np.array([int(a.rsplit('_w', 1)[1]) / 1000 for a in grid])
        frozen = spec['frozen_index']
        for mode in ('same_w', 'matched_pq'):
            selected = [grid[frozen]] if mode == 'same_w' else grid
            coordinates = grid_w[[frozen]] if mode == 'same_w' else grid_w
            columns = [0, *(arms.index(a) for a in selected)]
            bands = band[:, columns]
            common = dict(control=control, comparison=mode, target_w=spec['selected_w'], seed=spec['seed'])
            band_header = dict(common, scope='locked_single_xband', n_sources=len(band_sources), n_pairs=sum(band_counts.values()))
            joint.append(joint_band_row(bands, [band_counts[s] for s in band_sources], band_header, coordinates, draws, crossings))
            for j, metric in enumerate(('kl', 'visqol'), 1):
                panel = focus_cube[:, columns][:, :, [0, j]]
                subset = bands[:, :, [0, METRICS.index(metric)]]
                part, weights = weighted_xband(focus_sources, counts, panel, band_sources, band_counts, subset)
                focus = dict(common, scope=scope, n_sources=len(focus_sources), n_pairs=sum(counts.values()),
                             xband_sources=len(band_sources), xband_pairs=sum(band_counts.values()),
                             remaining_sources=int((weights < 1).sum()), remaining_pairs=sum(counts.values()) - sum(band_counts.values()))
                results.append(component_row(panel, part, weights, [counts[s] for s in focus_sources], focus,
                                             metric, coordinates, draws, crossings))
                results.append(component_row(subset, subset, np.ones(len(band_sources)), [band_counts[s] for s in band_sources],
                                             band_header, metric, coordinates, draws, crossings))
    shared = joint_visqol_panel('locked_single_xband', [band_counts[s] for s in band_sources],
                                band[:, :, [0, METRICS.index('visqol')]], spec, draws, match, crossings)
    return results, joint, shared
