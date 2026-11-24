"""Compute registered importance, bootstrap ranks, and lock validation selections."""

import argparse
import importlib.metadata
import json
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import optuna
from optuna.importance import FanovaImportanceEvaluator, PedAnovaImportanceEvaluator
from scipy.stats import rankdata
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold, cross_val_score
from sklearn.preprocessing import OneHotEncoder

from sonic_panel.analysis import DIRECTIONS, FACTORS, METRICS, aggregate, select
from sonic_refine.common import digest, now, read_json, sha, write_json


def importance(rows, metric):
    values = [row["metrics"][metric] for row in rows]
    if max(values) == min(values):
        return {method: {factor: 0.0 for factor in FACTORS} for method in ("fanova", "ped_anova")}
    values = (np.asarray(values) - min(values)) / (max(values) - min(values))
    study = optuna.create_study(direction="maximize" if DIRECTIONS[metric] > 0 else "minimize")
    distributions = {key: optuna.distributions.CategoricalDistribution(levels) for key, levels in FACTORS.items()}
    for row, value in zip(rows, values):
        study.add_trial(optuna.trial.create_trial(params=row["config"], distributions=distributions, value=value))
    evaluators = {"fanova": FanovaImportanceEvaluator(n_trees=128, max_depth=16, seed=8203),
                  "ped_anova": PedAnovaImportanceEvaluator(baseline_quantile=0.25)}
    results = {}
    for method, evaluator in evaluators.items():
        estimates = optuna.importance.get_param_importances(study, evaluator=evaluator)
        results[method] = {factor: estimates.get(factor, 0.0) for factor in FACTORS}
    return results


def analyze_metric(job):
    metric, rows, first_rows, selection, folder, input_hash = job
    optuna.logging.set_verbosity(optuna.logging.ERROR)
    warnings.filterwarnings("ignore", category=optuna.exceptions.ExperimentalWarning)
    folder.mkdir(parents=True, exist_ok=True)
    checkpoint = folder / "bootstrap.jsonl"
    samples = []
    if checkpoint.exists():
        for line in checkpoint.read_text().splitlines():
            item = json.loads(line)
            if item["input_sha256"] != input_hash or item["index"] != len(samples):
                raise ValueError("Bootstrap checkpoint identity changed")
            samples.append(item)
    for index in range(len(samples), 1000):
        rng = np.random.default_rng(8203 + METRICS.index(metric) * 10000 + index)
        sampled = [rows[int(i)] for i in rng.integers(0, len(rows), size=len(rows))]
        item = {"index": index, "input_sha256": input_hash, "importance": importance(sampled, metric)}
        with checkpoint.open("a") as stream:
            stream.write(json.dumps(item, sort_keys=True) + "\n")
            stream.flush()
        samples.append(item)
        if (index + 1) % 100 == 0:
            print(f"{metric}: {index + 1}/1000 bootstrap trials", flush=True)
    features = np.array([[row["config"][factor] for factor in FACTORS] for row in rows], dtype=object)
    encoded = OneHotEncoder(categories=list(FACTORS.values()), sparse_output=False).fit_transform(features)
    targets = np.array([row["metrics"][metric] for row in rows])
    target_range = np.ptp(targets)
    scaled_targets = (targets - targets.min()) / target_range if target_range > 0 else targets
    scores = cross_val_score(RandomForestRegressor(n_estimators=128, max_depth=16, random_state=8203),
                             encoded, scaled_targets, scoring="r2",
                             cv=KFold(n_splits=5, shuffle=True, random_state=8203))
    intervals = {}
    for method in ("fanova", "ped_anova"):
        matrix = np.array([[sample["importance"][method][factor] for factor in FACTORS] for sample in samples])
        ranks = np.array([rankdata(-row, method="average") for row in matrix])
        best = matrix == matrix.max(axis=1, keepdims=True)
        top_probability = (best / best.sum(axis=1, keepdims=True)).mean(axis=0)
        intervals[method] = {factor: {"importance_ci95": np.percentile(matrix[:, index], [2.5, 97.5]).tolist(),
                                      "rank_ci95": np.percentile(ranks[:, index], [2.5, 97.5]).tolist(),
                                      "probability_top_rank": float(top_probability[index])}
                             for index, factor in enumerate(FACTORS)}
    values = [row["metrics"][metric] for row in rows]
    noise_sd = selection["baseline_noise_sd"][metric]
    result = {"metric": metric, "min": min(values), "max": max(values), "range": max(values) - min(values),
              "noise_sd": noise_sd, "noise_threshold": 3 * noise_sd,
              "practical_threshold": selection["practical_thresholds"][metric],
              "range_exceeds_noise": max(values) - min(values) > 3 * noise_sd,
              "surrogate_cv_r2": scores.tolist(), "surrogate_cv_r2_mean": float(scores.mean()),
              "importance": importance(rows, metric), "first_baseline_sensitivity": importance(first_rows, metric),
              "bootstrap_intervals": intervals, "bootstrap_replicates": 1000, "input_sha256": input_hash}
    result["surrogate_target_scaling"] = "Positive affine scaling to [0,1] for numerical stability; reported effects remain in original units"
    result["constant_metric"] = target_range == 0
    write_json(folder / "summary.json", result)
    return result


def plot(out, table, selection, analyses):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(3, 2, figsize=(12, 11), constrained_layout=True)
    for axis, metric in zip(axes.flat, METRICS):
        values = [row["metrics"][metric] for row in table]
        axis.scatter(range(1, len(values) + 1), values, s=18, color="#28658b")
        baseline = selection["baseline_repeat_mean"][metric]
        threshold = selection["practical_thresholds"][metric]
        axis.axhline(baseline, color="#444444", linewidth=1, label="Baseline")
        axis.axhspan(baseline - threshold, baseline + threshold, alpha=0.13, color="#c88b36", label="Practical threshold")
        noise = 3 * selection["baseline_noise_sd"][metric]
        axis.axhspan(baseline - noise, baseline + noise, alpha=0.25, color="#888888", label="3 SD noise")
        axis.set_title(metric)
        axis.set_xlabel("Validation configuration")
        axis.grid(alpha=0.15)
    axes.flat[0].legend(fontsize=8)
    figure.savefig(out / "metric-ranges.png", dpi=180)
    plt.close(figure)
    figure, axes = plt.subplots(6, 2, figsize=(12, 18), constrained_layout=True)
    for row_axes, result in zip(axes, analyses):
        for axis, method in zip(row_axes, ("fanova", "ped_anova")):
            factors = list(FACTORS)
            estimates = [result["importance"][method][factor] for factor in factors]
            axis.barh(factors, estimates, color="#28658b")
            for index, factor in enumerate(factors):
                lower, upper = result["bootstrap_intervals"][method][factor]["importance_ci95"]
                axis.plot([lower, upper], [index, index], color="#111111", linewidth=1)
            axis.set_xlim(0, 1)
            axis.set_title(f"{result['metric']} · {method}\nrange {result['range']:.4g}, 3 SD {result['noise_threshold']:.4g}")
            axis.invert_yaxis()
    figure.savefig(out / "importance.png", dpi=180)
    plt.close(figure)


def main(root, workers):
    active = read_json(root / "b2/active-run.json")
    if active["pending_verification"]:
        raise ValueError("Verify the final sweep shard before analysis")
    carry_path = Path(active["evidence"]) / "b2-carry.json"
    carry = read_json(carry_path)
    spec = read_json(root / "b2/sweep-spec.json")
    if carry["completed"] != 3264 or carry["spec_sha256"] != sha(root / "b2/sweep-spec.json"):
        raise ValueError("All 3264 registered validation clips are required")
    b1 = root / "b1/download/outputs" / root.name / "b1/panel"
    targets = [np.load(b1 / "metrics/target" / (row["id"] + ".npy"), allow_pickle=False) for row in spec["rows"]]
    table = aggregate(carry["records"], spec, targets)
    # Verified B0 repeats were exactly identical across all six generation passes.
    if sha(root / "download/outputs" / root.name / "summary.json") != "67496d79678a92cec9d1cf7e7426bf44217457e546354682e264763741b17801":
        raise ValueError("B0 noise-floor evidence changed")
    selection = select(table, spec["baseline_config"], b0_noise=0.0)
    first_rows = [row for row in table if not row["repeat"]]
    rows = [dict(row, metrics=dict(row["metrics"])) for row in first_rows]
    for row in rows:
        if row["config"] == spec["baseline_config"]:
            row["metrics"] = dict(selection["baseline_repeat_mean"])
    out = root / "b2/analysis"
    identity = {"carry_sha256": sha(carry_path), "analysis_source_sha256": sha(Path(__file__)),
                "selection_source_sha256": sha(Path("src/sonic_panel/analysis.py"))}
    input_hash = digest(identity)
    write_json(out / "input-identity.json", identity)
    write_json(out / "run-metrics.json", table)
    write_json(out / "selection-provisional.json", selection)
    jobs = [(metric, rows, first_rows, selection, out / metric, input_hash) for metric in METRICS]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        analyses = list(pool.map(analyze_metric, jobs))
    plot(out, rows, selection, analyses)
    summary = {"utc": now(), "identity": identity, "status": "complete_pending_checkpoint_review",
               "selection": selection, "metrics": analyses,
               "packages": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "scikit-learn", "optuna", "matplotlib")}}
    write_json(out / "summary.json", summary)
    print({"selected": selection["selected"], "summary_sha256": sha(out / "summary.json")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    main(args.root, args.workers)
