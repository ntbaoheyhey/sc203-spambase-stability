"""Six fresh baseline passes with immutable per-clip receipts and resumable state."""

import argparse
from collections import Counter
from contextlib import contextmanager
import fcntl
import importlib.metadata
import os
from pathlib import Path
import platform
import time

import numpy as np

from sonic_refine.common import (
    ROOT, canonical, digest, now, read_json, read_jsonl, sha, write_json,
)

PASSES = [("same_0", 0), ("same_1", 0), ("same_2", 0),
          ("seed_203", 203), ("seed_1203", 1203), ("seed_2203", 2203)]
ALPHAS = [0, 0.25, 0.5, 0.75, 1, 1.25]
SAMPLES = 1320960
MANIFEST_SHA = "5017da47d5bd939930e8fa29b2b8dc26b2b3189119ee8739b724ffa9173cc201"


def validation_subset(rows, count):
    if count not in (32, 64):
        raise ValueError("Validation size must be 32 or 64")
    selected = []
    for group in ("Dynamics", "EQ"):
        candidates = [r for r in rows if r["split"] == "validation" and r["group"] == group]
        if any(r["official_split"] != "val" for r in candidates):
            raise ValueError("Validation contains an unofficial role")
        candidates.sort(key=lambda r: digest([5203, "validation", group, r["source_id"]]))
        if len(candidates) < count // 2:
            raise ValueError("Insufficient validation sources")
        selected.extend(candidates[:count // 2])
    if len({r["source_id"] for r in selected}) != count:
        raise ValueError("Repeated source in validation")
    return selected


@contextmanager
def single_writer(out):
    with (out / ".writer.lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def append_event(path, event):
    existing = read_jsonl(path) if path.exists() else []
    matches = [r for r in existing if r["event_id"] == event["event_id"]]
    if matches:
        if matches != [event]:
            raise ValueError("Registry event identity changed")
        return
    with path.open("a") as handle:
        handle.write(canonical(event) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def verify_receipt(out, path, identity_sha):
    record = read_json(path)
    if record["identity_sha256"] != identity_sha:
        raise ValueError("Resume identity differs")
    audio = out / record["output_file"]
    if not audio.resolve().is_relative_to(out.resolve()):
        raise ValueError("Output escaped run directory")
    if sha(audio) != record["output_sha256"]:
        raise ValueError("Corrupt completed output")
    array = np.load(audio, allow_pickle=False)
    if array.shape != (2, SAMPLES) or array.dtype != np.float32 or not np.isfinite(array).all():
        raise ValueError("Invalid completed output")
    if not np.isfinite(record["mel_ssim"]):
        raise ValueError("Nonfinite score")
    return record


def summarize(records, rows):
    expected = {(name, r["id"]) for name, _ in PASSES for r in rows}
    actual = [(r["run_id"], r["id"]) for r in records]
    if len(actual) != len(expected) or set(actual) != expected:
        raise ValueError("B0 requires all six passes on every source")
    lookup = {(r["run_id"], r["id"]): r for r in records}
    means = {name: float(np.mean([lookup[name, row["id"]]["mel_ssim"] for row in rows]))
             for name, _ in PASSES}
    same_sd = float(np.std([means[name] for name, _ in PASSES[:3]], ddof=1))
    seed_sd = float(np.std([means[name] for name, _ in PASSES[3:]], ddof=1))
    reference_names = ["input", "target", "baseline"] + [f"blend_{alpha:g}" for alpha in ALPHAS]
    references = {name: float(np.mean([lookup["same_0", row["id"]]["references"][name]
                                      for row in rows])) for name in reference_names}
    if abs(references["target"] - 1) > 1e-12:
        raise ValueError("Target sanity failed")
    per_source = []
    for row in rows:
        values = [lookup[name, row["id"]] for name, _ in PASSES]
        per_source.append({
            "id": row["id"], "source_id": row["source_id"],
            "same_seed_sd": float(np.std([v["mel_ssim"] for v in values[:3]], ddof=1)),
            "different_seed_sd": float(np.std([v["mel_ssim"] for v in values[3:]], ddof=1)),
            "distinct_output_sha256": len({v["output_sha256"] for v in values}),
        })
    return {
        "schema": "sc203-v5-b0-summary-1", "n_sources": len(rows), "n_inferences": len(records),
        "run_means": means, "cuda_sd_of_means": same_sd, "generation_sd_of_means": seed_sd,
        "noise_threshold_3sd": 3 * max(same_sd, seed_sd), "references": references,
        "copy_input_ge_baseline": references["input"] >= references["baseline"],
        "sources_all_six_bit_identical": sum(r["distinct_output_sha256"] == 1 for r in per_source),
        "per_source_noise": per_source,
        "historical_effect_comparison": {
            str(effect): {"cuda_sd_ratio": effect / same_sd if same_sd > 0 else None,
                          "generation_sd_ratio": effect / seed_sd if seed_sd > 0 else None,
                          "exceeds_3sd": effect > 3 * max(same_sd, seed_sd)}
            for effect in (0.0000125, 0.00063)
        },
        "blend_out_of_range_fraction": {
            f"{alpha:g}": float(np.mean([lookup["same_0", row["id"]]["blend_out_of_range_fraction"][f"{alpha:g}"]
                                        for row in rows])) for alpha in ALPHAS
        },
        "mean_inference_rtf": float(np.mean([r["timing"]["rtf"] for r in records])),
        "total_inference_seconds": float(sum(r["timing"]["seconds"] for r in records)),
    }


def run(args):
    import torch
    from sonic_refine.backend import SonicMaster, baseline_settings
    from sonic_refine.data import load_audio
    from sonic_refine.metrics import mel_ssim
    from sonic_refine.offline_assets import resolve_offline_assets

    started = time.monotonic()
    out = Path(args.out)
    if out.is_absolute() or len(out.parts) < 2 or out.parts[0] != "outputs" or ".." in out.parts:
        raise ValueError("Use a relative outputs/v5_panel_TIMESTAMP directory")
    if not out.parts[1].startswith("v5_panel_"):
        raise ValueError("Run output must have the v5 prefix")
    out.mkdir(parents=True, exist_ok=True)
    prereg = ROOT / "docs/v5/PREREG_v5.md"
    expected_prereg = (ROOT / "docs/v5/PREREG_v5.sha256").read_text().split()[0]
    if sha(prereg) != expected_prereg:
        raise ValueError("Preregistration hash mismatch")
    manifest = ROOT / "configs/kaggle/manifest_research.jsonl"
    if sha(manifest) != MANIFEST_SHA:
        raise ValueError("Historical manifest differs")
    rows = validation_subset(read_jsonl(manifest), 32)
    inputs = read_json(out / "input_manifest.json")
    if inputs["rows"] != rows or inputs["prereg_sha256"] != expected_prereg:
        raise ValueError("Input selection differs from preregistration")
    for name, expected in inputs["files"].items():
        path = out / name
        if not path.resolve().is_relative_to(out.resolve()) or sha(path) != expected:
            raise ValueError("Input hash mismatch")
    version = read_json(out / "code_identity.json")
    for name, expected in version["files"].items():
        if sha(ROOT / name) != expected:
            raise ValueError("Scientific code changed")
    identity = {
        "prereg_sha256": expected_prereg, "input_manifest_sha256": sha(out / "input_manifest.json"),
        "code_identity": version, "settings": baseline_settings(include_noop=False),
        "passes": PASSES, "device": args.device,
    }
    identity_sha = digest(identity)
    with single_writer(out):
        lock = out / "b0-lock.json"
        if lock.exists() and read_json(lock)["identity_sha256"] != identity_sha:
            raise ValueError("Run changed across resume")
        if not lock.exists():
            write_json(lock, {"identity": identity, "identity_sha256": identity_sha, "utc": now()})
        registry = out / "registry.jsonl"
        attempt_id = args.attempt_id
        event_path = out / "attempts" / f"{attempt_id}.json"
        if event_path.exists():
            raise ValueError("Use a fresh attempt ID for each invocation")
        event = {"event_id": attempt_id + "/started", "run_id": attempt_id,
                 "parent_run_id": args.parent_run_id, "commit": version["commit"],
                 "device": args.device, "utc": now(), "status": "started", "identity_sha256": identity_sha}
        write_json(event_path, event)
        append_event(registry, event)
        records = []
        for name, _ in PASSES:
            for row in rows:
                receipt = out / "clips" / name / (row["id"] + ".json")
                if receipt.exists():
                    records.append(verify_receipt(out, receipt, identity_sha))
        done = {(r["run_id"], r["id"]) for r in records}

        def progress(state):
            write_json(out / "progress.json", {
                "phase": "B0", "state": state, "identity_sha256": identity_sha,
                "completed_clips": len(records), "expected_clips": len(rows) * len(PASSES),
                "completed_by_run": dict(Counter(r["run_id"] for r in records)),
                "attempt_id": attempt_id, "utc": now(), "wall_seconds": time.monotonic() - started,
                "last_completed": [records[-1]["run_id"], records[-1]["id"]] if records else None,
            })

        progress("preflight")
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA required for measured B0")
        torch.set_num_threads(2)
        env = {
            "python": platform.python_version(), "torch": torch.__version__, "cuda": torch.version.cuda,
            "cudnn": torch.backends.cudnn.version(),
            "gpus": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
            "packages": {name: importlib.metadata.version(name) for name in
                         ("numpy", "scipy", "librosa", "scikit-image", "diffusers", "transformers", "soundfile")},
        }
        write_json(out / "attempts" / f"{attempt_id}-environment.json", env)
        assets = resolve_offline_assets(runtime=out / "runtime/assets")
        if assets is None:
            raise ValueError("Offline frozen asset manifest required")
        for key in ("checkpoint", "text", "vae"):
            assets[key] = os.path.relpath(assets[key], Path.cwd())
        write_json(out / "assets.json", assets)
        model = SonicMaster(out / "assets.json", device=args.device, seed=0)
        write_json(out / "attempts" / f"{attempt_id}-model.json", {
            "load_audit": model.load_audit, "tf32_matmul": torch.backends.cuda.matmul.allow_tf32,
            "tf32_cudnn": torch.backends.cudnn.allow_tf32, "model_training": model.model.training,
            "setup_seconds": time.monotonic() - started,
        })
        for name, seed in PASSES:
            model.seed = seed
            for row in rows:
                if (name, row["id"]) in done:
                    continue
                if time.monotonic() - started > args.max_seconds - 180:
                    progress("paused_time_budget")
                    append_event(registry, {**event, "event_id": attempt_id + "/paused",
                                           "status": "paused_time_budget", "utc": now(), "completed": len(records)})
                    return
                clip_started = time.monotonic()
                x = load_audio(out / "audio" / row["id"] / "input.flac")
                target = load_audio(out / "audio" / row["id"] / "target.flac")[..., :SAMPLES]
                y, _, _, timing = model(x, row["prompt"])
                if target.shape != y.shape:
                    raise ValueError("Target differs from fixed evaluation support")
                score = mel_ssim(y, target)
                relative = f"clips/{name}/{row['id']}.npy"
                destination = out / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.with_suffix(".tmp").open("wb") as handle:
                    np.save(handle, y, allow_pickle=False)
                    handle.flush()
                    os.fsync(handle.fileno())
                destination.with_suffix(".tmp").replace(destination)
                record = {
                    "identity_sha256": identity_sha, "id": row["id"], "source_id": row["source_id"],
                    "run_id": name, "parent_run_id": attempt_id, "generation_seed": seed,
                    "commit": version["commit"], "device": args.device, "utc": now(),
                    "mel_ssim": score, "timing": timing, "output_file": relative,
                    "output_sha256": sha(destination), "input_sha256": inputs["files"][f"audio/{row['id']}/input.flac"],
                    "target_sha256": inputs["files"][f"audio/{row['id']}/target.flac"],
                }
                if name == "same_0":
                    x = x[..., :SAMPLES]
                    references = {"input": mel_ssim(x, target), "target": mel_ssim(target, target), "baseline": score}
                    fractions = {}
                    for alpha in ALPHAS:
                        blend = x + alpha * (y - x)
                        references[f"blend_{alpha:g}"] = mel_ssim(blend, target)
                        fractions[f"{alpha:g}"] = float(np.mean(np.abs(blend) > 1))
                    if abs(references["target"] - 1) > 1e-12:
                        raise ValueError("Target sanity failed")
                    record.update(references=references, blend_out_of_range_fraction=fractions)
                record["clip_wall_seconds"] = time.monotonic() - clip_started
                write_json(destination.with_suffix(".json"), record)
                records.append(record)
                progress("running")
                print(canonical({"completed": len(records), "run": name, "id": row["id"], "rtf": timing["rtf"]}), flush=True)
        result = summarize(records, rows)
        result.update(identity_sha256=identity_sha, prereg_sha256=expected_prereg)
        write_json(out / "summary.json", result)
        progress("completed_waiting_CP1")
        append_event(registry, {**event, "event_id": attempt_id + "/completed", "status": "completed_waiting_CP1",
                               "utc": now(), "summary_sha256": sha(out / "summary.json"),
                               "wall_seconds": time.monotonic() - started, "completed": len(records)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--parent-run-id")
    parser.add_argument("--max-seconds", type=int, default=2700)
    args = parser.parse_args()
    if not 240 <= args.max_seconds <= 6900:
        parser.error("max-seconds must reserve export time within a two-hour shard")
    if Path(args.attempt_id).name != args.attempt_id or args.attempt_id in (".", ".."):
        parser.error("attempt-id must be a plain name")
    run(args)


if __name__ == "__main__":
    main()
