"""Recompute paired metrics and audit learned-metric aggregates from B1 receipts."""

import argparse
from pathlib import Path

import numpy as np

from sonic_panel.b0 import SAMPLES
from sonic_panel.metrics import paired_metrics, frechet_distance
from sonic_refine.common import digest, now, read_json, read_jsonl, sha, write_json
from sonic_refine.data import load_audio


def verify(panel, b0):
    inputs = read_json(panel / "input_manifest.json")
    identity = read_json(panel / "b1-lock.json")
    identity_sha = digest(identity)
    summary = read_json(panel / "summary.json")
    capability = read_json(panel / "capability.json")
    if summary["identity_sha256"] != identity_sha or summary["capability_sha256"] != sha(panel / "capability.json"):
        raise ValueError("B1 summary identity mismatch")
    if identity["inputs_sha256"] != sha(panel / "input_manifest.json"):
        raise ValueError("B1 input manifest changed")
    if identity["code_identity_sha256"] != sha(panel / "code_identity.json"):
        raise ValueError("B1 code identity changed")
    if capability["status"] != "offline_smoke_passed" or summary["n_sources"] != 64:
        raise ValueError("B1 capability or cohort is incomplete")
    for relative, checksum in inputs["files"].items():
        if sha(panel / relative) != checksum:
            raise ValueError("B1 input hash mismatch")
    for relative, checksum in read_json(panel / "code_identity.json")["files"].items():
        if sha(Path(relative)) != checksum:
            raise ValueError(f"Scientific source differs from submitted version for {relative}")
    errors = {key: 0.0 for key in ["mel_ssim", "mr_stft", "lsd", "si_sdr"]}
    records, embeddings = [], {role: [] for role in ["baseline", "input", "target"]}
    b0_receipts = {row["id"]: row for path in b0.glob("clips/same_0/*.json")
                   if (row := read_json(path))["run_id"] == "same_0"}
    overlap = []
    for index, row in enumerate(inputs["rows"]):
        target = load_audio(panel / "audio" / row["id"] / "target.flac")[..., :SAMPLES]
        baseline_path = panel / "baseline" / row["id"] / "audio.npy"
        baseline_receipt = read_json(baseline_path.parent / "receipt.json")
        if (baseline_receipt["identity_sha256"] != identity_sha
                or baseline_receipt["output_sha256"] != sha(baseline_path)):
            raise ValueError("Baseline receipt or waveform changed")
        baseline = np.load(baseline_path, allow_pickle=False)
        if baseline.shape != target.shape or baseline.dtype != np.float32:
            raise ValueError("Invalid baseline waveform")
        if row["id"] in b0_receipts:
            previous = b0_receipts[row["id"]]
            if previous["output_sha256"] != sha(baseline_path):
                raise ValueError("B1 overlapping baseline differs from B0")
            overlap.append(row["id"])
        for role, audio in [("baseline", baseline),
                            ("input", load_audio(panel / "audio" / row["id"] / "input.flac")[..., :SAMPLES]),
                            ("target", target)]:
            record = read_json(panel / "metrics" / role / f"{row['id']}.json")
            embedding_file = panel / "metrics" / role / f"{row['id']}.npy"
            output_sha = (baseline_receipt["output_sha256"] if role == "baseline" else
                          inputs["files"][f"audio/{row['id']}/{'target' if role == 'target' else 'input'}.flac"])
            if (record["identity_sha256"] != identity_sha
                    or record["source_id"] != row["source_id"]
                    or record["id"] != row["id"] or record["role"] != role
                    or record["generation_seed"] != 0
                    or record["output_sha256"] != output_sha
                    or record["input_sha256"] != inputs["files"][f"audio/{row['id']}/input.flac"]
                    or record["target_sha256"] != inputs["files"][f"audio/{row['id']}/target.flac"]
                    or record["recipe_sha256"] != identity["metrics_source_sha256"]
                    or record["embedding_sha256"] != sha(embedding_file)):
                raise ValueError("Per-source metric identity mismatch")
            recomputed = paired_metrics(audio, target)
            for key, value in recomputed.items():
                saved = record["metrics"][key]
                if key == "si_sdr_status" or value is None:
                    if saved != value:
                        raise ValueError("SI-SDR availability changed")
                else:
                    error = abs(saved - value)
                    errors[key] = max(errors[key], error)
                    if error > 1e-7:
                        raise ValueError(f"Paired metric verification failed for {row['id']}/{role}/{key}")
            if (record["metrics"]["pq"] is not None) != capability["pq_available"]:
                raise ValueError("PQ availability differs from capability receipt")
            records.append(record)
            embeddings[role].append(np.load(embedding_file, allow_pickle=False))
        print(f"Verified paired metrics {index + 1}/{len(inputs['rows'])}", flush=True)
    if records != read_jsonl(panel / "per-source-metrics.jsonl"):
        raise ValueError("Aggregate per-source table differs from receipts")
    recomputed_summary = {}
    for role in embeddings:
        values = [row["metrics"] for row in records if row["role"] == role]
        recomputed_summary[role] = {}
        for name in ["mel_ssim", "mr_stft", "lsd", "si_sdr", "pq"]:
            valid = [value[name] for value in values if value[name] is not None]
            recomputed_summary[role][name] = {"mean": float(np.mean(valid)) if valid else None,
                                             "n": len(valid), "missing": len(values) - len(valid)}
            if recomputed_summary[role][name] != summary["roles"][role][name]:
                raise ValueError(f"Aggregate mismatch for {role}/{name}")
        fad = frechet_distance(embeddings[role], embeddings["target"])
        if abs(fad - summary["roles"][role]["fad_clap"]["value"]) > 1e-7:
            raise ValueError("FAD aggregate mismatch")
        recomputed_summary[role]["fad_clap"] = {"value": fad, "n": len(values)}
    if len(inputs["rows"]) != 64 or len(overlap) != 32:
        raise ValueError("Unexpected validation or B0 overlap count")
    files = {str(path.relative_to(panel)): sha(path) for path in sorted(panel.rglob("*"))
             if path.is_file() and path.name != ".writer.lock"}
    return {"utc": now(), "status": "verified", "n_sources": 64,
            "paired_values_recomputed": 64 * 3 * 4, "paired_max_absolute_errors": errors,
            "b0_overlapping_bit_identical_baselines": len(overlap),
            "learned_metrics_verification": "Per-source embedding hashes and FAD/PQ aggregates audited. Model inference executed on offline Kaggle only.",
            "roles": recomputed_summary, "files": files}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--b0", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    if args.receipt.exists():
        raise ValueError("Verification receipt already exists")
    write_json(args.receipt, verify(args.panel, args.b0))
