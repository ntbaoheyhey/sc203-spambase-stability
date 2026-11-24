"""Offline validation panel with separate immutable inference and metric receipts."""

import argparse
import gc
import importlib.metadata
import os
from pathlib import Path
import time

import numpy as np
import torch

from sonic_panel.b0 import SAMPLES, single_writer
from sonic_panel.metrics import paired_metrics, frechet_distance, clap_embedding, mono_48k
from sonic_refine.backend import SonicMaster
from sonic_refine.common import now, read_json, sha, digest, write_json, write_jsonl, source_digest
from sonic_refine.data import load_audio
from sonic_refine.offline_assets import resolve_offline_assets


def metric_models(asset_root):
    import laion_clap

    pins = read_json(asset_root / "model-pins.json")
    checkpoints = {pin["repo"]: asset_root / pin["path"] for pin in pins if "filename" in pin}
    for pin in pins:
        if "sha256" in pin and sha(asset_root / pin["path"]) != pin["sha256"]:
            raise ValueError("Metric checkpoint hash mismatch")
    clap = laion_clap.CLAP_Module(enable_fusion=False, amodel="HTSAT-base", device="cuda:0")
    clap.load_ckpt(str(checkpoints["lukewys/laion_clap"]), verbose=False)
    clap.eval().requires_grad_(False)
    pq = None
    pq_error = None
    try:
        from audiobox_aesthetics.infer import initialize_predictor

        # The official pinned checkpoint predates PyTorch's weights-only default.
        os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
        pq = initialize_predictor(str(checkpoints["facebook/audiobox-aesthetics"]))
        pq.model.precision = torch.float32
        pq.model.enable_autocast = False
        pq.model.eval().requires_grad_(False)
    except Exception as exc:
        pq_error = {"error": type(exc).__name__, "message": str(exc)}
    finally:
        os.environ.pop("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", None)
    return clap, pq, pq_error


def pq_score(predictor, audio):
    if predictor is None:
        return None
    waveform = torch.from_numpy(mono_48k(audio)).unsqueeze(0)
    score = float(predictor.forward([{"path": waveform, "sample_rate": 48000}])[0]["PQ"])
    if not np.isfinite(score):
        raise ValueError("Nonfinite Audiobox PQ")
    return score


def progress(out, phase, completed, expected):
    write_json(out / "progress.json", {"utc": now(), "phase": phase,
               "completed": completed, "expected": expected})


def run(args):
    started = time.monotonic()
    out = args.out
    if out.is_absolute() or out.parts[0] != "outputs" or ".." in out.parts:
        raise ValueError("Use a relative v5 output directory")
    out.mkdir(parents=True, exist_ok=True)
    expected_prereg = Path("docs/v5/PREREG_v5.sha256").read_text().split()[0]
    if sha(Path("docs/v5/PREREG_v5.md")) != expected_prereg:
        raise ValueError("Preregistration hash mismatch")
    inputs = read_json(out / "input_manifest.json")
    rows = inputs["rows"]
    if len(rows) != 64 or len({row["source_id"] for row in rows}) != 64 or any(row["split"] != "validation" for row in rows):
        raise ValueError("B1 requires 64 unique validation sources")
    identity = {"inputs_sha256": sha(out / "input_manifest.json"),
                "prereg_sha256": sha(Path("docs/v5/PREREG_v5.md")),
                "runner_sha256": sha(Path(__file__)),
                "metrics_source_sha256": sha(Path("src/sonic_panel/metrics.py")),
                "frozen_source_sha256": source_digest(),
                "code_identity_sha256": sha(out / "code_identity.json"),
                "offline_assets_sha256": sha(args.metric_assets / "manifest.json")}
    identity_sha = digest(identity)
    with single_writer(out):
        lock = out / "b1-lock.json"
        if lock.exists() and read_json(lock) != identity:
            raise ValueError("B1 resume identity changed")
        write_json(lock, identity)
        for relative, checksum in inputs["files"].items():
            if sha(out / relative) != checksum:
                raise ValueError("B1 input audio hash mismatch")
        torch.set_num_threads(2)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        clap, pq, pq_error = metric_models(args.metric_assets)
        fixture = np.random.default_rng(9206).normal(0, 0.03, size=(2, 44100)).astype(np.float32)
        with torch.inference_mode():
            fixture_embedding = clap_embedding(clap, fixture)
            try:
                fixture_pq = pq_score(pq, fixture)
            except Exception as exc:
                pq_error = {"error": type(exc).__name__, "message": str(exc)}
                pq, fixture_pq = None, None
        sanity = paired_metrics(fixture, fixture)
        if sanity["mel_ssim"] != 1 or sanity["mr_stft"] != 0 or sanity["lsd"] != 0:
            raise ValueError("Offline metric sanity failed")
        if frechet_distance(np.stack([fixture_embedding] * 3), np.stack([fixture_embedding] * 3)) > 1e-7:
            raise ValueError("Offline FAD target sanity failed")
        capability = {"utc": now(), "status": "offline_smoke_passed", **identity,
                      "pq_available": pq is not None, "pq_error": pq_error, "pq_precision": "float32",
                      "pq_fixture": fixture_pq, "paired_fixture": sanity,
                      "clap_dimension": len(fixture_embedding),
                      "model_pins": read_json(args.metric_assets / "model-pins.json"),
                      "devices": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
                      "packages": {name: importlib.metadata.version(name) for name in
                                   ["numpy", "scipy", "librosa", "scikit-image", "torch", "torchaudio",
                                    "laion-clap", "audiobox-aesthetics", "transformers", "safetensors"]}}
        capability_path = out / "capability.json"
        if capability_path.exists():
            previous = read_json(capability_path)
            if any(previous[key] != capability[key] for key in
                   ["pq_available", "packages", "clap_dimension", "model_pins", *identity]):
                raise ValueError("Offline capability changed during resume")
        else:
            write_json(capability_path, capability)
        del clap, pq
        gc.collect()
        torch.cuda.empty_cache()

        assets = resolve_offline_assets(runtime=out / "runtime")
        write_json(out / "frozen-assets.json", assets)
        model = SonicMaster(out / "frozen-assets.json", device="cuda:0", seed=0)
        transformer_events = []

        def start_transformer(module, inputs):
            event = torch.cuda.Event(enable_timing=True)
            event.record()
            transformer_events.append([event])

        def end_transformer(module, inputs, output):
            event = torch.cuda.Event(enable_timing=True)
            event.record()
            transformer_events[-1].append(event)

        start_hook = model.model.transformer.register_forward_pre_hook(start_transformer)
        end_hook = model.model.transformer.register_forward_hook(end_transformer)
        for index, row in enumerate(rows):
            if time.monotonic() - started > args.max_seconds:
                raise TimeoutError("B1 soft session limit reached, retain receipts for resume")
            folder = out / "baseline" / row["id"]
            folder.mkdir(parents=True, exist_ok=True)
            receipt = folder / "receipt.json"
            if receipt.exists():
                record = read_json(receipt)
                if record["identity_sha256"] != identity_sha or sha(folder / "audio.npy") != record["output_sha256"]:
                    raise ValueError("B1 baseline receipt changed")
            else:
                audio = load_audio(out / "audio" / row["id"] / "input.flac")
                transformer_events.clear()
                baseline, _, _, timing = model(audio, row["prompt"])
                timing["transformer_seconds"] = sum(start.elapsed_time(end) for start, end in transformer_events) / 1000
                timing["transformer_evaluations"] = len(transformer_events)
                np.save(folder / "audio.npy", baseline, allow_pickle=False)
                record = {"id": row["id"], "source_id": row["source_id"], "identity_sha256": identity_sha,
                          "output_sha256": sha(folder / "audio.npy"), "timing": timing,
                          "generation_seed": 0, "utc": now()}
                write_json(receipt, record)
            progress(out, "baseline", index + 1, len(rows))
        start_hook.remove()
        end_hook.remove()
        del model
        gc.collect()
        torch.cuda.empty_cache()
        clap, pq, current_pq_error = metric_models(args.metric_assets)
        if not capability["pq_available"]:
            pq = None
        elif pq is None:
            raise RuntimeError(f"PQ capability changed during B1: {current_pq_error}")
        records = []
        embeddings = {role: [] for role in ["baseline", "input", "target"]}
        for index, row in enumerate(rows):
            target = load_audio(out / "audio" / row["id"] / "target.flac")[..., :SAMPLES]
            audio_by_role = {
                "baseline": np.load(out / "baseline" / row["id"] / "audio.npy", allow_pickle=False),
                "input": load_audio(out / "audio" / row["id"] / "input.flac")[..., :SAMPLES],
                "target": target,
            }
            for role, audio in audio_by_role.items():
                artifact = (out / "baseline" / row["id"] / "audio.npy" if role == "baseline" else
                            out / "audio" / row["id"] / ("target.flac" if role == "target" else "input.flac"))
                artifact_hash = sha(artifact)
                if time.monotonic() - started > args.max_seconds:
                    raise TimeoutError("B1 metric session limit reached, retain receipts for resume")
                folder = out / "metrics" / role
                folder.mkdir(parents=True, exist_ok=True)
                receipt = folder / f"{row['id']}.json"
                embedding_file = folder / f"{row['id']}.npy"
                if receipt.exists():
                    record = read_json(receipt)
                    if (record["identity_sha256"] != identity_sha
                            or record["output_sha256"] != artifact_hash
                            or sha(embedding_file) != record["embedding_sha256"]):
                        raise ValueError("B1 metric receipt changed")
                    embedding = np.load(embedding_file, allow_pickle=False)
                else:
                    metrics = paired_metrics(audio, target)
                    with torch.inference_mode():
                        embedding = clap_embedding(clap, audio)
                        metrics["pq"] = pq_score(pq, audio)
                    np.save(embedding_file, embedding, allow_pickle=False)
                    record = {"id": row["id"], "source_id": row["source_id"], "role": role,
                              "identity_sha256": identity_sha, "metrics": metrics,
                              "generation_seed": 0, "config": "Euler_10_guidance_1_original_30s",
                              "input_sha256": inputs["files"][f"audio/{row['id']}/input.flac"],
                              "target_sha256": inputs["files"][f"audio/{row['id']}/target.flac"],
                              "output_sha256": artifact_hash,
                              "recipe_sha256": identity["metrics_source_sha256"],
                              "embedding_sha256": sha(embedding_file), "utc": now()}
                    write_json(receipt, record)
                records.append(record)
                embeddings[role].append(embedding)
                progress(out, "metrics", len(records), len(rows) * 3)
        summary = {}
        for role in embeddings:
            values = [record["metrics"] for record in records if record["role"] == role]
            summary[role] = {}
            for name in ["mel_ssim", "mr_stft", "lsd", "si_sdr", "pq"]:
                valid = [value[name] for value in values if value[name] is not None]
                summary[role][name] = {"mean": float(np.mean(valid)) if valid else None,
                                       "n": len(valid), "missing": len(values) - len(valid)}
            summary[role]["fad_clap"] = {"value": frechet_distance(embeddings[role], embeddings["target"]),
                                          "n": len(values)}
        write_jsonl(out / "per-source-metrics.jsonl", records)
        write_json(out / "summary.json", {"status": "completed_pending_verification", "roles": summary,
                   "n_sources": len(rows), "wall_seconds": time.monotonic() - started,
                   "identity_sha256": identity_sha, "capability_sha256": sha(out / "capability.json")})
        progress(out, "completed_pending_verification", len(records), len(rows) * 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--metric-assets", type=Path, required=True)
    parser.add_argument("--max-seconds", type=int, default=3000)
    run(parser.parse_args())
