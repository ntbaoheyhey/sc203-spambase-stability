"""Audit complete validation evidence and seal the CP3 selection for held-out."""

import argparse
import json
from pathlib import Path

import numpy as np

from sonic_panel.analysis import METRICS, aggregate, select
from sonic_panel.b0 import single_writer
from sonic_panel.b2 import validate_record
from sonic_refine.common import digest, now, read_json, read_jsonl, sha, write_json


def audit(root):
    active = read_json(root / "b2/active-run.json")
    if (active["status"] != "COMPLETE" or active.get("pending_verification", True)
            or not active.get("budget_charged")):
        raise ValueError("Finish, charge, and verify the final sweep before CP3")
    receipt_path = Path(active["verification"])
    if sha(receipt_path) != active["verification_sha256"]:
        raise ValueError("Final sweep verification changed")
    receipt = read_json(receipt_path)
    carry_path = Path(active["evidence"]) / "b2-carry.json"
    carry_sha = sha(carry_path)
    carry = read_json(carry_path)
    spec_path = root / "b2/sweep-spec.json"
    spec_sha = sha(spec_path)
    spec = read_json(spec_path)
    if (carry_sha != receipt["carry_sha256"] or carry["spec_sha256"] != spec_sha
            or carry["completed"] != 3264 or receipt["completed"] != 3264):
        raise ValueError("CP3 requires all 3264 verified validation clips")
    for filename, expected in spec["scientific_files"].items():
        if sha(filename) != expected:
            raise ValueError("A locked scientific file changed")
    design_path = root / "b1/b2-design.json"
    if (sha(design_path) != spec["registered_design_sha256"]
            or read_json(design_path)["runs"] != spec["runs"]):
        raise ValueError("Sweep differs from the preregistered design")
    rows = {row["id"]: row for row in spec["rows"]}
    points = {point["run_id"]: point for point in spec["runs"]}
    for record in carry["records"]:
        validate_record(record, rows[record["id"]], points[record["run_id"]], spec_sha)

    ledger = read_json(root / "b2/budget-ledger.json")
    verified_attempts = {}
    for attempt in sorted({record["attempt_id"] for record in carry["records"]}):
        path = root / "b2/verifications" / (attempt + ".json")
        verified = read_json(path)
        entry = ledger["attempts"][attempt]
        evidence = Path(entry["evidence"])
        if (verified["status"] != "verified" or verified["spec_sha256"] != spec_sha
                or sha(evidence / "session.json") != entry["session_sha256"]):
            raise ValueError("A sweep attempt lacks verified, charged evidence")
        for filename, expected in verified["files"].items():
            if sha(evidence / filename) != expected:
                raise ValueError("Verified sweep artifacts changed before CP3")
        verified_attempts[attempt] = sha(path)

    b1 = root / "b1/download/outputs" / root.name / "b1/panel"
    b1_verification = read_json(root / "b1/verification.json")
    targets = []
    for row in spec["rows"]:
        filename = "metrics/target/" + row["id"] + ".npy"
        if sha(b1 / filename) != b1_verification["files"][filename]:
            raise ValueError("Verified validation target embedding changed")
        targets.append(np.load(b1 / filename, allow_pickle=False))
    table = aggregate(carry["records"], spec, targets)
    b0 = root / "download/outputs" / root.name / "summary.json"
    if sha(b0) != "67496d79678a92cec9d1cf7e7426bf44217457e546354682e264763741b17801":
        raise ValueError("Verified B0 noise-floor evidence changed")
    selection = select(table, spec["baseline_config"], b0_noise=0.0)
    analysis_path = root / "b2/analysis/summary.json"
    summary = read_json(analysis_path)
    identity = {"carry_sha256": carry_sha,
                "analysis_source_sha256": sha("scripts/v5/analyze_sweep.py"),
                "selection_source_sha256": sha("src/sonic_panel/analysis.py")}
    if (summary["identity"] != identity or summary["selection"] != selection
            or summary["status"] != "complete_pending_checkpoint_review"
            or read_json(root / "b2/analysis/run-metrics.json") != table):
        raise ValueError("Analysis or selection differs from recomputed validation evidence")
    if {item["metric"] for item in summary["metrics"]} != set(METRICS) or len(summary["metrics"]) != len(METRICS):
        raise ValueError("Importance analysis must cover every registered metric")
    analysis_files = {name: sha(root / "b2/analysis" / name)
                      for name in ("summary.json", "run-metrics.json", "metric-ranges.png", "importance.png")}
    for item in summary["metrics"]:
        metric = item["metric"]
        folder = root / "b2/analysis" / metric
        samples = read_jsonl(folder / "bootstrap.jsonl")
        if (read_json(folder / "summary.json") != item or item["input_sha256"] != digest(identity)
                or item["bootstrap_replicates"] != 1000 or len(samples) != 1000
                or any(sample["index"] != index or sample["input_sha256"] != digest(identity)
                       for index, sample in enumerate(samples))):
            raise ValueError("Importance bootstrap evidence is incomplete or changed")
        analysis_files[metric + "/bootstrap.jsonl"] = sha(folder / "bootstrap.jsonl")
        analysis_files[metric + "/summary.json"] = sha(folder / "summary.json")

    heldout_path = root / "b1/heldout-manifest.jsonl"
    heldout = read_json(root / "b1/heldout-verification.json")
    heldout_rows = read_jsonl(heldout_path)
    if (heldout["status"] != "verified_unscored" or heldout["metrics_computed"]
            or heldout["source_overlap_with_history"] != 0 or heldout["n_sources"] != 128
            or len(heldout_rows) != 128 or sha(heldout_path) != heldout["heldout_manifest_sha256"]
            or sha(root / "b1/heldout-ids-hashes.json") != heldout["heldout_ids_hashes_sha256"]):
        raise ValueError("Held-out disjointness or unscored manifest changed")
    projection_path = Path(ledger["projection_path"])
    projection = read_json(projection_path)
    if (sha(projection_path) != ledger["projection_sha256"]
            or projection.get("carry_sha256") != carry_sha
            or projection["completed_clips"] != 3264 or projection["remaining_clips"] != 0
            or projection["remaining_phase_t4_hours"] != ledger["remaining_phase_t4_hours"]):
        raise ValueError("Reproject the complete verified sweep before locking CP3")
    return {"utc": now(), "status": "verified_selected" if selection["selected"] else "verified_no_selection",
            "selected": selection["selected"], "baseline_config": spec["baseline_config"],
            "analysis_sha256": sha(analysis_path), "analysis_files": analysis_files,
            "b2_carry_sha256": carry_sha, "sweep_spec_sha256": spec_sha,
            "verified_attempts": verified_attempts, "heldout_rows_sha256": digest(heldout_rows),
            "heldout_verification_sha256": sha(root / "b1/heldout-verification.json"),
            "timing_projection_path": str(projection_path), "timing_projection_sha256": sha(projection_path),
            "selection_recomputed": True, "heldout_scored": False,
            "authorization": "Automatic checkpoint verification under amendments A1 and A8"}


def main(root):
    path = root / "b2/cp3-lock.json"
    with single_writer(root / "b2"):
        if path.exists():
            raise ValueError("Preserve the existing immutable CP3 lock")
        lock = audit(root)
        write_json(path, lock)
    print(json.dumps({"status": lock["status"], "selected": lock["selected"],
                      "cp3_lock_sha256": sha(path)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    main(parser.parse_args().root)
