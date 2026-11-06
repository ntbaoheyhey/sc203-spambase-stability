"""Recompute B0 metrics and summaries from downloaded, hash-verified waveforms."""

import argparse
import importlib.metadata
from pathlib import Path
import statistics

import numpy as np

from sonic_panel.b0 import ALPHAS, PASSES, SAMPLES, summarize, verify_receipt
from sonic_refine.common import now, read_json, sha, write_json
from sonic_refine.data import load_audio
from sonic_refine.metrics import mel_ssim


def verify(out, evidence):
    manifest = read_json(out / "input_manifest.json")
    if sha(evidence / "input_manifest.json") != sha(out / "input_manifest.json"):
        raise ValueError("Remote inputs differ from local selection")
    lock = read_json(evidence / "b0-lock.json")
    rows = manifest["rows"]
    errors = []
    records = []
    for row in rows:
        x = load_audio(out / "audio" / row["id"] / "input.flac")[..., :SAMPLES]
        target = load_audio(out / "audio" / row["id"] / "target.flac")[..., :SAMPLES]
        for filename in ("input.flac", "target.flac"):
            relative = f"audio/{row['id']}/{filename}"
            if sha(out / relative) != manifest["files"][relative]:
                raise ValueError("Local audio hash changed")
        for name, seed in PASSES:
            receipt = evidence / "clips" / name / (row["id"] + ".json")
            record = verify_receipt(evidence, receipt, lock["identity_sha256"])
            if (record["id"], record["source_id"], record["run_id"], record["generation_seed"]) != (
                    row["id"], row["source_id"], name, seed):
                raise ValueError("Clip identity mismatch")
            y = np.load(evidence / record["output_file"], allow_pickle=False)
            errors.append(abs(mel_ssim(y, target) - record["mel_ssim"]))
            if name == "same_0":
                references = {"input": x, "target": target, "baseline": y}
                references.update({f"blend_{a:g}": x + a * (y - x) for a in ALPHAS})
                for key, audio in references.items():
                    errors.append(abs(mel_ssim(audio, target) - record["references"][key]))
            records.append(record)
    if max(errors) > 1e-7:
        raise ValueError("Cross-platform metric recomputation exceeds 1e-7 tolerance")
    run_order = {name: index for index, (name, _) in enumerate(PASSES)}
    source_order = {row["id"]: index for index, row in enumerate(rows)}
    records.sort(key=lambda record: (run_order[record["run_id"]], source_order[record["id"]]))
    reproduced = summarize(records, rows)
    original = read_json(evidence / "summary.json")
    for key, value in reproduced.items():
        if value != original[key]:
            raise ValueError("Summary differs from saved per-source scores")
    stable_sd = {
        "cuda_sd_of_means": statistics.stdev(original["run_means"][name] for name, _ in PASSES[:3]),
        "generation_sd_of_means": statistics.stdev(original["run_means"][name] for name, _ in PASSES[3:]),
    }
    for key, value in stable_sd.items():
        if abs(value - original[key]) > 1e-15:
            raise ValueError("Independent SD computation disagrees")
    verification = {
        "checked_utc": now(), "status": "passed", "n_inferences": len(records),
        "n_input_files": len(manifest["files"]), "recomputed_metric_values": len(errors),
        "max_abs_metric_error": max(errors), "cross_platform_metric_tolerance": 1e-7,
        "independent_sd": stable_sd, "summary_sha256": sha(evidence / "summary.json"),
        "input_manifest_sha256": sha(out / "input_manifest.json"),
        "prereg_sha256": original["prereg_sha256"],
        "packages": {p: importlib.metadata.version(p) for p in ("numpy", "scipy", "librosa", "scikit-image")},
        "files": {str(p.relative_to(evidence)): sha(p) for p in sorted(evidence.rglob("*"))
                  if p.is_file() and p.suffix in (".json", ".jsonl", ".npy")},
    }
    write_json(out / "verification.json", verification)
    print({key: value for key, value in verification.items() if key != "files"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    verify(args.out, args.evidence)
