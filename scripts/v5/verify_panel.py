"""Verify preflight or sweep artifacts, recomputing every new paired metric."""

import argparse
import hashlib
from pathlib import Path
import zipfile

import numpy as np

from sonic_panel.b0 import SAMPLES
from sonic_panel.b2 import record_key, validate_record
from sonic_panel.metrics import paired_metrics
from sonic_refine.common import now, read_json, read_jsonl, sha, write_json
from sonic_refine.data import load_audio


def verify(root, active, phase="b2"):
    evidence = Path(active["evidence"])
    attempt = active["attempt_id"]
    if (evidence / "failure.json").exists():
        raise ValueError("Attempt failed. Inspect preserved failure and worker logs before accepting evidence")
    submission = root / "submissions" / active["kernel"].split("/")[-1]
    build = read_json(submission / "build.json")
    if sha(submission / "bundle.zip") != build["bundle_sha256"]:
        raise ValueError("Submitted bundle changed")
    identity = read_json(evidence / "code_identity.json")
    if identity != read_json(submission / "code_identity.json"):
        raise ValueError("Run source identity differs from the submitted manifest")
    with zipfile.ZipFile(submission / "bundle.zip") as archive:
        for name, expected in identity["files"].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError("Submitted scientific source differs from run receipt")
        spec_data = archive.read("run-input/spec.json")
    if hashlib.sha256(spec_data).hexdigest() != build["spec_sha256"]:
        raise ValueError("Submitted specification changed")
    if identity["commit"] != build["commit"]:
        raise ValueError("Code commit identity mismatch")
    result = {"utc": now(), "attempt_id": attempt, "status": "verified",
              "commit": identity["commit"], "spec_sha256": build["spec_sha256"],
              "session": read_json(evidence / "session.json")}
    if attempt.startswith("preflight"):
        summaries = [read_json(evidence / f"worker-{worker}/summary.json") for worker in range(2)]
        for worker, summary in enumerate(summaries):
            if (summary["status"] != "passed" or summary["spec_sha256"] != build["spec_sha256"]
                    or not summary["baseline_matches_b1"] or not summary["co_resident_metrics_passed"]):
                raise ValueError("Preflight checks incomplete")
            for record in summary["points"]:
                path = evidence / f"worker-{worker}" / (record["run_id"] + ".npy")
                hashes = [sha(path), record["output_sha256"], record["reference_sha256"],
                          record["reloaded_sha256"]]
                if len(set(hashes)) != 1 or not record["cache_bit_identical"]:
                    raise ValueError("Preflight cache equivalence failed")
                audio = np.load(path, allow_pickle=False)
                if audio.shape != (2, SAMPLES) or audio.dtype != np.float32 or not np.isfinite(audio).all():
                    raise ValueError("Invalid preflight output")
        result.update(kind="preflight", summaries=summaries,
                      checks=sum(len(summary["points"]) for summary in summaries))
    else:
        spec_path = root / phase / ("sweep-spec.json" if phase == "b2" else "heldout-spec.json")
        spec = read_json(spec_path)
        if sha(spec_path) != build["spec_sha256"]:
            raise ValueError("Current sweep lock differs from submitted specification")
        for name, expected in spec["scientific_files"].items():
            if sha(name) != expected:
                raise ValueError("Current scientific recipe differs from the sweep lock")
        carry = read_json(evidence / "b2-carry.json")
        if (carry["spec_sha256"] != build["spec_sha256"]
                or carry["expected"] != len(spec["rows"]) * len(spec["runs"])):
            raise ValueError("Cumulative carry specification or clip total changed")
        previous_path = evidence / "previous-carry.json"
        if build.get("resume_sha256") is not None and sha(previous_path) != build["resume_sha256"]:
            raise ValueError("Previous carry differs from the verified resume input")
        previous = read_json(evidence / "previous-carry.json") if (evidence / "previous-carry.json").exists() else {"records": []}
        records = {record_key(record): record for record in carry["records"]}
        if len(records) != len(carry["records"]) or carry["completed"] != len(records):
            raise ValueError("Duplicate or incomplete carry records")
        for record in previous["records"]:
            if records.get(record_key(record)) != record:
                raise ValueError("Previous completed clip was removed or changed")
        rows = {row["id"]: row for row in spec["rows"]}
        points = {point["run_id"]: point for point in spec["runs"]}
        previous_keys = {record_key(record) for record in previous["records"]}
        for key, record in records.items():
            validate_record(record, rows[record["id"]], points[record["run_id"]], build["spec_sha256"])
            if key not in previous_keys and record["attempt_id"] != attempt:
                raise ValueError("Unrecognized provenance in cumulative carry")
        errors = {name: 0.0 for name in ("mel_ssim", "mr_stft", "lsd", "si_sdr")}
        new = [record for record in records.values() if record["attempt_id"] == attempt]
        checks_root = root / phase / "verification-checks" / attempt
        for index, record in enumerate(new):
            validate_record(record, rows[record["id"]], points[record["run_id"]], build["spec_sha256"])
            folder = evidence / f"worker-{record['worker']}/clips" / record["run_id"] / record["id"]
            receipt = folder / "receipt.json"
            if read_json(receipt) != record:
                raise ValueError("Carry differs from original clip receipt")
            for name, expected in record["artifacts"].items():
                if sha(evidence / name) != expected:
                    raise ValueError("Clip artifact hash mismatch")
            embedding = np.load(folder / "embedding.npy", allow_pickle=False)
            if not np.array_equal(embedding, record["embedding"]) or not np.isfinite(embedding).all():
                raise ValueError("Embedding differs from carry")
            audio_folder = root / "b1/download/outputs" / root.name / "b1/panel/audio" / record["id"]
            if phase == "b3":
                audio_folder = root / "b1/heldout-audio" / record["id"]
                if (record["method"] != points[record["run_id"]]["method"]
                        or len(record["target_embedding"]) != len(record["embedding"])):
                    raise ValueError("Held-out method or target embedding identity changed")
                target_files = [name for name in record["artifacts"]
                                if Path(name).name.startswith("target-") and name.endswith(".npy")]
                if len(target_files) != 1 or not np.array_equal(
                        np.load(evidence / target_files[0], allow_pickle=False), record["target_embedding"]):
                    raise ValueError("Held-out target embedding differs from carry")
            if sha(audio_folder / "input.flac") != record["input_sha256"]:
                raise ValueError("Input audio hash mismatch")
            target_path = audio_folder / "target.flac"
            if sha(target_path) != record["target_sha256"]:
                raise ValueError("Target hash mismatch")
            check_path = checks_root / record["run_id"] / (record["id"] + ".json")
            if check_path.exists():
                check = read_json(check_path)
                if (check["receipt_sha256"] != sha(receipt)
                        or check["metric_recipe_sha256"] != sha(Path("src/sonic_panel/metrics.py"))):
                    raise ValueError("Previously verified clip receipt changed")
            else:
                target = load_audio(target_path)[:, :SAMPLES]
                audio = np.load(folder / "audio.npy", allow_pickle=False)
                if audio.shape != (2, SAMPLES) or audio.dtype != np.float32:
                    raise ValueError("Invalid sweep waveform")
                measured = paired_metrics(audio, target)
                differences = {}
                for name, value in measured.items():
                    saved = record["metrics"][name]
                    if name == "si_sdr_status" or value is None:
                        if saved != value:
                            raise ValueError("SI-SDR status differs")
                    else:
                        differences[name] = abs(value - saved)
                        if differences[name] > 1e-7:
                            raise ValueError(f"Paired metric mismatch for {record_key(record)}/{name}")
                check = {"utc": now(), "receipt_sha256": sha(receipt), "errors": differences,
                         "metric_recipe_sha256": sha(Path("src/sonic_panel/metrics.py"))}
                write_json(check_path, check)
            for name, error in check["errors"].items():
                errors[name] = max(errors[name], error)
            if (index + 1) % 32 == 0:
                print(f"Verified {index + 1}/{len(new)} clips", flush=True)
        registry_records = [record for worker in range(2)
                            if (evidence / f"worker-{worker}/registry.jsonl").exists()
                            for record in read_jsonl(evidence / f"worker-{worker}/registry.jsonl")]
        if sorted(registry_records, key=record_key) != sorted(new, key=record_key):
            raise ValueError("Append-only registry differs from completed receipts")
        result.update(kind="sweep" if phase == "b2" else "heldout", completed=carry["completed"], new_clips=len(new),
                      paired_values_recomputed=4 * len(new), paired_max_absolute_errors=errors,
                      carry_sha256=sha(evidence / "b2-carry.json"),
                      learned_metrics_verification="Embedding hashes and recorded scores audited. Model inference ran offline on Kaggle.")
    result["files"] = {str(path.relative_to(evidence)): sha(path)
                       for path in sorted(evidence.rglob("*")) if path.is_file()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--phase", choices=("b2", "b3"), default="b2")
    args = parser.parse_args()
    active_path = args.root / args.phase / "active-run.json"
    active = read_json(active_path)
    receipt = args.root / args.phase / "verifications" / (active["attempt_id"] + ".json")
    if receipt.exists():
        raise ValueError("Immutable verification receipt already exists")
    result = verify(args.root, active, args.phase)
    write_json(receipt, result)
    active.update(pending_verification=False, verification_sha256=sha(receipt), verification=str(receipt))
    write_json(active_path, active)
    print({key: value for key, value in result.items() if key not in {"files", "summaries"}})
