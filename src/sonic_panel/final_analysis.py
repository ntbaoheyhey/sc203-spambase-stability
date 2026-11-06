"""Source-paired held-out statistics with the preregistered seed hierarchy."""

import numpy as np

from msr_lab.research import holm
from sonic_panel.analysis import DIRECTIONS
from sonic_panel.metrics import frechet_distance
from sonic_refine.metrics import paired_summary


def sample_frechet(embeddings, references):
    """Evaluate the locked PSD recipe in the smaller sample subspace.

    The covariance cross-root trace is the nuclear norm of X @ Y.T / (n-1).
    Preserve both eigenvalue cutoffs used by the locked implementation,
    including its original embedding dimension in each roundoff tolerance.
    """
    embeddings = np.asarray(embeddings, dtype=np.float64)
    references = np.asarray(references, dtype=np.float64)
    if (embeddings.ndim != 2 or embeddings.shape != references.shape
            or len(embeddings) < 2 or not np.isfinite(embeddings).all()
            or not np.isfinite(references).all()):
        raise ValueError("FAD requires matching finite matrices with at least two sources")
    difference = embeddings.mean(axis=0) - references.mean(axis=0)
    centered = embeddings - embeddings.mean(axis=0)
    reference_centered = references - references.mean(axis=0)
    denominator = len(embeddings) - 1
    gram = centered @ centered.T / denominator
    values, vectors = np.linalg.eigh((gram + gram.T) / 2)
    tolerance = np.finfo(np.float64).eps * embeddings.shape[1] * max(float(values.max()), 1.0) * 10
    retained = vectors[:, values >= tolerance]
    cross = retained.T @ (centered @ reference_centered.T) / denominator
    singular_values = np.linalg.svd(cross, compute_uv=False)
    cross_tolerance = (np.finfo(np.float64).eps * embeddings.shape[1]
                       * max(float(np.max(singular_values ** 2, initial=0)), 1.0) * 10)
    cross_trace = singular_values[singular_values ** 2 >= cross_tolerance].sum()
    covariance_term = (np.sum(centered ** 2) + np.sum(reference_centered ** 2)) / denominator - 2 * cross_trace
    value = float(difference @ difference + covariance_term)
    if value < -1e-7:
        raise ValueError("FAD is negative beyond numerical tolerance")
    return max(0.0, value)


def source_comparison(candidate, baseline, source_ids, metric, *, resamples=10000):
    """Average all three seeds within each source before paired resampling."""
    candidate = np.asarray(candidate, dtype=np.float64)
    baseline = np.asarray(baseline, dtype=np.float64)
    if (candidate.shape != (len(source_ids), 3) or baseline.shape != candidate.shape
            or len(set(source_ids)) != len(source_ids)):
        raise ValueError("Expected unique sources with exactly three generation seeds")
    valid = np.isfinite(candidate).all(axis=1) & np.isfinite(baseline).all(axis=1)
    if not valid.any():
        return {"metric": metric, "status": "unavailable", "n_sources": 0,
                "excluded_sources": list(source_ids), "reason": "no_complete_finite_seed_pairs"}
    records = [{"source_id": source_id, "methods": {
        "candidate": {metric: float(candidate[index].mean())},
        "baseline": {metric: float(baseline[index].mean())}}}
        for index, source_id in enumerate(source_ids) if valid[index]]
    result = paired_summary(records, "candidate", "baseline", seed=9203,
                            resamples=resamples, metric=metric,
                            higher_is_better=DIRECTIONS[metric] > 0)
    result.update(status="complete", baseline_mean=float(baseline[valid].mean()),
                  candidate_mean=float(candidate[valid].mean()),
                  excluded_sources=[source_id for index, source_id in enumerate(source_ids) if not valid[index]],
                  test="two_sided_wilcoxon_zero_method_wilcox", bootstrap_seed=9203,
                  aggregation="mean_of_three_generation_seeds_within_source")
    return result


def fad_comparison(candidate, baseline, references, *, resamples=10000):
    """Average three seed-specific FADs, resampling the same sources in each.

    All seed embeddings belonging to a sampled source move together. Each
    seed-specific FAD retains the registered sample covariance with ddof=1.
    """
    candidate = np.asarray(candidate, dtype=np.float64)
    baseline = np.asarray(baseline, dtype=np.float64)
    references = np.asarray(references, dtype=np.float64)
    if (candidate.ndim != 3 or candidate.shape[1] != 3 or baseline.shape != candidate.shape
            or references.shape != (candidate.shape[0], candidate.shape[2])
            or candidate.shape[0] < 2 or resamples < 1):
        raise ValueError("Expected source-by-three-seed embeddings and one target embedding per source")
    exact = {}
    for name, values in (("baseline", baseline), ("candidate", candidate)):
        exact[name] = [frechet_distance(values[:, seed], references) for seed in range(3)]
        for seed, expected in enumerate(exact[name]):
            if abs(sample_frechet(values[:, seed], references) - expected) > 1e-7:
                raise ValueError("SVD FAD disagrees with the locked covariance implementation")
    baseline_mean = float(np.mean(exact["baseline"]))
    candidate_mean = float(np.mean(exact["candidate"]))
    observed = baseline_mean - candidate_mean
    rng = np.random.default_rng(9203)
    bootstraps = np.empty(resamples, dtype=np.float64)
    for index in range(resamples):
        sampled = rng.integers(len(references), size=len(references))
        target = references[sampled]
        deltas = [sample_frechet(baseline[sampled, seed], target)
                  - sample_frechet(candidate[sampled, seed], target) for seed in range(3)]
        bootstraps[index] = np.mean(deltas)
    null_centered = bootstraps - observed
    pvalue = (1 + np.count_nonzero(np.abs(null_centered) >= abs(observed))) / (resamples + 1)
    return {"metric": "fad_clap", "status": "complete", "n_sources": len(references),
            "baseline_mean": baseline_mean, "candidate_mean": candidate_mean,
            "baseline_per_seed": exact["baseline"], "candidate_per_seed": exact["candidate"],
            "mean_delta": observed, "ci95": np.percentile(bootstraps, [2.5, 97.5]).tolist(),
            "p_unadjusted": float(pvalue), "test": "two_sided_null_centered_paired_source_bootstrap",
            "wilcoxon": "N/A_population_metric", "resamples": resamples, "bootstrap_seed": 9203,
            "aggregation": "mean_of_seed_specific_FADs_with_shared_source_resampling",
            "higher_is_better": False, "excluded_sources": []}


def adjust_and_decide(comparisons, noise_sd, thresholds):
    """Apply Holm jointly across every valid configuration-by-metric test."""
    available = [record for record in comparisons if record["status"] == "complete"]
    adjusted = holm([record["p_unadjusted"] for record in available])
    results = []
    for record, pvalue in zip(available, adjusted):
        metric = record["metric"]
        practical = thresholds[metric]
        if metric == "fad_clap":
            practical = max(0.01, 0.1 * record["baseline_mean"])
        noise = 3 * noise_sd[metric]
        point_passes = record["mean_delta"] > practical and record["mean_delta"] > noise
        results.append({**record, "p_holm": pvalue, "holm_family_size": len(available),
                        "practical_threshold": practical, "noise_threshold": noise,
                        "point_passes_both_thresholds": point_passes,
                        "supported_under_preregistered_rule": bool(
                            point_passes and record["ci95"][0] > 0 and pvalue < 0.05)})
    results.extend(record for record in comparisons if record["status"] != "complete")
    return results
