"""Resumable two-worker panel with immutable per-source evidence."""

import argparse
import json
import os
from pathlib import Path
import time

import numpy as np
import torch

from sonic_panel.b0 import SAMPLES, single_writer
from sonic_panel.b1 import metric_models, pq_score
from sonic_panel.inference import ConfiguredSonicMaster, segments, selected_prompt
from sonic_panel.metrics import paired_metrics, clap_embedding
from sonic_refine.common import canonical, digest, now, read_json, sha, write_json
from sonic_refine.data import load_audio
from sonic_refine.offline_assets import resolve_offline_assets


def record_key(record):
    return record["run_id"] + "/" + record["id"]


def read_carry(path, spec_sha):
    if not path.exists():
        return {}
    carry = read_json(path)
    if carry["spec_sha256"] != spec_sha:
        raise ValueError("Resume sweep specification changed")
    records = carry["records"]
    if len(records) != len({record_key(record) for record in records}):
        raise ValueError("Duplicate completed clip in carry")
    return {record_key(record): record for record in records}


def validate_record(record, row, point, spec_sha):
    if (record["spec_sha256"] != spec_sha or record["source_id"] != row["source_id"]
            or record["id"] != row["id"] or record["run_id"] != point["run_id"]
            or record["config"] != point["config"]
            or record["generation_seed"] != point["generation_seed"]
            or record["config_sha256"] != digest(point["config"])):
        raise ValueError("Completed clip does not match the registered design")


def validate_design(spec):
    rows, points = spec["rows"], spec["runs"]
    phase = spec.get("phase", "b2")
    if phase == "b2":
        if (len(rows) != 64 or len({row["source_id"] for row in rows}) != 64
                or any(row["split"] != "validation" for row in rows)
                or len(points) != 51 or sum(not point["repeat"] for point in points) != 48):
            raise ValueError("Sweep requires the registered 48+3 runs and 64 validation sources")
        return
    if phase != "b3":
        raise ValueError("Unknown registered phase")
    lock_path = Path("run-input/cp3-lock.json")
    if sha(lock_path) != spec["cp3_lock_sha256"]:
        raise ValueError("Held-out scoring requires the verified CP3 selection lock")
    lock = read_json(lock_path)
    if lock["status"] != "verified_selected" or not 1 <= len(lock["selected"]) <= 2:
        raise ValueError("CP3 must select one or two configurations before held-out scoring")
    if spec["baseline_config"] != lock["baseline_config"]:
        raise ValueError("Held-out baseline differs from the locked historical configuration")
    methods = {"baseline": spec["baseline_config"]}
    methods.update({point["run_id"]: point["config"] for point in lock["selected"]})
    expected = {(method, seed) for method in methods for seed in (203, 1203, 2203)}
    actual = {(point["method"], point["generation_seed"]) for point in points}
    if (len(rows) != 128 or len({row["source_id"] for row in rows}) != 128
            or any(row["split"] != "heldout_pending" for row in rows)
            or len({row["id"] for row in rows}) != 128
            or actual != expected or len(points) != len(expected)
            or len({point["run_id"] for point in points}) != len(points)):
        raise ValueError("Held-out requires the locked 128 sources and all three seeds per method")
    if digest(rows) != lock["heldout_rows_sha256"]:
        raise ValueError("Held-out sources differ from the CP3 lock")
    for point in points:
        if (point["config"] != methods[point["method"]]
                or point["config_sha256"] != digest(point["config"])
                or point["repeat"] != (point["method"] == "baseline")):
            raise ValueError("Held-out configuration differs from the validation selection")


def target_embedding(clap, target, target_sha, metric_assets, cache):
    identity = {"target_sha256": target_sha,
                "recipe_sha256": sha(Path("src/sonic_panel/metrics.py")),
                "model_pins_sha256": sha(metric_assets / "model-pins.json")}
    path = cache / ("target-" + digest(identity) + ".npy")
    receipt = path.with_suffix(".json")
    if receipt.exists():
        saved = read_json(receipt)
        if saved["identity"] != identity or saved["sha256"] != sha(path):
            raise ValueError("Held-out target embedding cache changed")
        return np.load(path, allow_pickle=False), path
    with torch.inference_mode():
        embedding = clap_embedding(clap, target)
    np.save(path, embedding, allow_pickle=False)
    write_json(receipt, {"identity": identity, "sha256": sha(path)})
    return embedding, path


def append_registry(path, record, registered):
    key = record_key(record)
    if key in registered:
        if registered[key] != digest(record):
            raise ValueError("Registry conflicts with immutable receipt")
        return
    with path.open("a") as stream:
        stream.write(canonical(record) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    registered[key] = digest(record)


@torch.inference_mode()
def prepare_config_cache(model, audio, prompt, config, input_sha):
    model.use_cache = True
    for start, length, _ in segments(config["segment_seconds"]):
        model.latent(audio, input_sha, start, length)
    prompts = [selected_prompt(prompt, config["prompt"])]
    if config["guidance"] > 1:
        model.encode_cfg(prompts)
    else:
        model.encode_plain(prompts)
    torch.cuda.synchronize()


def run(args):
    started = time.monotonic()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    spec = read_json(args.spec)
    spec_sha = sha(args.spec)
    rows, points = spec["rows"], spec["runs"]
    phase = spec.get("phase", "b2")
    validate_design(spec)
    if sha("run-input/input_manifest.json") != spec["input_manifest_sha256"]:
        raise ValueError("Panel audio manifest differs from its locked specification")
    for path, expected in spec["scientific_files"].items():
        if sha(path) != expected:
            raise ValueError("Scientific recipe changed after the sweep was locked")
    previous_path = out.parent / "previous-carry.json"
    previous = read_carry(previous_path, spec_sha)
    assigned = rows[args.worker::2]
    identity = read_json("run-input/code_identity.json")
    input_manifest = read_json("run-input/input_manifest.json")
    with single_writer(out):
        registry = out / "registry.jsonl"
        registered = {}
        if registry.exists():
            for line in registry.read_text().splitlines():
                record = json.loads(line)
                key = record_key(record)
                if key in registered:
                    raise ValueError("Duplicate registry key")
                registered[key] = digest(record)
        torch.set_num_threads(2)
        torch.backends.cudnn.deterministic = True
        assets = resolve_offline_assets(runtime=args.runtime / f"worker-{args.worker}")
        assets_path = args.runtime / f"assets-{args.worker}.json"
        write_json(assets_path, assets)
        model = ConfiguredSonicMaster(assets_path, out / "cache")
        clap, pq, pq_error = metric_models(args.metric_assets)
        if pq is None:
            raise RuntimeError(f"Previously verified PQ capability unavailable: {pq_error}")
        completed = 0
        new_records = []
        stopped = False
        for point in points:
            for row in assigned:
                key = point["run_id"] + "/" + row["id"]
                folder = out / "clips" / point["run_id"] / row["id"]
                receipt = folder / "receipt.json"
                if key in previous:
                    validate_record(previous[key], row, point, spec_sha)
                    completed += 1
                    continue
                if receipt.exists():
                    record = read_json(receipt)
                    validate_record(record, row, point, spec_sha)
                    for name, expected in record["artifacts"].items():
                        if sha(out.parent / name) != expected:
                            raise ValueError("Current attempt artifact changed")
                    append_registry(registry, record, registered)
                    new_records.append(record)
                    completed += 1
                    continue
                if time.monotonic() - started > args.max_seconds - 180:
                    stopped = True
                    break
                clip_started = time.monotonic()
                input_path = args.audio / row["id"] / "input.flac"
                target_path = args.audio / row["id"] / "target.flac"
                input_sha, target_sha = sha(input_path), sha(target_path)
                for role, actual in [("input", input_sha), ("target", target_sha)]:
                    if actual != input_manifest["files"][f"audio/{row['id']}/{role}.flac"]:
                        raise ValueError("Sweep input audio changed")
                audio = load_audio(input_path)
                target = load_audio(target_path)[:, :SAMPLES]
                model.memory.clear()
                model.seed = point["generation_seed"]
                warm_started = time.monotonic()
                if not point["repeat"]:
                    prepare_config_cache(model, audio, row["prompt"], point["config"], input_sha)
                warm_seconds = time.monotonic() - warm_started
                if point["repeat"]:
                    output, timing = model.repeated_baseline(audio, row["prompt"])
                else:
                    output, timing = model.infer(audio, row["prompt"], point["config"], input_sha)
                folder.mkdir(parents=True, exist_ok=True)
                waveform = folder / "audio.npy"
                np.save(waveform, output, allow_pickle=False)
                output_sha = sha(waveform)
                if phase == "b2" and point["config"] == spec["baseline_config"] and not point["repeat"]:
                    if output_sha != spec["baseline_hashes"][row["id"]]:
                        raise ValueError("Sweep baseline differs from verified B1 waveform")
                metric_started = time.monotonic()
                metrics = paired_metrics(output, target)
                with torch.inference_mode():
                    embedding = clap_embedding(clap, output)
                    metrics["pq"] = pq_score(pq, output)
                reference_embedding = None
                if phase == "b3":
                    reference_embedding, reference_path = target_embedding(
                        clap, target, target_sha, args.metric_assets, out / "cache")
                metric_seconds = time.monotonic() - metric_started
                embedding_path = folder / "embedding.npy"
                np.save(embedding_path, embedding, allow_pickle=False)
                record = {"utc": now(), "attempt_id": out.parent.name,
                          "parent_run_id": spec["parent_run_id"],
                          "parent_carry_sha256": sha(previous_path) if previous_path.exists() else None,
                          "run_id": point["run_id"], "config": point["config"],
                          "config_sha256": point["config_sha256"], "repeat": point["repeat"],
                          "generation_seed": point["generation_seed"], "id": row["id"],
                          "source_id": row["source_id"], "spec_sha256": spec_sha,
                          "commit": identity["commit"], "worker": args.worker,
                          "device": torch.cuda.get_device_name(0),
                          "input_sha256": input_sha, "target_sha256": target_sha,
                          "output_sha256": output_sha, "metrics": metrics,
                          "embedding": embedding.tolist(), "timing": timing,
                          "cache_prepare_seconds": warm_seconds, "metric_seconds": metric_seconds,
                          "wall_seconds": time.monotonic() - clip_started,
                          "artifacts": {str(path.relative_to(out.parent)): sha(path)
                                        for path in (waveform, embedding_path)}}
                if phase == "b3":
                    record.update(method=point["method"], target_embedding=reference_embedding.tolist())
                    record["artifacts"][str(reference_path.relative_to(out.parent))] = sha(reference_path)
                write_json(receipt, record)
                append_registry(registry, record, registered)
                new_records.append(record)
                completed += 1
                write_json(out / "progress.json", {"utc": now(), "stage": "sweep" if phase == "b2" else "heldout",
                           "completed": completed, "expected": len(points) * len(assigned),
                           "new_clips": len(new_records), "latest": key,
                           "wall_seconds": time.monotonic() - started})
                print(f"Worker {args.worker}: {completed}/{len(points) * len(assigned)} {key}", flush=True)
            if stopped:
                break
        write_json(out / "summary.json", {"utc": now(), "status": "partial" if stopped else "complete",
                   "spec_sha256": spec_sha, "worker": args.worker, "completed": completed,
                   "new_clips": len(new_records), "expected": len(points) * len(assigned),
                   "wall_seconds": time.monotonic() - started})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--metric-assets", type=Path, required=True)
    parser.add_argument("--worker", type=int, choices=(0, 1), required=True)
    parser.add_argument("--max-seconds", type=int, required=True)
    run(parser.parse_args())
