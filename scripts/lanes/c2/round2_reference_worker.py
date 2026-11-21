"""Compare the frozen prompt-vocal operating point with round-one E3 on the same sources."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile

import numpy as np


PANEL_SIZES = {'DEV_FIT32': (32, 224), 'FOCUS_union': (28, 140), 'vocal_panel': (17, 119)}
CORE_METRICS = ('pq', 'mel_ssim', 'mmsnr')
DIRECT_METRICS = (*CORE_METRICS, 'lsd', 'kl', 'visqol')


def read_source_scores(body, arms):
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
        if (len(panel), sum(panel.values())) != PANEL_SIZES[scope]:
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
        means = np.concatenate([matrix.mean(axis=0, keepdims=True), matrix[draws(len(ids))].mean(axis=1)])
        candidate, curve = means[:, 0], means[:, 1:]
        gaps = match(candidate, curve)
        keep = np.isfinite(gaps[1:]).all(axis=1)
        supported = gaps[1:][keep]
        strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
        roots = []
        for k, lower, upper in crossings(candidate[:1], curve[:1]):
            if np.isfinite(lower[0]):
                left, width = strengths[k], strengths[k + 1] - strengths[k]
                start, end = left + width * lower[0], left + width * upper[0]
                if roots and start == roots[-1][1]:
                    roots[-1][1] = end
                else:
                    roots.append([start, end])
        matched = dict(target_pq=candidate[0, 0], mean_crossings_e3_w=roots, draws=len(keep),
                       supported_draws=int(keep.sum()), missing_crossings=int((~keep).sum()),
                       joint_fidelity_wins=int(np.all(supported > 0, axis=1).sum()))
        for k, metric in enumerate(CORE_METRICS[1:]):
            lo, hi = np.quantile(supported[:, k], [.025, .975]) if len(supported) else (None, None)
            matched[metric] = dict(delta=gaps[0, k] if np.isfinite(gaps[0, k]) else None,
                                   conditional_lo=lo, conditional_hi=hi)
        result[scope] = dict(n_sources=len(ids), n_pairs=sum(count.values()), direct=direct, matched_e3=matched)
    return result


def main_round2_reference(spec, files):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        root = Path(tmp)
        for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
            (root / name).write_text(files[name])
        sys.path.insert(0, str(root))
        from devfit32_tables_v34 import DRAWS, SEED, draws, stats
        from matched_power_v34 import crossing_fractions, matched_fidelity
        if (DRAWS, SEED) != (spec['draws'], spec['seed']):
            raise ValueError('C3 source draws differ from the frozen selection')
        panels = compare_points(spec, files['round_two_source_arm_metric.csv'], draws, stats,
                                matched_fidelity, crossing_fractions)
    focus = panels['FOCUS_union']['direct']['frozen_e3']['metrics']
    result = dict(status='COMPLETE_ROUND2_E3_REFERENCE', selected_w=spec['selected_w'],
                  selected_arm=spec['selected_arm'], freeze_commit=spec['freeze_commit'],
                  c3_commit=spec['c3_commit'], c3_output=spec['c3_output'], e3_grid=spec['e3_grid'],
                  draws=DRAWS, seed=SEED,
                  n_sources=32, n_pairs=224, panels=panels,
                  focus_minus_frozen_e3={k: focus[k]['delta'] for k in CORE_METRICS})
    out = Path('round2-e3-reference')
    out.mkdir(exist_ok=True)
    temp = out / 'result.json.tmp'
    temp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    temp.replace(out / 'result.json')
