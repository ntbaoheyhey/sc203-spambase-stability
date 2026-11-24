"""Analyze verified held-out receipts after the validation-only CP3 lock."""

import argparse
from pathlib import Path

import numpy as np

from sonic_panel.analysis import METRICS
from sonic_panel.b2 import validate_record
from sonic_panel.final_analysis import adjust_and_decide, fad_comparison, source_comparison
from sonic_refine.common import digest, now, read_json, sha, write_json


def main(root, verify=False):
    verification_path = root / "b3/analysis-verification.json"
    if verification_path.exists():
        raise ValueError("Preserve the immutable final-analysis verification")
    active = read_json(root / "b3/active-run.json")
    if (active["status"] != "COMPLETE" or not active.get("budget_charged")
            or active.get("pending_verification", True)
            or sha(active["verification"]) != active["verification_sha256"]):
        raise ValueError("Finish, charge, and verify all held-out shards before final analysis")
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
    if (lock["status"] != "verified_selected" or not 1 <= len(lock["selected"]) <= 2
            or digest(spec["rows"]) != lock["heldout_rows_sha256"]
            or len(spec["rows"]) != 128 or len({row["source_id"] for row in spec["rows"]}) != 128):
        raise ValueError("Final analysis requires the locked CP3 methods and 128 held-out sources")
    for filename, expected_hash in spec["scientific_files"].items():
        if sha(filename) != expected_hash:
            raise ValueError("A locked scientific file changed before final analysis")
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
    method_configs = {"baseline": lock["baseline_config"]}
    method_configs.update({point["run_id"]: point["config"] for point in lock["selected"]})
    expected_methods = {(method, seed) for method in methods for seed in (203, 1203, 2203)}
    if (len(spec["runs"]) != len(expected_methods)
            or {(point["method"], point["generation_seed"]) for point in spec["runs"]} != expected_methods
            or any(point["config"] != method_configs[point["method"]] for point in spec["runs"])):
        raise ValueError("Held-out methods differ from CP3 or the registered generation seeds")
    ledger_path = root / "b2/budget-ledger.json"
    ledger = read_json(ledger_path)
    verified_attempts = {}
    for attempt in sorted({record["attempt_id"] for record in carry["records"]}):
        receipt_path = root / "b3/verifications" / (attempt + ".json")
        receipt = read_json(receipt_path)
        entry = ledger["attempts"][attempt]
        evidence = Path(entry["evidence"])
        if (receipt["status"] != "verified" or receipt["spec_sha256"] != spec_sha
                or sha(evidence / "session.json") != entry["session_sha256"]):
            raise ValueError("A held-out attempt lacks verified, charged evidence")
        if verify:
            for filename, expected_hash in receipt["files"].items():
                if sha(evidence / filename) != expected_hash:
                    raise ValueError("Verified held-out artifacts changed before final audit")
        verified_attempts[attempt] = sha(receipt_path)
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
    if not verify:
        write_json(identity_path, identity)
    comparisons = []
    for method in methods[1:]:
        for metric in METRICS:
            path = out / method / (metric + ".json")
            if path.exists() and not verify:
                result = read_json(path)
                if result["input_sha256"] != digest(identity):
                    raise ValueError("Final comparison resume identity changed")
            else:
                if metric == "fad_clap":
                    result = fad_comparison(embeddings[method], embeddings["baseline"], targets[0])
                else:
                    result = source_comparison(arrays[method][metric], arrays["baseline"][metric], source_ids, metric)
                result.update(method=method, input_sha256=digest(identity))
                if verify:
                    if read_json(path) != result:
                        raise ValueError(f"Recomputed final comparison differs for {method}/{metric}")
                else:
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
    summary = {"status": "complete_pending_verification",
               "identity": identity, "n_sources": len(source_ids), "generation_seeds": [203, 1203, 2203],
               "comparisons": adjusted, "conclusions": conclusions,
               "fad_seed_aggregation": "Mean of three seed-specific population distances; bootstrap moves all seed embeddings of each source together",
               "bootstrap_replicates": 10000, "bootstrap_seed": 9203}
    if verify:
        saved = read_json(out / "summary.json")
        saved.pop("utc")
        if saved != summary:
            raise ValueError("Final summary differs from recomputed statistics and Holm decisions")
        if ledger["charged_t4_hours"] > ledger["phase_cap_t4_hours"]:
            raise ValueError("Final charged GPU budget exceeds the authorized phase cap")
        write_json(verification_path, {"utc": now(), "status": "verified",
                   "identity": identity, "n_sources": len(source_ids),
                   "generation_seeds": [203, 1203, 2203], "completed_clips": len(records),
                   "summary_sha256": sha(out / "summary.json"),
                   "analysis_files": {str(path.relative_to(out)): sha(path)
                                      for path in sorted(out.rglob("*.json"))},
                   "verified_attempts": verified_attempts, "ledger_sha256": sha(ledger_path),
                   "charged_t4_hours": ledger["charged_t4_hours"],
                   "phase_cap_t4_hours": ledger["phase_cap_t4_hours"],
                   "audit": "Rehashed all held-out evidence and recomputed every registered bootstrap, Wilcoxon, Holm result and conclusion from the verified carry"})
    else:
        write_json(out / "summary.json", {"utc": now(), **summary})
    print({"summary_sha256": sha(out / "summary.json"), "conclusions": conclusions})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--verify", action="store_true", help="Recompute statistics and seal an immutable verification receipt")
    args = parser.parse_args()
    main(args.root, args.verify)
