"""Compare the frozen prompt-vocal operating point with round-one E3 on the same sources."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
from time import monotonic

import numpy as np


PANEL_SIZES = {'DEV_FIT32': (32, 224), 'FOCUS_union': (28, 140), 'vocal_panel': (17, 119)}
CORE_METRICS = ('pq', 'mel_ssim', 'mmsnr')
DIRECT_METRICS = (*CORE_METRICS, 'lsd', 'kl', 'visqol')
SPECTRAL_METRICS = ('lsd', 'visqol')
FIDELITY_DIRECTION = {'mel_ssim': 1, 'mmsnr': 1, 'lsd': -1, 'visqol': 1, 'kl': -1}


def read_source_scores(body, arms, *, require_all_panels=True):
    counts = {scope: {} for scope in PANEL_SIZES}
    scores = {scope: {} for scope in PANEL_SIZES}
    for row in csv.DictReader(io.StringIO(body)):
        scope, sid, arm, metric = (row[key] for key in ('scope', 'source_id', 'arm', 'metric'))
        if scope not in counts or arm not in arms or metric not in DIRECT_METRICS:
            continue
        eligible = int(row['n_eligible'])
        if eligible <= 0 or counts[scope].setdefault(sid, eligible) != eligible:
            raise ValueError('Inconsistent variant count for ' + sid)
        key = (sid, arm, metric)
        if key in scores[scope]:
            raise ValueError('Duplicate source score: ' + str(key))
        value = np.nan
        if row['complete'] == 'True':
            value = float(row['value'])
            if int(row['n_variants']) != eligible or not np.isfinite(value):
                raise ValueError('Invalid complete source score: ' + str(key))
        scores[scope][key] = value
    for scope, panel in counts.items():
        if require_all_panels and (len(panel), sum(panel.values())) != PANEL_SIZES[scope]:
            raise ValueError('Expected the complete released panel for ' + scope)
    return counts, scores


def direct_contrast(target, reference, metric, ids, counts, scores, stats):
    pairs = {}
    for sid in ids:
        a = scores.get((sid, target, metric), np.nan)
        b = scores.get((sid, reference, metric), np.nan)
        if np.isfinite(a) and np.isfinite(b):
            pairs[sid] = [float(a - b)]
    coverage = dict(n_sources=len(pairs), n_pairs=sum(counts[sid] for sid in pairs))
    if len(pairs) != len(ids):
        return dict(coverage, status='INCOMPLETE', delta=None, lo=None, hi=None)
    estimate = stats(pairs)
    return dict(coverage, status='COMPLETE', delta=estimate['mean'], lo=estimate['lo'], hi=estimate['hi'])


def matched_panel(matrix, grid, draws, match, crossings, metrics=CORE_METRICS[1:], *, fixed_index=None):
    """Match the panel PQ on each shared source draw and retain the point-estimate roots."""
    means = np.concatenate([matrix.mean(axis=0, keepdims=True), matrix[draws(len(matrix))].mean(axis=1)])
    # The C3 kernel maximizes control fidelity at each crossing. Return all effects in raw metric units.
    signs = np.array([FIDELITY_DIRECTION[metric] for metric in metrics])
    means[:, :, 1:] *= signs
    candidate, curve = means[:, 0], means[:, 1:]
    gaps = match(candidate, curve)
    keep = np.isfinite(gaps[1:]).all(axis=1)
    supported = gaps[1:][keep]
    strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
    intervals = []
    # Each metric can attain its best control at a different crossing of the panel PQ.
    best = np.full(len(metrics), -np.inf)
    locations = [None] * len(best)
    for segment, lower, upper in crossings(candidate[:1], curve[:1]):
        if not np.isfinite(lower[0]):
            continue
        left, right = strengths[segment:segment + 2]
        start, end = (left + (right - left) * f for f in (lower[0], upper[0]))
        if intervals and start == intervals[-1][1]:
            intervals[-1][1] = end
        else:
            intervals.append([start, end])
        for fraction in (lower[0], upper[0]):
            scores = (1 - fraction) * curve[0, segment, 1:] + fraction * curve[0, segment + 1, 1:]
            for k in np.flatnonzero(scores > best):
                best[k] = scores[k]
                locations[k] = (segment, fraction, left + (right - left) * fraction)
    result = dict(target_pq=candidate[0, 0], mean_crossings_w=intervals, draws=len(keep),
                  supported_draws=int(keep.sum()), missing_crossings=int((~keep).sum()),
                  joint_fidelity_wins=int(np.all(supported > 0, axis=1).sum()))
    for k, metric in enumerate(metrics):
        lo, hi = np.quantile(signs[k] * supported[:, k], [.025, .975]) if len(supported) else (None, None)
        result[metric] = dict(delta=signs[k] * gaps[0, k] if np.isfinite(gaps[0, k]) else None,
                              conditional_lo=lo, conditional_hi=hi)
        if fixed_index is not None:
            # Subtract within the same source draw and restore the metric's native direction.
            fixed_gap = candidate[:, k + 1] - curve[:, fixed_index, k + 1]
            change = signs[k] * (gaps[:, k] - fixed_gap)
            sampled = change[1:][keep]
            low, high = np.quantile(sampled, [.025, .975]) if len(sampled) else (None, None)
            result[metric].update(match_minus_fixed=change[0] if np.isfinite(change[0]) else None,
                                  match_minus_fixed_lo=low, match_minus_fixed_hi=high)
    return result, locations


def compare_points(spec, body, draws, stats, match, crossings):
    target, grid = spec['selected_arm'], spec['e3_grid']
    counts, scores = read_source_scores(body, {target, *grid})
    result = {}
    for scope, count in counts.items():
        ids = sorted(count)
        values = scores[scope]
        direct = {}
        for name, arm in [('frozen_e3', spec['frozen_e3']), ('same_w_e3', spec['same_w_e3'])]:
            direct[name] = dict(arm=arm, metrics={
                metric: direct_contrast(target, arm, metric, ids, count, values, stats)
                for metric in DIRECT_METRICS})
        matrix = np.array([[[values.get((sid, arm, metric), np.nan) for metric in CORE_METRICS]
                            for arm in [target, *grid]] for sid in ids])
        if not np.isfinite(matrix).all():
            raise ValueError('Matched E3 requires complete paired PQ and fidelity on ' + scope)
        matched, _ = matched_panel(matrix, grid, draws, match, crossings)
        matched['mean_crossings_e3_w'] = matched.pop('mean_crossings_w')
        result[scope] = dict(n_sources=len(ids), n_pairs=sum(count.values()), direct=direct, matched_e3=matched)
    return result


def load_source_statistics(root, spec, files):
    for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
        (root / name).write_text(files[name])
    sys.path.insert(0, str(root))
    from devfit32_tables_v34 import DRAWS, SEED, draws, stats
    from matched_power_v34 import crossing_fractions, matched_fidelity
    if (DRAWS, SEED) != (spec['draws'], spec['seed']):
        raise ValueError('C3 source draws differ from the frozen selection')
    return draws, stats, matched_fidelity, crossing_fractions


def main_round2_reference(spec, files):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        methods = load_source_statistics(Path(tmp), spec, files)
        panels = compare_points(spec, files['round_two_source_arm_metric.csv'], *methods)
    focus = panels['FOCUS_union']['direct']['frozen_e3']['metrics']
    result = dict(status='COMPLETE_ROUND2_E3_REFERENCE', selected_w=spec['selected_w'],
                  selected_arm=spec['selected_arm'], freeze_commit=spec['freeze_commit'],
                  c3_commit=spec['c3_commit'], c3_output=spec['c3_output'], e3_grid=spec['e3_grid'],
                  draws=spec['draws'], seed=spec['seed'],
                  n_sources=32, n_pairs=224, panels=panels,
                  focus_minus_frozen_e3={k: focus[k]['delta'] for k in CORE_METRICS})
    out = Path('round2-e3-reference')
    out.mkdir(exist_ok=True)
    temp = out / 'result.json.tmp'
    temp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    temp.replace(out / 'result.json')


def main_round2_pq_support(spec, files):
    """Measure the PQ support shared by both controls before their quality scores arrive."""
    from collections import Counter

    start = monotonic()
    out = Path.cwd() / 'round2-pq-support'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        draws, _, match, crossings = load_source_statistics(root, spec, files)
        (root / 'joint_quality_v35.py').write_text(files['joint_quality_v35.py'])
        from joint_quality_v35 import joint_source_quality, joint_visqol_panel
        from e0_focus_v34 import paired_matrix

        source = files['round_two_source_arm_metric.csv']
        rows = joint_source_quality(spec, {'target.csv': source, 'round_two_source_arm_metric.csv': source},
                                    draws, match, crossings, read_source_scores)
        members = {key: {'source_id': sid} for key, sid in spec['xband_members'].items()}
        counts = Counter(spec['xband_members'].values())
        arms = [spec['selected_arm'], *(a for grid in spec['control_grids'].values() for a in grid)]
        scores = {}
        for row in csv.DictReader(io.StringIO(files['xband_pq.csv'])):
            key, arm = row['row_id'], row['arm']
            if members[key]['source_id'] != row['source_id'] or (key, arm) in scores:
                raise ValueError('Unpaired or duplicate xband PQ row')
            scores[key, arm] = {'pq': float(row['pq'])}
        pq, ids = paired_matrix(members, scores, members, arms, ['pq'], return_sources=True)
        if (len(ids), sum(counts[sid] for sid in ids)) != (8, 9):
            raise ValueError('Incomplete single-xband PQ grid')
        cube = np.concatenate((pq, np.full_like(pq, np.nan)), axis=2)
        rows.append(joint_visqol_panel('locked_single_xband', [counts[sid] for sid in ids], cube,
                                       spec, draws, match, crossings))
        if any(r['pq_draws'] != spec['draws'] or r['quality_draws'] != 0 for r in rows):
            raise ValueError('Expected paired PQ grids on all four panels')
        fields = ['scope', 'n_sources', 'n_pairs', 'target_w', 'target_pq', 'seed', 'pq_draws', 'point_both_pq',
                  'both_pq_draws', 'only_no_prompt', 'only_no_vocal', 'neither']
        fields.extend(k for k in rows[0] if k.startswith(('no_prompt_', 'no_vocal_')) and 'quality' not in k)
        stage = root / 'results'
        stage.mkdir()
        with (stage / 'pq_support.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)
        result = dict(status='COMPLETE_PAIRED_PQ_SUPPORT', n_sources=32, n_pairs=224, seed=spec['seed'],
                      draws=spec['draws'], freeze_commit=spec['freeze_commit'], c3_commit=spec['c3_commit'],
                      c3_output=spec['c3_output'], common_pq_draws={r['scope']:r['both_pq_draws'] for r in rows},
                      wall_s=monotonic()-start)
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)


def match_complete_grid(matrix, grid, metrics, counts, draws, match, crossings, *, fixed_index=None):
    """Pair a metric group only on a fully scored panel, recording its own coverage."""
    target_ready = np.isfinite(matrix[:, 0]).all(axis=1)
    control_ready = np.isfinite(matrix[:, 1:]).all(axis=(1, 2))
    complete = target_ready & control_ready
    if complete.all():
        result, locations = matched_panel(matrix, grid, draws, match, crossings, metrics, fixed_index=fixed_index)
        result['status'] = 'COMPLETE' if result['mean_crossings_w'] else 'NO_PANEL_PQ_CROSSING'
    else:
        status = 'INCOMPLETE_CONTROL_GRID' if target_ready.all() else 'INCOMPLETE_PAIRED_GRID'
        result = dict(status=status, target_pq=matrix[:, 0, 0].mean())
        locations = [None] * len(metrics)
    result['target_score_sources'] = int(target_ready.sum())
    result['control_grid_sources'] = int(control_ready.sum())
    result['complete_grid_sources'] = int(complete.sum())
    result['complete_grid_pairs'] = sum(n for n, ok in zip(counts, complete) if ok)
    return result, locations


def compare_sources(spec, files, draws, stats, match, crossings):
    target, grid = spec['selected_arm'], spec['control_grid']
    target_counts, target_values = read_source_scores(files['target.csv'], {target})
    control_counts, control_values = read_source_scores(files['round_two_source_arm_metric.csv'], {target, *grid},
                                                       require_all_panels=False)
    same_w = grid.index(spec['same_w_control'])
    spectral = (*SPECTRAL_METRICS, 'kl') if spec.get('include_kl') else SPECTRAL_METRICS
    metrics = (*CORE_METRICS, *spectral)
    panels, rows = {}, []
    for scope, count in target_counts.items():
        if any(count.get(sid) != n for sid, n in control_counts[scope].items()):
            raise ValueError('Target and control disagree on source ID or eligible variant count on ' + scope)
        ids = sorted(count)
        values = target_values[scope].copy()
        supplemental = {metric: 0 for metric in spectral}
        for key, value in control_values[scope].items():
            _, arm, metric = key
            if arm != target:
                values[key] = value
            elif metric in supplemental and np.isfinite(value) and not np.isfinite(values.get(key, np.nan)):
                values[key] = value
                supplemental[metric] += 1
        matrix = np.array([[[values.get((sid, arm, metric), np.nan) for metric in metrics]
                            for arm in [target, *grid]] for sid in ids])
        core = matrix[:, :, :len(CORE_METRICS)]
        if not np.isfinite(core[:, 0]).all():
            raise ValueError('Incomplete frozen target on ' + scope)
        counts = [count[sid] for sid in ids]
        matched, locations = match_complete_grid(core, grid, CORE_METRICS[1:], counts, draws, match, crossings)
        for j, metric in enumerate(spectral, start=len(CORE_METRICS)):
            detail, chosen = match_complete_grid(matrix[:, :, [0, j]], grid, (metric,), counts, draws, match, crossings,
                                                 fixed_index=spec.get('frozen_index'))
            delta = detail.pop(metric, dict(delta=None, conditional_lo=None, conditional_hi=None))
            if 'joint_fidelity_wins' in detail:
                detail['favorable_draws'] = detail.pop('joint_fidelity_wins')
            matched[metric] = {**delta, **detail}
            locations.extend(chosen)
        fixed = {m: direct_contrast(target, grid[same_w], m, ids, count, values, stats) for m in metrics}
        for mode, positions, summary in [
            ('same_w', [(same_w, 0., spec['selected_w'])] * (len(metrics) - 1), fixed),
            ('matched_panel_pq', locations, matched),
        ]:
            deltas = np.full((len(ids), len(positions)), np.nan)
            for k, position in enumerate(positions):
                if position is None:
                    continue
                segment, fraction, _ = position
                curve = matrix[:, 1:, k + 1]
                # The fixed-strength point can be the last control knot.
                control = curve[:, segment] if fraction == 0 else (
                    (1 - fraction) * curve[:, segment] + fraction * curve[:, segment + 1])
                deltas[:, k] = matrix[:, 0, k + 1] - control
                estimate = summary[metrics[k + 1]]['delta']
                if estimate is not None and not np.isclose(deltas[:, k].mean(), estimate, atol=1e-12, rtol=1e-12):
                    raise ValueError('Source differences do not sum to the paired panel contrast')
            primary = deltas[:, :len(CORE_METRICS) - 1]
            measured = np.isfinite(primary).all(axis=1)
            summary['evaluated_sources'] = int(measured.sum())
            summary['evaluated_pairs'] = sum(count[sid] for sid, ok in zip(ids, measured) if ok)
            summary['both_higher_sources'] = int((primary[measured] > 0).all(axis=1).sum()) if measured.any() else None
            for k, metric in enumerate(spectral, start=len(CORE_METRICS) - 1):
                observed = np.isfinite(deltas[:, k])
                summary[metric]['evaluated_sources'] = int(observed.sum())
                summary[metric]['evaluated_pairs'] = sum(n for n, ok in zip(counts, observed) if ok)
                favorable = FIDELITY_DIRECTION[metric] * deltas[observed, k] > 0
                summary[metric]['favorable_sources'] = int(favorable.sum()) if observed.any() else None
            for sid, pair in zip(ids, deltas):
                row = dict(scope=scope, source_id=sid, n_variants=count[sid], control=spec['control'],
                           comparison=mode, target_w=spec['selected_w'], panel_target_pq=matched['target_pq'])
                for k, metric in enumerate(metrics[1:]):
                    row['control_w_' + metric] = positions[k][2] if positions[k] is not None else None
                    row['delta_' + metric] = pair[k] if np.isfinite(pair[k]) else None
                rows.append(row)
        panels[scope] = dict(n_sources=len(ids), n_pairs=sum(count.values()), same_w=fixed, matched_panel_pq=matched,
                             target_sources_supplemented=supplemental)
    return panels, rows


def main_round2_source_pairs(spec, files):
    out = Path.cwd() / 'round2-source-pairs'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        methods = load_source_statistics(root, spec, files)
        panels, rows = compare_sources(spec, files, *methods)
        stage = root / 'results'
        stage.mkdir()
        with (stage / 'paired_sources.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        focus = panels['FOCUS_union']
        measured = panels['DEV_FIT32']['same_w']
        result = dict(status='COMPLETE_ROUND2_SOURCE_PAIRS', n_sources=measured['evaluated_sources'],
                      n_pairs=measured['evaluated_pairs'], panels=panels,
                      control=spec['control'], selected_arm=spec['selected_arm'], selected_w=spec['selected_w'],
                      control_grid=spec['control_grid'], freeze_commit=spec['freeze_commit'],
                      target_release=spec['target_release'], control_release=[spec['c3_commit'], spec['c3_output']],
                      draws=spec['draws'], seed=spec['seed'], focus_both_higher_sources={
                          mode: focus[mode]['both_higher_sources'] for mode in ('same_w', 'matched_panel_pq')})
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)


def released_spectral_subset(common, score):
    """Retain C3's matched result on the songs that have its entire spectral grid."""
    row = dict(common, comparison='matched_available_sources_pq', metric=score['metric'], unit=score['unit'],
               status=score['status'], k4_status=score['k4_status'], source_ids=score['source_ids'],
               mean_crossings=score['mean_crossings'], measurement_source='matched_lsd_visqol.csv')
    for name in ('n_sources', 'n_pairs', 'draws', 'supported_draws', 'favorable_draws'):
        row[name] = int(score[name]) if score[name] else None
    row['missing_crossings'] = int(score['missing_draws'])
    for name, column in [('target_panel_pq', 'target_pq'), ('delta', 'delta'),
                         ('lo', 'conditional_lo'), ('hi', 'conditional_hi')]:
        row[name] = float(score[column]) if score[column] else None
    return row


def paired_panel_fad(score, scope, spec):
    data = dict(status='NOT_RELEASED', n_sources=None, n_pairs=None, draws=0, delta=None, lo=None, hi=None)
    if score is None:
        return data
    data.update(status=score['status'], n_sources=int(score['n_sources']), n_pairs=int(score['n_pairs']),
                draws=int(score['draws']))
    if score['status'] == 'COMPLETE':
        values = [float(score[k]) for k in ('mean', 'lo', 'hi')]
        if (not np.isfinite(values).all() or int(score['seed']) != spec['seed']
                or data['draws'] != spec['draws'] or (data['n_sources'], data['n_pairs']) != PANEL_SIZES[scope]):
            raise ValueError('Incomplete paired FAD distribution for ' + scope)
        data.update(delta=values[0], lo=values[1], hi=values[2])
    return data


def quality_profile_rows(spec, files, panels, source_rows):
    """Keep per-source spectral contrasts and whole-panel FAD in their measured comparison modes."""
    scope_root = {(r['scope'], r['comparison']): r for r in source_rows}
    def released(name):
        return csv.DictReader(io.StringIO(files.get(name, '')))

    arm, ref = spec['selected_arm'], spec['same_w_control']
    family = ref.rsplit('_w', 1)[0]
    matching = {(r['scope'], r['metric']): r for r in released('matched_lsd_visqol.csv')
                if r['arm'] == arm and r['reference'] == family}
    fad = {r['scope']: r for r in released('fad32.csv') if r['arm'] == arm and r['reference'] == ref}
    fad_k4 = {r['scope']: r['k4_status'] for r in released('frozen_ablation_fad_k4.csv')
              if r['arm'] == arm and r['reference'] == ref}
    output = []
    for scope, panel in panels.items():
        common = dict(scope=scope, control=spec['control'], target_w=spec['selected_w'],
                      target_panel_pq=panel['matched_panel_pq']['target_pq'],
                      target_sources=panel['n_sources'], target_pairs=panel['n_pairs'], seed=spec['seed'],
                      control_w=None, n_sources=None, n_pairs=None, evaluated_sources=None, favorable_sources=None,
                      delta=None, lo=None, hi=None, draws=0, supported_draws=None, missing_crossings=None,
                      favorable_draws=None, k4_status=None)
        for mode in ('same_w', 'matched_panel_pq'):
            matched = mode == 'matched_panel_pq'
            for metric, unit in [('kl', 'raw_KL'), ('lsd', 'dB'), ('visqol', 'MOS-LQO')]:
                value = panel[mode][metric]
                row = dict(common, comparison=mode, metric=metric, unit=unit, status=value['status'],
                           control_w=scope_root[scope, mode]['control_w_' + metric], delta=value['delta'],
                           lo=value['conditional_lo' if matched else 'lo'], hi=value['conditional_hi' if matched else 'hi'],
                           n_sources=value['complete_grid_sources' if matched else 'n_sources'],
                           n_pairs=value['complete_grid_pairs' if matched else 'n_pairs'],
                           evaluated_sources=value['evaluated_sources'], favorable_sources=value['favorable_sources'])
                if matched:
                    published = matching.get((scope, metric), {})
                    row.update(draws=value.get('draws', 0), supported_draws=value.get('supported_draws'),
                               missing_crossings=value.get('missing_crossings'), favorable_draws=value.get('favorable_draws'),
                               match_minus_fixed=value.get('match_minus_fixed'),
                               match_minus_fixed_lo=value.get('match_minus_fixed_lo'),
                               match_minus_fixed_hi=value.get('match_minus_fixed_hi'),
                               k4_status=published.get('k4_status') if published.get('coverage') == 'FULL' else None)
                    if published.get('coverage') == 'PARTIAL':
                        output.append(released_spectral_subset(common, published))
                elif value['status'] == 'COMPLETE':
                    row['draws'] = spec['draws']
                output.append(row)

        row = dict(common, comparison='same_w', metric='fad_clap', unit='FAD-CLAP', control_w=spec['selected_w'],
                   status='NOT_RELEASED', k4_status=fad_k4.get(scope))
        row.update(paired_panel_fad(fad.get(scope), scope, spec))
        output.append(row)
    return output


def main_round2_quality(spec, files):
    start = monotonic()
    out = Path.cwd() / 'round2-quality'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        methods = load_source_statistics(root, spec, files)
        stage = root / 'results'
        stage.mkdir()
        tables = {}
        result = dict(status='COMPLETE_PAIRED_QUALITY_PROFILE', selected_w=spec['selected_w'],
                      freeze_commit=spec['freeze_commit'], target_release=spec['target_release'],
                      control_release=[spec['c3_commit'], spec['c3_output']], draws=spec['draws'], seed=spec['seed'])
        if 'fast_release' in spec:
            result['fast_release'] = spec['fast_release']
        draws, _, match, crossings = methods
        shared_visqol = []
        if not spec.get('off_only'):
            (root / 'joint_quality_v35.py').write_text(files['joint_quality_v35.py'])
            from joint_quality_v35 import joint_source_quality
        if 'off_arms' in spec:
            (root / 'quality_off_v35.py').write_text(files['quality_off_v35.py'])
            from quality_off_v35 import off_quality_tables
            activation, sources = off_quality_tables(spec, files, methods[0], read_source_scores, paired_panel_fad)
            tables.update({'off_quality.csv': activation, 'off_quality_sources.csv': sources})
            result['focus_off_quality'] = {r['system']: {k: r.get(k) for k in ('n_sources', 'visqol_up',
                                          'up_lower_pq', 'up_preserved_pq')} for r in activation if r['scope'] == 'FOCUS_union'}
        if spec.get('off_only'):
            result.update(status='COMPLETE_FROZEN_OFF_QUALITY', n_sources=32, n_pairs=224)
        elif not spec.get('xband_only'):
            shared_visqol.extend(joint_source_quality(spec, files, draws, match, crossings, read_source_scores))
            focus_joint = next(r for r in shared_visqol if r['scope'] == 'FOCUS_union')
            result['focus_joint_visqol'] = {k: focus_joint[k] for k in ('status', 'both_pq_draws', 'quality_draws',
                                                                        'wins_against_both', 'delta_visqol')}
            quality, songs = [], []
            for control, grid in spec['control_grids'].items():
                one = dict(spec, control=control, control_grid=grid, same_w_control=grid[spec['frozen_index']])
                panels, rows = compare_sources(one, files, *methods)
                quality.extend(quality_profile_rows(one, files, panels, rows))
                songs.extend(rows)
            tables.update({'panel_quality.csv': quality, 'paired_sources.csv': songs})
            focus = [r for r in quality if r['scope'] == 'FOCUS_union' and r['comparison'] == 'matched_panel_pq']
            result.update(n_sources=32, n_pairs=224, n_profile_rows=len(quality), n_source_rows=len(songs))
            for field, name in [('delta', 'focus_matched_quality'), ('match_minus_fixed', 'focus_quality_pq_adjustment')]:
                result[name] = {c: {r['metric']: r[field] for r in focus if r['control'] == c} for c in spec['control_grids']}
        if 'xband_members' in spec:
            result['xband_control_release'] = spec['xband_control_release']
            result['panel_source_available'] = spec['panel_source_available']
            script_dir = root / 'scripts/lanes/c2'
            script_dir.mkdir(parents=True)
            for name, body in files.items():
                if name.startswith('scripts/lanes/c2/'):
                    (root / name).write_text(body)
            sys.path.insert(0, str(script_dir))
            from xband_quality_v35 import xband_quality_tables
            components, joint, shared_band = xband_quality_tables(spec, files, draws, match, crossings, read_source_scores)
            shared_visqol.append(shared_band)
            tables.update({'xband_quality.csv': components, 'xband_joint.csv': joint})
            result['focus_xband_kl'] = {r['control']: r.get('xband_contribution') for r in components
                                      if (r['scope'], r['metric'], r['comparison']) == ('FOCUS_union', 'kl', 'matched_pq')}
            if spec.get('xband_only'):
                result.update(status='COMPLETE_XBAND_QUALITY_PROFILE')
                if spec['panel_source_available']:
                    result.update(n_sources=28, n_pairs=140)
                else:
                    result.update(n_sources=shared_band['n_sources'], n_pairs=shared_band['n_pairs'])
        if shared_visqol:
            tables['joint_visqol.csv'] = shared_visqol
        for name, table in tables.items():
            with (stage / name).open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(key for row in table for key in row)))
                writer.writeheader()
                writer.writerows(table)
        result['wall_s'] = monotonic() - start
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)
