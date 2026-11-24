"""Reproject only locked B3 configurations against the remaining phase budget."""

import argparse
from pathlib import Path

from project_sweep import project_remaining
from sonic_refine.common import now, read_json, sha, write_json


def main(args):
    root = args.root
    ledger_path = root / "b2/budget-ledger.json"
    ledger = read_json(ledger_path)
    spec_path = root / "b3/heldout-spec.json"
    spec = read_json(spec_path)
    if sha(root / "b2/cp3-lock.json") != spec["cp3_lock_sha256"]:
        raise ValueError("B3 projection requires unchanged CP3 selections")
    baseline_projection = Path(read_json(root / "b2/cp3-lock.json")["timing_projection_path"])
    if sha(baseline_projection) != read_json(root / "b2/cp3-lock.json")["timing_projection_sha256"]:
        raise ValueError("Verified B2 timing projection changed")
    initial = read_json(baseline_projection)
    # One additional CLAP target embedding per source, bounded by a full metric pass.
    initial["all_cache_warm_seconds"] += initial["measured_metric_seconds"]
    carry = {"completed": 0, "records": []}
    sessions = {}
    if args.carry:
        active = read_json(root / "b3/active-run.json")
        if active["pending_verification"] or sha(active["verification"]) != active["verification_sha256"]:
            raise ValueError("Verify the completed held-out shard first")
        if sha(args.carry) != read_json(active["verification"])["carry_sha256"]:
            raise ValueError("B3 projection requires the latest verified carry")
        carry = read_json(args.carry)
        if carry["spec_sha256"] != sha(spec_path):
            raise ValueError("Held-out carry specification changed")
        for attempt in {record["attempt_id"] for record in carry["records"]}:
            entry = ledger["attempts"][attempt]
            session = Path(entry["evidence"]) / "session.json"
            if sha(session) != entry["session_sha256"]:
                raise ValueError("Charged held-out session changed")
            sessions[attempt] = read_json(session)
    projection = project_remaining(initial, spec, carry, sessions,
                                   ledger["remaining_phase_t4_hours"], reserve=0)
    projected_hours = projection.pop("b2_projected_t4_hours")
    projection.update(utc=now(), phase="b3", b3_projected_t4_hours=projected_hours,
                      decision="within_cap" if projected_hours <= ledger["remaining_phase_t4_hours"] else "projection_exceeds_cap",
                      estimated_b3_shards=projection.pop("estimated_b2_shards"),
                      cp3_lock_sha256=spec["cp3_lock_sha256"], spec_sha256=sha(spec_path),
                      carry_sha256=sha(args.carry) if args.carry else None)
    for key in ("b3_initial_reserve_t4_hours", "b3_worst_selected_pair_reserve_t4_hours", "worst_pair_scenario_total_t4_hours"):
        projection.pop(key, None)
    name = args.output_name
    if Path(name).name != name or not name.endswith(".json"):
        raise ValueError("Use a single JSON filename")
    path = root / "b3" / name
    if path.exists():
        raise ValueError("Preserve the prior held-out projection")
    write_json(path, projection)
    ledger.update(projection_path=str(path), projection_sha256=sha(path),
                  b3_reserved_t4_hours=projected_hours, utc=now())
    write_json(ledger_path, ledger)
    print({key: value for key, value in projection.items() if key not in {"points", "assumptions"}})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--carry", type=Path)
    parser.add_argument("--output-name", required=True)
    main(parser.parse_args())
