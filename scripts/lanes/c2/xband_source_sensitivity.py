"""Pair E3 and IAD-S at matched PQ on the locked single-error xband panel."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
REQUEST = ROOT / 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'
SCORES = Path('outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv')
STRENGTHS = (0, 250, 500, 750, 1000)
FAMILIES = ('IAD_SONIC', 'IAD_S_SONIC')
ARMS = [f'{family}_w{w:04d}' for family in FAMILIES for w in STRENGTHS] + ['S']
COSINE = 'attr.xband.cosine_abs_error_after'


def read_panel(path, paired_matrix, metrics, *, arms=None):
    # A combined export can include additional ablations. The original export has an exact arm contract.
    selected_arms = ARMS if arms is None else arms
    request = json.loads(REQUEST.read_text())
    members = {r['row_id']: r for r in request['items']
               if r['split'] == 'DEV_FIT' and r['types'] == ['xband'] and not r['hidden_clipping'][0]}
    counts = Counter(r['source_id'] for r in members.values())
    scores = {}
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            key, arm = row['row_id'], row['arm']
            if arms is not None and arm not in selected_arms:
                continue
            if (key not in members or row['source_id'] != members[key]['source_id']
                    or arm not in selected_arms or (key, arm) in scores):
                raise ValueError(f'Unpaired or duplicate xband score for {key}, {arm}')
            values = {name: float(row[name]) for name in metrics}
            if not all(np.isfinite(value) for value in values.values()):
                raise ValueError(f'Nonfinite xband score for {key}, {arm}')
            scores[key, arm] = values
    if len(scores) != len(members) * len(selected_arms) or len(counts) < 3:
        raise ValueError('Incomplete xband grid or too few sources for leave-one-source-out SD')
    matrix, sources = paired_matrix(members, scores, members, selected_arms, metrics, return_sources=True)
    return matrix, sources, counts


def summarize(matrix, sources, counts, indices, seed, match, fidelity_metrics):
    n = len(sources)
    pairs = sum(counts.values())
    num_draws = len(indices)
    # The source matrix already averages eligible variants within each recording.
    full = matrix.mean(axis=0, keepdims=True)
    bootstrap = matrix[indices].mean(axis=1)
    omitted = np.stack([np.delete(matrix, j, axis=0).mean(axis=0) for j in range(n)])
    means = np.concatenate((full, bootstrap, omitted))
    depth = len(STRENGTHS)
    control = means[:, depth:2 * depth, :3]
    matched, influence = [], []
    for i, strength in enumerate(STRENGTHS):
        target = means[:, i, :3]
        gaps = match(target, control)
        point, draws, leave_out = gaps[0], gaps[1:num_draws + 1], gaps[num_draws + 1:]
        valid = np.isfinite(draws).all(axis=1)
        supported = int(valid.sum())
        has_point = bool(np.isfinite(point).all())
        for k, metric in enumerate(fidelity_metrics):
            lo, hi = np.quantile(draws[valid, k], [.025, .975]) if supported else (None, None)
            full_ci = has_point and supported == num_draws
            matched.append(dict(w=strength / 1000, metric=metric, n_sources=n, n_pairs=pairs,
                                target_pq=target[0, 0], iads_min_pq=control[0, :, 0].min(),
                                iads_max_pq=control[0, :, 0].max(), point_supported=has_point,
                                delta=point[k] if has_point else None, lo=lo if full_ci else None,
                                hi=hi if full_ci else None, conditional_lo=lo, conditional_hi=hi,
                                supported_draws=supported, missing_draws=num_draws - supported,
                                draws=num_draws, seed=seed))

        versus_s = matrix[:, i, 3] - matrix[:, -1, 3]
        versus_iads = matrix[:, i, 3] - matrix[:, depth + i, 3]
        for j, source in enumerate(sources):
            retained = np.delete(versus_s, j)
            crossing = bool(np.isfinite(leave_out[j]).all())
            influence.append(dict(w=strength / 1000, omitted_source=source,
                                  omitted_pairs=counts[source], retained_sources=n - 1,
                                  retained_pairs=pairs - counts[source],
                                  source_cosine_e3_minus_s=versus_s[j],
                                  source_cosine_e3_minus_iads=versus_iads[j],
                                  retained_mean_cosine_e3_minus_s=retained.mean(),
                                  retained_sd_cosine_e3_minus_s=retained.std(ddof=1),
                                  retained_mean_cosine_e3_minus_iads=np.delete(versus_iads, j).mean(),
                                  retained_target_pq=omitted[j, i, 0], point_supported=crossing,
                                  delta_mel_ssim=leave_out[j, 0] if crossing else None,
                                  delta_mmsnr_db=leave_out[j, 1] if crossing else None))
    return matched, influence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c3-root', type=Path, default=ROOT, help='Checkout containing C3 scoring code and outputs')
    parser.add_argument('--scores', type=Path, help='C3 locked_single_xband_variants.csv')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws
    from e0_focus_v34 import paired_matrix
    from matched_power_v34 import METRICS, matched_fidelity

    matrix, sources, counts = read_panel(args.scores or args.c3_root / SCORES, paired_matrix, (*METRICS, COSINE))
    matched, influence = summarize(matrix, sources, counts, draws(len(sources)), SEED, matched_fidelity, METRICS[1:])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in [('matched_pq.csv', matched), ('leave_one_source_out.csv', influence)]:
        with (args.output_dir / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    main()
