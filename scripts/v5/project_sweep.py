"""Estimate the registered sweep and reserve held-out work from measured preflight."""

import argparse
import math
from pathlib import Path

from sonic_refine.common import now, read_json, sha, write_json


def project(preflight, design, remaining):
    summaries = preflight["summaries"]
    timings = [point for summary in summaries for point in summary["points"]]
    transformer = {}
    for guided in (False, True):
        transformer[str(guided)] = max(
            record["timing"]["transformer_seconds"] / record["timing"]["transformer_evaluations"]
            for record in timings if (record["config"]["guidance"] > 1) == guided)
    overhead = max((record["timing"]["seconds"] - record["timing"]["transformer_seconds"])
                   / math.ceil(30 / record["config"]["segment_seconds"]) for record in timings)
    metric_seconds = max(summary["metric_seconds"] for summary in summaries)
    baseline_seconds = max(summary["baseline_timing"]["seconds"] for summary in summaries)
    warm_seconds = max(summary["cache_warm_seconds"] for summary in summaries)
    points = []
    for run in design["runs"]:
        config = run["config"]
        segment_count = math.ceil(30 / config["segment_seconds"])
        evaluations = config["steps"] * (4 if config["solver"] == "rk4" else 1) * segment_count
        inference = (baseline_seconds if run["repeat"] else
                     transformer[str(config["guidance"] > 1)] * evaluations + overhead * segment_count)
        points.append({"run_id": run["run_id"], "repeat": run["repeat"],
                       "config": config, "inference_seconds_per_source": inference,
                       "metric_seconds_per_source": metric_seconds})
    # Use the slower measured worker, include initial caches, disk reloads and a 25% margin.
    inference_seconds = 64 * sum(point["inference_seconds_per_source"] for point in points)
    metrics = 64 * len(points) * metric_seconds
    cache_seconds = 64 * warm_seconds + 64 * len(points) * 0.25
    work_hours = 1.25 * (inference_seconds + metrics + cache_seconds) / 3600
    measured_work = max(summary["baseline_timing"]["seconds"] + summary["cache_warm_seconds"]
                        + summary["metric_seconds"]
                        + sum(point[name]["seconds"] for point in summary["points"]
                              for name in ("reference_timing", "timing", "reloaded_timing"))
                        for summary in summaries)
    setup_per_shard = max(0.20, 2 * (preflight["session"]["wall_seconds"] - measured_work) / 3600)
    shards = max(1, math.ceil(work_hours / 3.4))
    b2_hours = work_hours + shards * setup_per_shard
    slowest = sorted((point["inference_seconds_per_source"] for point in points if not point["repeat"]),
                     reverse=True)[:2]
    b3_work = 128 * 3 * (baseline_seconds + sum(slowest) + 3 * metric_seconds)
    b3_cache = 128 * warm_seconds
    b3_hours = 1.25 * (b3_work + b3_cache) / 3600
    b3_hours += max(1, math.ceil(b3_hours / 3.4)) * setup_per_shard
    return {"utc": now(), "decision": "within_phase_cap" if b2_hours + b3_hours <= remaining else "projection_exceeds_cap",
            "b2_projected_t4_hours": b2_hours, "b3_worst_selected_pair_reserve_t4_hours": b3_hours,
            "remaining_phase_t4_hours": remaining, "projected_remaining_total_t4_hours": b2_hours + b3_hours,
            "measured_transformer_seconds_per_evaluation": transformer,
            "measured_overhead_seconds_per_segment": overhead, "measured_metric_seconds": metric_seconds,
            "baseline_full_seconds": baseline_seconds, "all_cache_warm_seconds": warm_seconds,
            "setup_t4_hours_per_shard": setup_per_shard,
            "estimated_b2_shards": shards, "points": points,
            "assumptions": ["Slowest observed worker and timing per guidance branch apply across validation sources",
                            "Inference throughput is linear in transformer evaluations and segment count",
                            "Preflight checks metric inference with both model families resident; the first sweep clips check inference peak memory with metrics resident",
                            "Cache preparation cost measured on two sources applies to all sources",
                            "A quarter-second allowance per clip covers disk cache reload",
                            "25 percent work margin and measured setup overhead with a minimum 0.20 T4-hours per shard",
                            "Held-out reserve uses the two most expensive distinct points, three seeds and 128 sources",
                            "Later shard timings must replace this projection before further submission"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    args = parser.parse_args()
    root = args.root
    active = read_json(root / "b2/active-run.json")
    if active["pending_verification"]:
        raise ValueError("Verify preflight first")
    receipt = Path(active["verification"])
    ledger = read_json(root / "b2/budget-ledger.json")
    projection = project(read_json(receipt), read_json(root / "b1/b2-design.json"), ledger["remaining_phase_t4_hours"])
    projection["preflight_verification_sha256"] = sha(receipt)
    write_json(root / "b2/preflight-budget-projection.json", projection)
    ledger["b3_reserved_t4_hours"] = projection["b3_worst_selected_pair_reserve_t4_hours"]
    ledger["projection_sha256"] = sha(root / "b2/preflight-budget-projection.json")
    write_json(root / "b2/budget-ledger.json", ledger)
    print({key: value for key, value in projection.items() if key not in {"points", "assumptions"}})
