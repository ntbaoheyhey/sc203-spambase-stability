"""Count songs that improve on stem and mixture endpoints under the same panel comparison."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
from time import monotonic

import numpy as np


MODELS = ('htdemucs', 'scnet_small', 'melband_kj')
METRICS = ('mel_ssim', 'mmsnr', *MODELS)
OUTCOMES = ('both_mix', 'all_stems', 'all_five')


def source_scores(spec, files):
    sources = sorted(spec['members'])
    arms = [spec['selected_arm'], *(a for grid in spec['control_grids'].values() for a in grid)]
    source_index = {s: i for i, s in enumerate(sources)}
    arm_index = {a: i for i, a in enumerate(arms)}
    columns = ('pq', *METRICS)
    scores = np.full((len(sources), len(arms), len(columns)), np.nan)

    def put(row, metric, value):
        cell = source_index[row['source_id']], arm_index[row['arm']], columns.index(metric)
        if np.isfinite(scores[cell]) or not np.isfinite(value):
            raise ValueError(f'Duplicate or nonfinite {metric} for {row["source_id"]}, {row["arm"]}')
        scores[cell] = value

    for row in csv.DictReader(io.StringIO(files['mix.csv'])):
        sid, arm, metric = row['source_id'], row['arm'], row['metric']
        if row['scope'] != 'vocal_panel' or arm not in arm_index or metric not in columns[:3]:
            continue
        n = spec['members'][sid]
        if row['complete'] != 'True' or not int(row['n_eligible']) == int(row['n_variants']) == n:
            raise ValueError(f'Incomplete mixture score for {sid}, {arm}')
        put(row, metric, float(row['value']))
    for name, wanted in [('full.csv', {arms[0]}), ('ablations.csv', set(arms[1:]))]:
        for row in csv.DictReader(io.StringIO(files[name])):
            sid, arm, model = row['source_id'], row['arm'], row['model']
            if arm not in wanted or model not in MODELS:
                continue
            if not int(row['n_scored']) == int(row['n_variants']) == spec['members'][sid]:
                raise ValueError(f'Incomplete stem score for {sid}, {arm}, {model}')
            # Give all five outcomes the same direction: a positive difference favors the full system.
            put(row, model, -float(row['d_arm']))
    if not np.isfinite(scores).all():
        raise ValueError('Expected complete mixture and three-separator grids on the registered vocal songs')
    return sources, arms, scores


def matched_gains(target, curve, target_means, curve_means, strengths, crossings):
    """Select the strongest control per metric at panel PQ, then apply its w to each song."""
    shape = (len(target_means), target.shape[-1] - 1)
    best = np.full(shape, -np.inf)
    segment = np.zeros(shape, dtype=int)
    fraction = np.full(shape, np.nan)
    for j, lo, hi in crossings(target_means, curve_means):
        left, right = curve_means[:, j, 1:], curve_means[:, j + 1, 1:]
        # Traversal is in increasing w. Strict ties keep the lowest maximizing w.
        for f in (lo, hi):
            candidate = (1 - f[:, None]) * left + f[:, None] * right
            better = candidate > best
            best = np.where(better, candidate, best)
            segment = np.where(better, j, segment)
            fraction = np.where(better, f[:, None], fraction)
    gains = []
    for k in range(shape[1]):
        j, f = segment[:, k], fraction[:, k, None]
        control = (1 - f) * curve[:, j, k + 1].T + f * curve[:, j + 1, k + 1].T
        gains.append(target[:, k + 1] - control)
    w = (1 - fraction) * strengths[segment] + fraction * strengths[segment + 1]
    return np.stack(gains, axis=-1), w


def signs(gains):
    mixture = (gains[:, :, :2] > 0).all(axis=2)
    stems = (gains[:, :, 2:] > 0).all(axis=2)
    return np.stack((mixture, stems, mixture & stems), axis=-1)


def analyze(sources, arms, scores, spec, resamples, crossings):
    indices = np.vstack((np.arange(len(sources)), resamples))
    controls = {name: [arms.index(arm) for arm in grid] for name, grid in spec['control_grids'].items()}
    target = scores[:, arms.index(spec['selected_arm'])]
    count_samples, source_rows = {}, []
    for start in range(0, len(indices), 256):
        batch = indices[start:start + 256]
        # Counts retain repeated songs in a source-bootstrap draw and use each song once at the observed point.
        counts = (batch[:, :, None] == np.arange(len(sources))).sum(axis=1)
        means = np.einsum('bs,sak->bak', counts, scores) / len(sources)
        comparisons = {'same_w': {}, 'matched_pq': {}}
        positions = {}
        for name, columns in controls.items():
            grid = np.array([int(arms[i].rsplit('_w', 1)[1]) / 1000 for i in columns])
            fixed, = np.flatnonzero(grid == spec['selected_w'])
            single = target[:, 1:] - scores[:, columns[fixed], 1:]
            comparisons['same_w'][name] = np.broadcast_to(single, (len(batch), *single.shape))
            comparisons['matched_pq'][name], positions[name] = matched_gains(
                target, scores[:, columns], means[:, arms.index(spec['selected_arm'])], means[:, columns], grid, crossings)
        for mode, pairs in comparisons.items():
            pairs['both'] = np.minimum.reduce(list(pairs.values()))
            for name, gains in pairs.items():
                valid = np.isfinite(gains).all(axis=(1, 2))
                flags = signs(gains)
                totals = np.einsum('bs,bsk->bk', counts, flags)
                count_samples.setdefault((name, mode), []).append(np.where(valid[:, None], totals, np.nan))
                if start != 0 or name == 'both':
                    continue
                weights = positions[name][0] if mode == 'matched_pq' else np.full(len(METRICS), spec['selected_w'])
                for i, sid in enumerate(sources):
                    row = dict(source_id=sid, n_variants=spec['members'][sid], control=name, comparison=mode,
                               point_supported=bool(valid[0]), target_w=spec['selected_w'], target_panel_pq=target[:, 0].mean())
                    for k, metric in enumerate(METRICS):
                        row['control_w_' + metric] = weights[k] if valid[0] else None
                        row['gain_' + metric] = gains[0, i, k] if valid[0] else None
                    row.update({outcome: bool(flags[0, i, j]) if valid[0] else None for j, outcome in enumerate(OUTCOMES)})
                    source_rows.append(row)
    summaries = []
    for (name, mode), batches in count_samples.items():
        totals = np.concatenate(batches)
        point, draws = totals[0], totals[1:]
        valid = np.isfinite(draws).all(axis=1)
        for j, outcome in enumerate(OUTCOMES):
            lo, hi = np.quantile(draws[valid, j] / len(sources), [.025, .975]) if valid.any() else (None, None)
            observed = int(point[j]) if np.isfinite(point[j]) else None
            summaries.append(dict(control=name, comparison=mode, outcome=outcome, n_sources=len(sources),
                                  n_pairs=sum(spec['members'].values()), observed_sources=observed,
                                  fraction=observed / len(sources) if observed is not None else None,
                                  conditional_lo=lo, conditional_hi=hi, draws=len(draws), seed=spec['seed'],
                                  supported_draws=int(valid.sum()), missing_draws=int((~valid).sum())))
    return summaries, source_rows


def main_vocal_mix_sources(spec, files):
    started = monotonic()
    output = Path.cwd() / 'vocal-mix-sources'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        for filename in ('matched_power_v34.py', 'e0_focus_v34.py', 'devfit32_tables_v34.py'):
            (root / filename).write_text(files[filename])
        sys.path.insert(0, str(root))
        from devfit32_tables_v34 import DRAWS, SEED, draws, write_csv
        from matched_power_v34 import crossing_fractions

        if (DRAWS, SEED) != (spec['draws'], spec['seed']):
            raise ValueError('Source draws differ from the frozen comparison')
        sources, arms, scores = source_scores(spec, files)
        summaries, rows = analyze(sources, arms, scores, spec, draws(len(sources)), crossing_fractions)
        stage = root / 'results'
        stage.mkdir()
        write_csv(stage / 'source_counts.csv', summaries)
        write_csv(stage / 'paired_songs.csv', rows)
        result = dict(status='COMPLETE_VOCAL_MIX_SOURCES', n_sources=len(sources), n_pairs=sum(spec['members'].values()),
                      selected_w=spec['selected_w'], target_panel_pq=float(scores[:, 0, 0].mean()),
                      all_five_sources={mode: {r['control']: r['observed_sources'] for r in summaries
                                              if r['comparison'] == mode and r['outcome'] == 'all_five'}
                                        for mode in ('same_w', 'matched_pq')}, draws=DRAWS, seed=SEED,
                      freeze_commit=spec['freeze_commit'], mixture_release=spec['mixture_release'],
                      vocal_release=spec['vocal_release'], wall_s=monotonic() - started)
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(output)
