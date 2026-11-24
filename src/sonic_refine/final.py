"""Freeze validation choices before any official test audio is opened."""

from pathlib import Path
import os
from .common import read_json, read_jsonl, digest, sha, source_digest, now, canonical
from .metrics import METRIC_CONFIG


def validate_lock(lock, manifest):
    if not isinstance(lock, dict) or lock.get("schema") != "sonic-final-2":
        raise ValueError("Test requires a valid final lock")
    if (
        lock["manifest_sha256"] != sha(manifest)
        or lock["code_sha256"] != source_digest()
    ):
        raise ValueError("Final lock is stale")
    if lock["metric_config"] != METRIC_CONFIG or not lock["baseline_settings"].get(
        "include_noop"
    ):
        raise ValueError("Final evaluation settings changed")
    return lock


def create_lock(manifest, validation_summary, checkpoints, out):
    summary = read_json(validation_summary)
    if summary.get("split") != "validation" or summary.get("manifest_sha256") != sha(
        manifest
    ):
        raise ValueError("Wrong validation evidence")
    if (
        summary.get("code_sha256") != source_digest()
        or summary.get("metric_config") != METRIC_CONFIG
    ):
        raise ValueError("Stale validation settings")
    if summary.get("selected_scalar_blend") is None:
        raise ValueError(
            "No valid restoration-constrained scalar control; amend protocol before test"
        )
    starter = {"refiner", "no_preservation"}
    campaign = {
        name + suffix
        for name in ["refiner", "no_preservation", "no_prompt"]
        for suffix in ["", "_s1203", "_s2203"]
    }
    if set(checkpoints) not in (starter, campaign):
        raise ValueError(
            "Expected either two starter checkpoints or the complete nine-checkpoint campaign"
        )
    hashes = {n: sha(p) for n, p in checkpoints.items()}
    if summary["checkpoint_sha256"] != hashes:
        raise ValueError("Unvalidated checkpoint")
    test = [r for r in read_jsonl(manifest) if r["split"] == "test"]
    if not test or any(r["official_split"] != "test" for r in test):
        raise ValueError("Wrong official test cohort")
    record = {
        "schema": "sonic-final-2",
        "created_utc": now(),
        "manifest_sha256": sha(manifest),
        "code_sha256": source_digest(),
        "validation_summary_sha256": sha(validation_summary),
        "checkpoints": hashes,
        "scalar_blend": summary["selected_scalar_blend"],
        "baseline_settings": summary["baseline_settings"],
        "metric_config": METRIC_CONFIG,
        "test_rows": len(test),
        "status": "locked_before_test_audio",
        "single_seed_scope": len([n for n in checkpoints if n.startswith("refiner")])
        == 1,
    }
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        previous = read_json(out)
        if {k: v for k, v in previous.items() if k != "created_utc"} != {
            k: v for k, v in record.items() if k != "created_utc"
        }:
            raise ValueError("Existing final lock differs; never replace it")
        return previous
    with out.open("x") as f:
        f.write(canonical(record) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return record


def open_test(lock_path, manifest, campaign, checkpoints=None, settings=None):
    lock = validate_lock(read_json(lock_path), manifest)
    if (
        checkpoints is not None
        and {n: sha(p) for n, p in checkpoints.items()} != lock["checkpoints"]
    ):
        raise ValueError("Final checkpoint mismatch")
    if settings is not None and settings != lock["baseline_settings"]:
        raise ValueError("Final baseline settings mismatch")
    campaign = Path(campaign)
    campaign.mkdir(parents=True, exist_ok=True)
    receipt = campaign / "TEST_CONSUMPTION.json"
    identity = digest(lock)
    if receipt.exists():
        if read_json(receipt)["lock_sha256"] != identity:
            raise ValueError("Test already consumed under a different lock")
    else:
        with receipt.open("x") as f:
            f.write(
                canonical(
                    {
                        "lock_sha256": identity,
                        "opened_utc": now(),
                        "status": "consumed_before_audio",
                        "resume_only_same_lock": True,
                    }
                )
                + "\n"
            )
            f.flush()
            os.fsync(f.fileno())
    return lock
