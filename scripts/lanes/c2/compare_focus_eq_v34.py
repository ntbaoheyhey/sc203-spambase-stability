"""Compare the two IAD sweeps with fixed DeepAFx-ST on the locked xband and dark masks."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import mean_crossings
from xband_source_sensitivity import ARMS, COSINE, FAMILIES, ROOT, SCORES, STRENGTHS, read_panel


EQ_ARM = 'DEEPAFX_ST_EQ'
EQ_SCORES = Path('outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_sources.csv')
DARK_TABLES = Path('outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1')


def eq_by_source(path, sources, counts, metrics):
    source_index = {sid: i for i, sid in enumerate(sources)}
    values = np.full((len(sources), len(metrics)), np.nan)
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if (row['scope'], row['arm'], row['reference']) != ('xband', EQ_ARM, 'absolute'):
                continue
            metric = row['metric']
            if metric not in metrics:
                continue
            sid = row['source_id']
            if sid not in source_index or int(row['n_variants']) != counts[sid]:
                raise ValueError(f'EQ and IAD cover different xband variants for {sid}')
            key = source_index[sid], metrics.index(metric)
            value = float(row['value'])
            if not np.isnan(values[key]) or not np.isfinite(value):
                raise ValueError(f'Invalid or duplicate EQ score for {sid}, {metric}')
            values[key] = value
    if not np.isfinite(values).all():
        raise ValueError('Missing a paired EQ source or metric on locked xband')
    return values


def analyze(matrix, eq, sources, counts, metrics, indices, seed, crossing_fractions):
    # read_panel supplies the five E3 strengths, five IAD-S strengths, then S.
    iad = matrix[:, :-1]
    delta = iad - eq[:, None, :]
    delta_ci = np.quantile(delta[indices].mean(axis=1), [.025, .975], axis=0)
    common = dict(scope='locked_single_xband', n_sources=len(sources), n_pairs=sum(counts.values()),
                  reference=EQ_ARM, draws=len(indices), seed=seed)
    points = []
    for j, arm in enumerate(ARMS[:-1]):
        for k, metric in enumerate(metrics):
            gaps = delta[:, j, k]
            points.append(dict(**common, arm=arm, w=STRENGTHS[j % len(STRENGTHS)] / 1000, metric=metric,
                               higher_is_better=metric != COSINE, candidate_mean=iad[:, j, k].mean(),
                               eq_mean=eq[:, k].mean(), delta=gaps.mean(), lo=delta_ci[0, j, k], hi=delta_ci[1, j, k],
                               lower_sources=int((gaps < 0).sum()), tied_sources=int((gaps == 0).sum()),
                               higher_sources=int((gaps > 0).sum())))

    pq = np.column_stack((eq[:, 0], iad[:, :, 0]))
    means = np.concatenate((pq.mean(axis=0, keepdims=True), pq[indices].mean(axis=1)))
    target = means[:, 0]
    support = []
    for family, curve in zip(FAMILIES, np.split(means[:, 1:], len(FAMILIES), axis=1)):
        lower = curve.min(axis=1) - target
        upper = curve.max(axis=1) - target
        below, above = lower > 0, upper < 0
        supported = ~(below | above)
        hits = mean_crossings(np.array(STRENGTHS) / 1000, curve[0], target[0], crossing_fractions=crossing_fractions)
        if bool(hits) != supported[0]:
            raise ValueError('Mean root and sweep range disagree on EQ target support')
        lo, hi = np.quantile(lower[1:], [.025, .975])
        support.append(dict(**common, family=family, target_eq_pq=target[0], min_sweep_pq=curve[0].min(),
                            max_sweep_pq=curve[0].max(), min_sweep_minus_eq=lower[0], min_gap_lo=lo, min_gap_hi=hi,
                            mean_w_intervals=json.dumps(hits), point_supported=bool(hits),
                            supported_draws=int(supported[1:].sum()), below_sweep=int(below[1:].sum()),
                            above_sweep=int(above[1:].sum())))
    return points, support


def dark_mean_contrasts(tables, eq_summary):
    """The difference of two full-mask means relative to S identifies the dark point contrast."""
    metrics = ('pq', 'mel_ssim', 'mmsnr', 'attr.dark.abs_error_after')
    with eq_summary.open(newline='') as stream:
        eq_rows = [r for r in csv.DictReader(stream) if (r['scope'], r['arm'], r['reference']) == ('dark', EQ_ARM, 'S')
                   and r['metric'] in metrics]
    controls = {r['metric']: r for r in eq_rows}
    if len(eq_rows) != len(metrics) or set(controls) != set(metrics):
        raise ValueError('Missing or duplicate dark EQ contrast against S')

    points = {}
    for filename, estimate in [('e3_paired.csv', 'mean_delta'), ('e3_type_errors.csv', 'delta_error')]:
        with (tables / filename).open(newline='') as stream:
            for r in csv.DictReader(stream):
                arm, metric = r['arm'], r['metric']
                if (r['scope'], r['label'], r['reference']) != ('locked_single', 'dark', 'S'):
                    continue
                if arm not in ARMS[:-1] or metric not in metrics:
                    continue
                eq = controls[metric]
                coverage = int(r['n_sources']), int(r['n_pairs'])
                for row in (r, eq):
                    target = int(row['target_sources']), int(row['target_pairs'])
                    if (int(row['n_sources']), int(row['n_pairs'])) != target or target != coverage:
                        raise ValueError('Dark contrasts require complete scores on the same locked mask')
                if (arm, metric) in points:
                    raise ValueError(f'Duplicate dark contrast for {arm}, {metric}')
                center, lo, hi = (float(r[k]) for k in (estimate, 'lo', 'hi'))
                eq_center, eq_lo, eq_hi = (float(eq[k]) for k in ('mean', 'lo', 'hi'))
                if not np.isfinite([center, lo, hi, eq_center, eq_lo, eq_hi]).all():
                    raise ValueError(f'Nonfinite dark contrast for {arm}, {metric}')
                points[arm, metric] = dict(scope='locked_single_dark', n_sources=coverage[0], n_pairs=coverage[1],
                                           arm=arm, w=int(arm.rsplit('w', 1)[1]) / 1000, metric=metric,
                                           reference=EQ_ARM, candidate_minus_eq=center - eq_center,
                                           candidate_minus_s=center, candidate_s_lo=lo, candidate_s_hi=hi,
                                           eq_minus_s=eq_center, eq_s_lo=eq_lo, eq_s_hi=eq_hi)
    if len(points) != (len(ARMS) - 1) * len(metrics):
        raise ValueError('Incomplete dark IAD contrasts against S')
    return [points[arm, metric] for arm in ARMS[:-1] for metric in metrics]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='C3 checkout with published tables and numerical helpers')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix
    from matched_power_v34 import METRICS, crossing_fractions

    metrics = (*METRICS, COSINE)
    matrix, sources, counts = read_panel(args.c3_root / SCORES, paired_matrix, metrics)
    eq = eq_by_source(args.c3_root / EQ_SCORES, sources, counts, metrics)
    points, support = analyze(matrix, eq, sources, counts, metrics, draws(len(sources)), SEED, crossing_fractions)
    dark = dark_mean_contrasts(args.c3_root / DARK_TABLES, (args.c3_root / EQ_SCORES).with_name('focus_eq_summary.csv'))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in [('xband_paired.csv', points), ('xband_pq_support.csv', support), ('dark_mean_contrasts.csv', dark)]:
        with (args.output_dir / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    main()
