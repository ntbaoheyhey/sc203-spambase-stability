"""Source-level diagnostics and evidence-based hypothesis decisions."""

import numpy as np
from .metrics import paired_summary, retained_constraint


def values_by_source(records, method, key):
    by_source = {}
    for row in records:
        by_source.setdefault(row["source_id"], []).append(row["methods"][method][key])
    return {source: float(np.mean(values)) for source, values in by_source.items()}


def mean_by_source(records, method, key):
    return float(np.mean(list(values_by_source(records, method, key).values())))


def diagnostics(records, noop):
    methods = list(records[0]["methods"])
    slices = {}
    for group in sorted({row["group"] for row in records}):
        rows = [r for r in records if r["group"] == group]
        slices[group] = {}
        for method in methods:
            feasible, attributes = retained_constraint(rows, method)
            slices[group][method] = {
                "mean_source_ssim": mean_by_source(rows, method, "mel_ssim"),
                "mean_source_mae": mean_by_source(rows, method, "wave_mae"),
                "constraint_met": feasible,
                "attributes": attributes,
                "n_sources": len({r["source_id"] for r in rows}),
            }
    noops = {}
    baseline = values_by_source(noop, "baseline", "wave_mae")
    for method in noop[0]["methods"]:
        mae = values_by_source(noop, method, "wave_mae")
        noops[method] = {
            "mean_source_ssim": mean_by_source(noop, method, "mel_ssim"),
            "mean_source_mae": float(np.mean(list(mae.values()))),
            "sources_worse_mae_than_frozen": sum(mae[s] > baseline[s] for s in mae),
            "n_sources": len(mae),
        }
    comparisons = {
        method: paired_summary(
            noop, method, "baseline", metric="wave_mae", higher_is_better=False
        )
        for method in noops
        if method != "baseline"
    }
    return {
        "by_group": slices,
        "clean_noop": noops,
        "noop_comparisons": comparisons,
        "inference": "secondary exploratory diagnostics; noop p values unadjusted, not additional primary claims",
        "noop_improvement_direction": "positive MAE improvement means less harmful change than frozen",
    }


def hypothesis_decisions(statistics, blend):
    if statistics.get("status") == "incomplete":
        return {"status": "incomplete"}
    constraints = bool(statistics["restoration_constraint_met"])
    answer = {}
    for label, control, threshold in [
        ("H1", "baseline", 0.03),
        ("H2", blend, 0.02),
        ("H3", "no_preservation", 0.0),
    ]:
        evidence = statistics["comparisons"][control]
        useful = evidence["mean_delta"] > 0 and evidence["mean_delta"] >= threshold
        supported = (
            constraints
            and useful
            and evidence["ci95"][0] > 0
            and evidence["p_holm"] < 0.05
        )
        answer[label] = {
            "supported_under_prespecified_rule": supported,
            "useful_threshold": threshold,
            "constraint_met": constraints,
            "point_threshold_met": useful,
            "ci_excludes_zero_positive": evidence["ci95"][0] > 0,
            "holm_significant": evidence["p_holm"] < 0.05,
            "interpretation": "supported_in_this_subset"
            if supported
            else "not_established; not proof of equivalence",
        }
    return answer
