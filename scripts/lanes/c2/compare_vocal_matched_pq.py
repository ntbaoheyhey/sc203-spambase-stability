"""Compare decoder stem recovery on common DEV_FIT vocal sources at matched whole-mix PQ."""
import argparse
import csv
import json
import sys
from itertools import product
from math import comb
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import ROOT, STRENGTHS, mean_crossings
from blend_grid_v34 import blend_grid
from compare_condition_pq_v34 import FAMILIES
from compare_pq_controls_v34 import ordered_bootstrap_batches
from compare_vocal_operating_points import E3, MODELS, REQUEST, measured_panel


def best_stem_distances(target, curve, fractions):
    """Minimize distance for each separator over every matched point and flat interval."""
    best = np.full((len(target), len(MODELS)), np.inf)
    for j, lo, hi in fractions(target, curve):
        inside = np.isfinite(lo)
        left, right = curve[inside, j, 1:], curve[inside, j + 1, 1:]
        a, b = lo[inside, None], hi[inside, None]
        ends = np.minimum((1 - a) * left + a * right, (1 - b) * left + b * right)
        best[inside] = np.minimum(best[inside], ends)
    best[~np.isfinite(best)] = np.nan
    return best


def distance_gains(means, target_index, curves, fractions, fixed_control=None):
    target = means[:, target_index]
    gains = {name: best_stem_distances(target, means[:, columns], fractions) - target[:, 1:]
             for name, (columns, _) in curves.items()}
    if len(curves) > 1:
        # Requiring every control propagates a missing crossing as NaN.
        gains['joint'] = np.minimum.reduce(list(gains.values()))
    if fixed_control is not None:
        gains['same_w'] = means[:, fixed_control, 1:] - target[:, 1:]
    return gains


def exact_counts(sample, target_columns, curves, fractions, fixed_controls=None):
    n = len(sample)
    fixed_controls = fixed_controls or {}
    totals, compositions = {}, {}
    for indices in ordered_bootstrap_batches(n):
        means = sample[indices].mean(axis=1)
        sorted_indices = np.sort(indices, axis=1)
        for i in target_columns:
            for name, gain in distance_gains(means, i, curves, fractions, fixed_controls.get(i)).items():
                valid = np.isfinite(gain).all(axis=1)
                counts = totals.setdefault((i, name), [0, 0])
                counts[0] += int(valid.sum())
                counts[1] += int((valid & (gain > 0).all(axis=1)).sum())
                compositions.setdefault((i, name), set()).update(map(tuple, sorted_indices[valid]))
    return {key: (*counts, len(compositions[key])) for key, counts in totals.items()}


def summarize(panel, arms, curves, indices, seed, fractions, exact=False, target_arms=E3):
    sources, pairs, target_n, target_pairs, (distances, floors, pq) = panel
    sample = np.concatenate((pq[:, :, None], distances.transpose(0, 2, 1)), axis=2)

    def means(x):
        point = x.mean(axis=0, keepdims=True)
        return np.concatenate((point, x[indices].mean(axis=1))) if len(indices) else point

    values = means(sample)
    s_index = arms.index('S')
    excess = means(distances[:, :, s_index] - floors)
    target_columns = [arms.index(arm) for arm in target_arms]
    names = tuple(curves)
    fixed_controls = {}
    if len(names) == 1 and names[0] in ('H-C1', 'H-C2', 'E3'):
        columns, coordinates = curves[names[0]]
        by_strength = dict(zip(coordinates, columns))
        for arm, column in zip(target_arms, target_columns):
            strength = int(arm.rsplit('_w', 1)[1]) / 1000
            fixed_controls[column] = by_strength[strength]
    counts = exact_counts(sample, target_columns, curves, fractions, fixed_controls) if exact else {}
    grid = {name: dict(zip((arms[j] for j in columns), map(float, coordinates)))
            for name, (columns, coordinates) in curves.items()}
    rows = []
    for arm, i in zip(target_arms, target_columns):
        w = int(arm.rsplit('_w', 1)[1])
        gains = distance_gains(values, i, curves, fractions, fixed_controls.get(i))
        hits = {}
        bounds = {}
        for name, (columns, coords) in curves.items():
            curve_pq = values[0, columns, 0]
            hits[name] = mean_crossings(coords, curve_pq, values[0, i, 0], crossing_fractions=fractions)
            bounds[name] = [float(curve_pq.min()), float(curve_pq.max())]
            if bool(hits[name]) != np.isfinite(gains[name][0]).all():
                raise ValueError(f'Inconsistent mean support for {name}')
        support = np.column_stack([np.isfinite(gains[name][1:]).all(axis=1) for name in names])
        labels = dict(zip(('first_control', 'second_control', 'third_control'), names))
        coverage = {}
        if len(names) == 2:
            first, second = support.T
            coverage = dict(draws_both=int((first & second).sum()), draws_first_only=int((first & ~second).sum()),
                            draws_second_only=int((~first & second).sum()), draws_neither=int((~first & ~second).sum()))
        elif len(names) == 3:
            counts_by_pattern = {''.join(map(str, bits)): int(np.all(support == bits, axis=1).sum())
                                 for bits in product((0, 1), repeat=len(names))}
            coverage = dict(draws_all=int(support.all(axis=1).sum()), support_patterns=json.dumps(counts_by_pattern))
        operating_point = (dict(e3_w=w / 1000) if arm in E3 else
                           dict(target_family=target_arms[0].rsplit('_w', 1)[0], target_w=w / 1000))
        common = dict(n_sources=len(sources), n_pairs=pairs, target_sources=target_n, target_pairs=target_pairs,
                      **labels, **operating_point, target_mix_pq=values[0, i, 0],
                      control_grid=json.dumps(grid), pq_ranges=json.dumps(bounds), mean_crossing_intervals=json.dumps(hits),
                      **coverage,
                      draws=len(indices), seed=seed if len(indices) else None, source_ids=' '.join(sources))
        for name, gain in gains.items():
            point = bool(np.isfinite(gain[0]).all())
            valid = np.isfinite(gain[1:]).all(axis=1)
            ordered, positive, compositions = counts.get((i, name), (None, None, None))
            for m, model in enumerate(MODELS):
                distances_boot = gain[1:, m][valid]
                den = excess[1:, m][valid]
                bad = int((excess[1:, m] <= 0).sum())
                ratio_point = point and excess[0, m] > 0
                dlo, dhi = np.quantile(distances_boot, [.025, .975]) if len(distances_boot) else (None, None)
                ratio_draws_ok = len(den) > 0 and not bad and excess[0, m] > 0
                rlo, rhi = np.quantile(distances_boot / den, [.025, .975]) if ratio_draws_ok else (None, None)
                full = point and len(valid) > 0 and valid.all()
                row = dict(**common, model=model, reference=name, point_supported=point,
                    e3_distance=values[0, i, m + 1], s_distance=values[0, s_index, m + 1],
                    mean_floor=floors[:, m].mean(),
                    matched_control_distance=values[0, i, m + 1] + gain[0, m] if point else None,
                    denominator=excess[0, m], distance_gain=gain[0, m] if point else None, lo_distance=dlo if full else None,
                    hi_distance=dhi if full else None, conditional_lo_distance=dlo, conditional_hi_distance=dhi,
                    recovery_gain=gain[0, m] / excess[0, m] if ratio_point else None,
                    lo_recovery=rlo if full and ratio_point else None, hi_recovery=rhi if full and ratio_point else None,
                    conditional_lo_recovery=rlo, conditional_hi_recovery=rhi, undefined_den_draws=bad,
                    undefined_den_on_supported_draws=int((den <= 0).sum()),
                    supported_draws=int(valid.sum()), missing_draws=int((~valid).sum()),
                    all_three_closer_draws=int((valid & (gain[1:] > 0).all(axis=1)).sum()),
                    exact_ordered_draws=len(sources) ** len(sources) if exact else None,
                    exact_supported=ordered, exact_all_three_closer=positive,
                    exact_total_compositions=comb(2 * len(sources) - 1, len(sources)) if exact else None,
                    exact_supported_compositions=compositions)
                if len(names) == 1:
                    row['reference'] = names[0]
                    row['comparison'] = 'same_w' if name == 'same_w' else 'matched_pq'
                    row['target_distance'] = row.pop('e3_distance')
                    row['control_distance'] = row.pop('matched_control_distance')
                    row['control_mix_pq'] = values[0, i, 0] if point else None
                    if name == 'same_w':
                        row['control_mix_pq'] = values[0, fixed_controls[i], 0]
                        row['mean_crossing_intervals'] = None
                rows.append(row)
    return rows


def round2_grids(request):
    from request_devfit32 import round2_comparisons

    expected = round2_comparisons(request['candidate_arms'])
    declared = request.get('requested_comparisons', {}).get('round2_ablation', {})
    if (request['split'] != 'DEV_FIT' or request['gate_eligible'] or request['n_pairs'] != 224 or not expected
            or any(declared.get(k) != expected[k] for k in ('target_grid', 'controls'))):
        raise ValueError('Expected the planned full and ablation grids from a C2 DEV_FIT32 request')
    controls = dict(declared['controls'])
    reference = request['requested_comparisons'].get('reference', {}).get('per_strength', {})
    reference_grid = [reference.get(arm) for arm in request['candidate_arms']]
    if tuple(reference_grid) == E3:
        controls['E3'] = reference_grid
    return declared['target_grid'], controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--distances', type=Path, nargs='+', required=True, help='C3 measured vocal distances JSONL')
    parser.add_argument('--source-scores', type=Path, required=True, help='C3 source_arm_metric.csv for whole-mix PQ')
    parser.add_argument('--controls', nargs='+', required=True, choices=(*FAMILIES, 'blend', 'H-C1', 'H-C2', 'E3'))
    parser.add_argument('--round2-request', type=Path, help='Use the full target and registered decoder grids from a C2 DEV_FIT32 request')
    parser.add_argument('--target-w', type=float, choices=[w / 1000 for w in STRENGTHS],
                        help='Use this target strength with the measured control grid')
    parser.add_argument('--blend-request', type=Path, help='C4 request with coordinates for a refined blend grid')
    parser.add_argument('--exact-support', action='store_true', help='Also enumerate ordered resamples of a small cohort')
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    args = parser.parse_args()
    if len(args.controls) > 3 or len(set(args.controls)) != len(args.controls):
        parser.error('Choose one to three distinct control curves')
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from matched_power_v34 import crossing_fractions

    target_arms = E3
    decoder_grids = {name: [f'{family}_w{w:04d}' for w in STRENGTHS] for name, family in FAMILIES.items()}
    if args.round2_request:
        target_arms, decoder_grids = round2_grids(json.loads(args.round2_request.read_text()))
    if any(name != 'blend' and name not in decoder_grids for name in args.controls):
        parser.error('The control curves must belong to the requested design round')
    if args.target_w is not None:
        target_arms = [arm for arm in target_arms if int(arm.rsplit('_w', 1)[1]) == round(args.target_w * 1000)]
    arms = ['S', *target_arms]
    curves = {}
    for name in args.controls:
        if name == 'blend':
            selected, coordinates = blend_grid(args.blend_request)
        else:
            selected = decoder_grids[name]
            coordinates = np.array(STRENGTHS) / 1000
        arms.extend(a for a in selected if a not in arms)
        curves[name] = ([arms.index(a) for a in selected], coordinates)
    panel = measured_panel([(path, set(arms)) for path in args.distances], args.source_scores, arms,
                           request_path=args.round2_request or REQUEST)
    n = len(panel[0])
    rows = summarize(panel, arms, curves, draws(n) if n > 1 else [], SEED, crossing_fractions,
                     args.exact_support, target_arms)
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
