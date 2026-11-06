"""Verify frozen configuration support, cache equivalence and metric residency."""

import argparse
import hashlib
import io
from pathlib import Path
import time

import numpy as np
import torch

from sonic_panel.b0 import SAMPLES
from sonic_panel.b1 import metric_models, pq_score
from sonic_panel.inference import ConfiguredSonicMaster
from sonic_panel.metrics import clap_embedding, paired_metrics
from sonic_refine.common import now, read_json, sha, write_json
from sonic_refine.data import load_audio
from sonic_refine.offline_assets import resolve_offline_assets


def array_file_hash(array):
    stream = io.BytesIO()
    np.save(stream, array, allow_pickle=False)
    return hashlib.sha256(stream.getvalue()).hexdigest()


def main(args):
    started = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=True)
    spec = read_json(args.spec)
    row = spec["rows"][args.worker]
    input_path = args.audio / row["id"] / "input.flac"
    audio = load_audio(input_path)
    input_sha = sha(input_path)
    torch.set_num_threads(2)
    assets = resolve_offline_assets(runtime=args.runtime / f"worker-{args.worker}")
    assets_path = args.runtime / f"assets-{args.worker}.json"
    write_json(assets_path, assets)
    model = ConfiguredSonicMaster(assets_path, args.out / "cache")
    baseline, baseline_timing = model.repeated_baseline(audio, row["prompt"])
    if array_file_hash(baseline) != spec["baseline_hashes"][row["id"]]:
        raise ValueError("Preflight baseline differs from verified B1")
    warm_started = time.monotonic()
    model.warm(audio, row["prompt"], input_sha)
    warm_seconds = time.monotonic() - warm_started
    records = []
    for point in spec["points"]:
        config = point["config"]
        reference, reference_timing = model.infer(audio, row["prompt"], config, input_sha, use_cache=False)
        cached, timing = model.infer(audio, row["prompt"], config, input_sha)
        model.memory.clear()
        reloaded, reloaded_timing = model.infer(audio, row["prompt"], config, input_sha)
        if not np.array_equal(reference, cached) or not np.array_equal(cached, reloaded):
            raise ValueError(f"Cache changes output for {point['run_id']}")
        if config == {"steps": 10, "guidance": 1, "solver": "Euler",
                      "prompt": "original", "segment_seconds": 30}:
            if not np.array_equal(baseline, cached):
                raise ValueError("Configured baseline differs from historical adapter")
        path = args.out / f"{point['run_id']}.npy"
        np.save(path, cached, allow_pickle=False)
        record = {"utc": now(), "source_id": row["source_id"], "id": row["id"],
                  "run_id": point["run_id"], "config": config, "input_sha256": input_sha,
                  "output_sha256": sha(path), "reference_sha256": array_file_hash(reference),
                  "reloaded_sha256": array_file_hash(reloaded), "cache_bit_identical": True,
                  "timing": timing, "reference_timing": reference_timing,
                  "reloaded_timing": reloaded_timing}
        write_json(path.with_suffix(".json"), record)
        records.append(record)
        write_json(args.out / "progress.json", {"utc": now(), "stage": "preflight",
                   "completed": len(records), "expected": len(spec["points"])})
        print(f"Preflight worker {args.worker}: {len(records)}/{len(spec['points'])}", flush=True)
    clap, pq, pq_error = metric_models(args.metric_assets)
    if pq is None:
        raise RuntimeError(f"B1 PQ capability could not be reproduced: {pq_error}")
    previous = spec["baseline_metrics"][row["id"]]
    previous_embedding = np.asarray(previous["embedding"])
    target = load_audio(args.audio / row["id"] / "target.flac")[:, :SAMPLES]
    metric_records = []
    for repetition in range(args.metric_repetitions):
        metric_started = time.monotonic()
        paired = paired_metrics(baseline, target)
        paired_seconds = time.monotonic() - metric_started
        learned_started = time.monotonic()
        with torch.inference_mode():
            embedding = clap_embedding(clap, baseline)
            quality = pq_score(pq, baseline)
        if np.max(np.abs(embedding - previous_embedding)) > 1e-7 or abs(quality - previous["pq"]) > 1e-5:
            raise ValueError("Co-resident learned metrics differ from B1")
        for name in ("mel_ssim", "mr_stft", "lsd", "si_sdr"):
            if abs(paired[name] - previous[name]) > 1e-7:
                raise ValueError("Preflight paired metric differs from B1")
        metric_records.append({"repetition": repetition, "paired_seconds": paired_seconds,
                               "learned_seconds": time.monotonic() - learned_started,
                               "seconds": time.monotonic() - metric_started,
                               "metrics": {**paired, "pq": quality}})
    resident_records = []
    for point in spec["points"]:
        output, timing = model.infer(audio, row["prompt"], point["config"], input_sha)
        if array_file_hash(output) != sha(args.out / f"{point['run_id']}.npy"):
            raise ValueError("Metric model residency changes inference output")
        resident_records.append({"run_id": point["run_id"], "config": point["config"], "timing": timing})
    write_json(args.out / "summary.json", {"utc": now(), "status": "passed",
               "worker": args.worker, "device": torch.cuda.get_device_name(0),
               "row_id": row["id"], "spec_sha256": sha(args.spec), "cache_warm_seconds": warm_seconds,
               "baseline_timing": baseline_timing, "baseline_matches_b1": True,
               "cached_and_disk_reloaded_outputs_match": True, "co_resident_metrics_passed": True,
               "clap_max_absolute_error": float(np.max(np.abs(embedding - previous_embedding))),
               "pq_absolute_error": abs(quality - previous["pq"]), "points": records,
               "metric_seconds": metric_records[0]["seconds"], "metric_repetitions": metric_records,
               "inference_with_metrics_resident": resident_records,
               "wall_seconds": time.monotonic() - started})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--metric-assets", type=Path, required=True)
    parser.add_argument("--worker", type=int, choices=(0, 1), required=True)
    parser.add_argument("--metric-repetitions", type=int, default=1)
    main(parser.parse_args())
