"""Prospective C4 POOL_TRAIN authority and conservative two-T4 reservations.

No data/model execution. All failed and ambiguous attempts retain their full
server-time reservation. A future authoritative timing correction needs review.
"""
from datetime import datetime, timezone
import fcntl
import json
import math
import os
from pathlib import Path, PurePosixPath

from src.lanes.c4.baselines.dft0_command import derive_dft0, parse_options
from src.lanes.c4.baselines.v33_contract import canonical_hash, digest, require

PHASE = "v33-pool-train"
CAPS = {"E2a": 10, "E3_DFT0_R1": 20}
TOTAL_CAP = 30
ALLOCATED_GPUS = 2
MAX_SESSION_SECONDS = 11 * 3600


def positive_number(value, name):
    require(type(value) in (int, float) and math.isfinite(value) and value > 0,
            "Invalid positive number: " + name)
    return value


def validate_training(contract):
    require(isinstance(contract, dict) and contract.get("schema") == "sc203-c4-training-v1",
            "Missing C4 training delivery")
    require(contract.get("study") == "v33" and contract.get("split") == "POOL_TRAIN"
            and contract.get("official_split") == "train", "Training is POOL_TRAIN only")
    bucket = contract.get("bucket")
    require(bucket in CAPS and contract.get("allocated_gpus") == ALLOCATED_GPUS,
            "Only allocated E2a/E3 DFT0 round1 with both T4s charged")
    for key in ("c2_commit", "c3_commit"):
        digest(contract.get(key), 40)
    for key in ("manifest_sha256", "split_lock_sha256", "mechanics_result_sha256"):
        digest(contract.get(key))
    require(isinstance(contract.get("c2_ack_message"), str)
            and contract["c2_ack_message"].startswith("C2-"), "C2 recipe delivery must be identified")
    hashes = contract.get("c2_file_hashes", {})
    require(isinstance(hashes, dict) and hashes, "No immutable C2 source files")
    for name, value in hashes.items():
        path = PurePosixPath(name)
        require(not path.is_absolute() and ".." not in path.parts
                and path.parts[:4] == ("src", "lanes", "c2", "iad")
                and path.suffix == ".py", "Unexpected C2 source path")
        digest(value)
    require("src/lanes/c2/iad/train.py" in hashes, "C2 training entrypoint not pinned")
    iad_tokens = contract.get("iad_argv")
    dft_tokens = contract.get("dft0_argv")
    require(isinstance(iad_tokens, list) and isinstance(dft_tokens, list)
            and all(isinstance(x, str) for x in iad_tokens+dft_tokens), "Explicit argv required")
    iad, dft = parse_options(iad_tokens), parse_options(dft_tokens)
    require(derive_dft0(iad_tokens, output=dft["--output"]) == dft_tokens,
            "Only --no-x/output may differ from IAD")
    require(iad["--code-commit"] == contract["c2_commit"], "Wrong C2 code commit")
    require(iad["--manifest-sha256"] == contract["manifest_sha256"]
            and iad["--split-lock-sha256"] == contract["split_lock_sha256"], "Wrong C3 data lock")
    require(iad["--latent-source"] == ("oracle" if bucket == "E2a" else "sonic"),
            "Oracle and realistic training must not be interchanged")
    if bucket == 'E3_DFT0_R1':
        digest(contract.get('latent_contract_sha256'))
        require(iad.get('--latent-contract-sha256') == contract['latent_contract_sha256'],
                'Realistic training must bind the native C3 latent contract')
    else:
        require('--latent-contract-sha256' not in iad, 'Oracle E2 recipe must remain unchanged')
    for key in ("--steps", "--frames", "--width", "--accumulation",
                "--save-every", "--session-seconds", "--probe-sources"):
        require(str(int(iad[key])) == iad[key] and int(iad[key]) > 0, "Positive explicit integer: " + key)
    for key in ("--seed", "--halo-frames"):
        require(str(int(iad[key])) == iad[key] and int(iad[key]) >= 0, "Nonnegative explicit integer: " + key)
    require(int(iad["--frames"]) > 2*int(iad["--halo-frames"]), "Empty scored crop")
    require(iad["--precision"] in {"fp32", "fp16"}, "Unknown training precision")
    positive_number(float(iad["--lr"]), "learning rate")
    run_cap = positive_number(float(iad["--run-gpu-hours"]), "C2 run cap")
    require(run_cap <= CAPS[bucket], "C2 recipe exceeds allocated C4 bucket")
    timeout = contract.get("server_timeout_s")
    require(type(timeout) is int and 0 < timeout <= MAX_SESSION_SECONDS,
            "Training must have its own bounded server timeout")
    setup = contract.get("setup_allowance_s")
    require(type(setup) is int and setup >= 180
            and int(iad["--session-seconds"])+setup <= timeout,
            "Server timeout must cover pinned training time plus setup/finalization")
    require(timeout*ALLOCATED_GPUS/3600 <= min(CAPS[bucket], run_cap),
            "Whole session including setup exceeds the matched run cap")
    return contract


def training_authority(manifest):
    contract = validate_training(manifest.get("training_contract"))
    authority = manifest.get("authority", {})
    require(manifest.get("new_test_compute") is False and authority.get("phase") == PHASE
            and authority.get("study") == "v33" and authority.get("split") == "POOL_TRAIN"
            and authority.get("official_split") == "train"
            and authority.get("arm") == "DFT0"
            and authority.get("bucket") == contract["bucket"]
            and authority.get("training_contract_sha256") == canonical_hash(contract),
            "Training authority does not bind the C2/C3 contract")
    require(manifest.get("timeout_s") == contract["server_timeout_s"], "Manifest timeout changed")
    return contract


def session_timeout(manifest, available_hours):
    contract = training_authority(manifest)
    positive_number(available_hours, "actual Kaggle session quota")
    timeout = contract["server_timeout_s"]
    require(timeout <= math.floor(available_hours*3600), "Quota cannot cover the pinned full session")
    return timeout


def reserved_totals(manifests):
    totals = dict.fromkeys(CAPS, 0.0)
    seen = set()
    for row in manifests:
        if row.get("authority", {}).get("phase") != PHASE:
            continue
        reservation = row.get("training_reservation")
        if reservation is None:
            require(row.get("status") == "PREPARED" and not row.get("start_utc")
                    and not row.get("submission_error"), "An attempted training job lacks its reservation")
            continue
        contract = training_authority(row)
        ref = row.get("kernel_ref")
        require(ref and ref not in seen, "Duplicate training reservation ref")
        seen.add(ref)
        charge = contract["server_timeout_s"]*ALLOCATED_GPUS/3600
        require(reservation.get("kernel_ref") == ref and reservation.get("bucket") == contract["bucket"]
                and reservation.get("allocated_gpus") == ALLOCATED_GPUS
                and reservation.get("server_timeout_s") == contract["server_timeout_s"]
                and reservation.get("gpu_hours") == charge
                and reservation.get("basis") == "full_requested_session_times_allocated_gpus",
                "Reservation cannot be reduced using worker time or account quota delta")
        totals[contract["bucket"]] += charge
    require(all(totals[k] <= CAPS[k]+1e-12 for k in CAPS)
            and sum(totals.values()) <= TOTAL_CAP+1e-12, "Existing training reservations exceed allocation")
    return totals


def reserve_training(root, path, manifest, available_hours):
    """Atomic across all C4 accounts; persist before save, never silently refund."""
    root, path = Path(root), Path(path)
    absolute = (root/path).resolve()
    jobs = (root/"outputs/lanes/c4/jobs").resolve()
    require(absolute.parent.parent == jobs and absolute.name == "manifest.json", "Wrong reservation path")
    timeout = session_timeout(manifest, available_hours)
    contract = manifest["training_contract"]
    lock = root/"outputs/lanes/c4/v33_training_budget.lock"
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        current = json.loads(absolute.read_text())
        require(current.get("status") == "PREPARED" and not current.get("training_reservation")
                and current["kernel_ref"] == manifest["kernel_ref"]
                and current["script_sha256"] == manifest["script_sha256"]
                and current.get("training_contract") == contract, "Changed or already-reserved attempt")
        rows = [json.loads(p.read_text()) for p in sorted(jobs.glob("*/manifest.json"))]
        totals = reserved_totals(rows)
        charge = timeout*ALLOCATED_GPUS/3600
        require(totals[contract["bucket"]]+charge <= CAPS[contract["bucket"]]+1e-12
                and sum(totals.values())+charge <= TOTAL_CAP+1e-12, "C4 training budget exhausted")
        stamp = datetime.now(timezone.utc).isoformat()
        manifest["training_reservation"] = dict(
            utc=stamp, kernel_ref=manifest["kernel_ref"], bucket=contract["bucket"],
            server_timeout_s=timeout, allocated_gpus=ALLOCATED_GPUS, gpu_hours=charge,
            basis="full_requested_session_times_allocated_gpus", prior_reserved_gpu_hours=totals,
            failures_and_unknown_acceptance_charged=True)
        manifest["status"], manifest["start_utc"] = "SUBMITTING", stamp
        temporary = absolute.with_suffix(".reservation.tmp")
        with temporary.open("w") as target:
            json.dump(manifest, target, indent=2, allow_nan=False); target.write("\n")
            target.flush(); os.fsync(target.fileno())
        os.replace(temporary, absolute)
    return timeout
