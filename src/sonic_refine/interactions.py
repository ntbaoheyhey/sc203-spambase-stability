"""Exploratory pairwise partial-dependence variance, not exact tree fANOVA.

Integrate a surrogate over a fixed product grid: uniform categorical levels and
six log-space mid-quantiles for numeric parameters. A common Monte Carlo sample
marginalizes all other variables. Double centering removes the two main effects.
Bootstrap trials (not songs) to assess ranking sensitivity. The approximation
and its uncertainty must never be interpreted as causal parameter effects.
"""

from itertools import combinations, product
import numpy as np


def encode(params, categories, logs):
    return np.asarray(
        [
            [float(row[k] == v) for k, values in categories.items() for v in values]
            + [float(np.log(row[k])) for k in logs]
            for row in params
        ]
    )


def interaction_design(
    categories, logs, background_size=64, numeric_levels=6, seed=5203
):
    grids = {k: list(v) for k, v in categories.items()}
    grids.update(
        {
            k: np.exp(
                np.log(lo)
                + (np.arange(numeric_levels) + 0.5) / numeric_levels * np.log(hi / lo)
            ).tolist()
            for k, (lo, hi) in logs.items()
        }
    )
    rng = np.random.default_rng(seed)
    background = [
        {k: values[int(rng.integers(len(values)))] for k, values in grids.items()}
        for _ in range(background_size)
    ]
    variance_rows = [
        {k: values[int(rng.integers(len(values)))] for k, values in grids.items()}
        for _ in range(1024)
    ]
    matrix = [encode(variance_rows, categories, logs)]
    specs = []
    offset = len(variance_rows)
    for a, b in combinations(grids, 2):
        rows = [
            dict(row, **{a: av, b: bv})
            for av, bv in product(grids[a], grids[b])
            for row in background
        ]
        matrix.append(encode(rows, categories, logs))
        specs.append((a, b, offset, offset + len(rows), len(grids[a]), len(grids[b])))
        offset += len(rows)
    return np.concatenate(matrix), specs, background_size


def pair_variances(predict, design):
    matrix, specs, n = design
    prediction = np.asarray(predict(matrix))
    total = float(np.var(prediction[:1024]))
    values = {}
    for a, b, start, end, na, nb in specs:
        pd = prediction[start:end].reshape(na, nb, n).mean(2)
        pure = pd - pd.mean(0, keepdims=True) - pd.mean(1, keepdims=True) + pd.mean()
        raw = float(np.mean(pure**2))
        values[f"{a} × {b}"] = {
            "variance": raw,
            "variance_fraction": raw / total if total > 1e-15 else None,
        }
    return values, total


def pairwise_analysis(completed, categories, logs, reliable, resamples=200):
    from sklearn.ensemble import RandomForestRegressor

    x = encode([j["params"] for j in completed], categories, logs)
    y = np.array(
        [j["summary"]["methods"]["refiner"]["mean_source_ssim"] for j in completed]
    )
    design = interaction_design(categories, logs)

    def fit(indices):
        return RandomForestRegressor(
            n_estimators=64, max_depth=16, random_state=4203, n_jobs=1
        ).fit(x[indices], y[indices])

    values, total = pair_variances(fit(np.arange(len(y))).predict, design)
    samples = {k: [] for k in values}
    tops = {k: 0 for k in values}
    rng = np.random.default_rng(4203)
    failures = 0
    for _ in range(resamples):
        indices = rng.integers(0, len(y), len(y))
        boot, _ = pair_variances(fit(indices).predict, design)
        if any(v["variance_fraction"] is None for v in boot.values()):
            failures += 1
            continue
        for k, v in boot.items():
            samples[k].append(v["variance_fraction"])
        positive = [k for k in boot if boot[k]["variance"] > 1e-15]
        for k in sorted(positive, key=lambda k: (-boot[k]["variance"], k))[:3]:
            tops[k] += 1
    for key, value in values.items():
        sample = samples[key]
        value["ci95"] = np.quantile(sample, [0.025, 0.975]).tolist() if sample else None
        value["bootstrap_valid"] = len(sample)
        value["top3_frequency"] = tops[key] / len(sample) if sample else None
    return {
        "method": "double_centered_pairwise_partial_dependence_variance",
        "exact_tree_fanova": False,
        "measure": "independent uniform categorical levels and 6 log-space mid-quantiles",
        "background_samples": 64,
        "variance_samples": 1024,
        "design_seed": 5203,
        "surrogate": "64-tree random forest; depth16; seed4203; one-hot categorical encoding",
        "bootstrap_unit": "trial",
        "bootstrap_seed": 4203,
        "bootstrap_resamples": resamples,
        "bootstrap_failures": failures,
        "surrogate_variance": total,
        "interpretation": "exploratory_approximation"
        if reliable and total > 1e-15 and failures <= 0.1 * resamples
        else "inconclusive",
        "limits": "32-trial screen; finite-grid and Monte Carlo integration error not covered by bootstrap; fractions need not sum to 1; no causal claims",
        "pairs": values,
    }
