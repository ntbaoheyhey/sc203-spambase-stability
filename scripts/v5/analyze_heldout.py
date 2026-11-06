"""Analyze verified held-out receipts after the validation-only CP3 lock."""

import argparse
from pathlib import Path

import numpy as np

from sonic_panel.analysis import METRICS
from sonic_panel.b2 import validate_record
from sonic_panel.final_analysis import adjust_and_decide, fad_comparison, source_comparison
from sonic_refine.common import digest, now, read_json, sha, write_json


def main(root):
    active = read_json(root / "b3/active-run.json")
    if active["pending_verification"] or sha(active["verification"]) != active["verification_sha256"]:
        raise ValueError("Verify all held-out shards before final analysis")
    carry_path = Path(active["evidence"]) / "b2-carry.json"
    if sha(carry_path) != read_json(active["verification"])["carry_sha256"]:
        raise ValueError("Verified held-out carry changed")
    carry = read_json(carry_path)
    spec_path = root / "b3/heldout-spec.json"
    spec, spec_sha = read_json(spec_path), sha(spec_path)
    lock_path = root / "b2/cp3-lock.json"
    if sha(lock_path) != spec["cp3_lock_sha256"] or carry["spec_sha256"] != spec_sha:
        raise ValueError("Held-out or CP3 specification changed")
    lock = read_json(lock_path)
    selection = read_json(root / "b2/analysis/summary.json")["selection"]
    if sha(root / "b2/analysis/summary.json") != lock["analysis_sha256"]:
        raise ValueError("Validation analysis changed after selection")
    records = {(record["run_id"], record["id"]): record for record in carry["records"]}
    expected = {(point["run_id"], row["id"]) for point in spec["runs"] for row in spec["rows"]}
    if set(records) != expected or len(records) != len(carry["records"]) or carry["completed"] != len(expected):
        raise ValueError("Final analysis requires every registered held-out source and seed")
    ordered_rows = sorted(spec["rows"], key=lambda row: row["source_id"])
    source_ids = [row["source_id"] for row in ordered_rows]
    methods = ["baseline", *[point["run_id"] for point in lock["selected"]]]
    arrays, embeddings = {}, {}
    targets = []
    for method in methods:
        points = sorted([point for point in spec["runs"] if point["method"] == method],
                        key=lambda point: point["generation_seed"])
        if [point["generation_seed"] for point in points] != [203, 1203, 2203]:
            raise ValueError("Exactly the three preregistered generation seeds are required")
        source_records = []
        for row in ordered_rows:
            seed_records = [records[(point["run_id"], row["id"])] for point in points]
            for record, point in zip(seed_records, points):
                validate_record(record, row, point, spec_sha)
            source_records.append(seed_records)
        embeddings[method] = np.array([[record["embedding"] for record in seeds] for seeds in source_records])
        arrays[method] = {metric: np.array([[record["metrics"][metric] for record in seeds]
                                           for seeds in source_records], dtype=np.float64)
                          for metric in METRICS if metric != "fad_clap"}
        reference = np.array([seeds[0]["target_embedding"] for seeds in source_records])
        if any(not np.array_equal(record["target_embedding"], reference[index])
               for index, seeds in enumerate(source_records) for record in seeds):
            raise ValueError("Target embeddings changed between generation seeds")
        targets.append(reference)
    if any(not np.array_equal(targets[0], target) for target in targets[1:]):
        raise ValueError("Target embeddings changed between held-out methods")

    out = root / "b3/analysis"
    identity = {"carry_sha256": sha(carry_path), "cp3_lock_sha256": sha(lock_path),
                "analysis_script_sha256": sha(Path(__file__)),
                "statistics_sha256": sha(Path("src/sonic_panel/final_analysis.py")),
                "source_statistics_sha256": sha(Path("src/sonic_refine/metrics.py")),
                "holm_source_sha256": sha(Path("src/msr_lab/research.py"))}
    identity_path = out / "input-identity.json"
    if identity_path.exists() and read_json(identity_path) != identity:
        raise ValueError("Final-analysis resume identity changed")
    write_json(identity_path, identity)
    comparisons = []
    for method in methods[1:]:
        for metric in METRICS:
            path = out / method / (metric + ".json")
            if path.exists():
                result = read_json(path)
                if result["input_sha256"] != digest(identity):
                    raise ValueError("Final comparison resume identity changed")
            else:
                if metric == "fad_clap":
                    result = fad_comparison(embeddings[method], embeddings["baseline"], targets[0])
                else:
                    result = source_comparison(arrays[method][metric], arrays["baseline"][metric], source_ids, metric)
                result.update(method=method, input_sha256=digest(identity))
                write_json(path, result)
            comparisons.append(result)
            print(f"Completed held-out comparison {method}/{metric}", flush=True)
    adjusted = adjust_and_decide(comparisons, selection["baseline_noise_sd"], selection["practical_thresholds"])
    conclusions = []
    for method in methods[1:]:
        rows = [record for record in adjusted if record["method"] == method and record["status"] == "complete"]
        improved = [record["metric"] for record in rows if record["mean_delta"] > 0]
        worsened = [record["metric"] for record in rows if record["mean_delta"] < 0]
        supported = [record["metric"] for record in rows if record["supported_under_preregistered_rule"]]
        conclusions.append({"method": method, "improved_point_estimates": improved,
                            "worsened_point_estimates": worsened, "conflicting_metric_directions": bool(improved and worsened),
                            "practical_harms": [record["metric"] for record in rows
                                                if record["mean_delta"] < -record["practical_threshold"]],
                            "supported_metrics": supported, "worth_continuing_under_rule": bool(supported)})
    write_json(out / "summary.json", {"utc": now(), "status": "complete_pending_verification",
               "identity": identity, "n_sources": len(source_ids), "generation_seeds": [203, 1203, 2203],
               "comparisons": adjusted, "conclusions": conclusions,
               "fad_seed_aggregation": "Mean of three seed-specific population distances; bootstrap moves all seed embeddings of each source together",
               "bootstrap_replicates": 10000, "bootstrap_seed": 9203})
    print({"summary_sha256": sha(out / "summary.json"), "conclusions": conclusions})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    main(parser.parse_args().root)
