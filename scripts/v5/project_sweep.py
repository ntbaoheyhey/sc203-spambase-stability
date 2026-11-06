"""Estimate the registered sweep and reserve held-out work from measured preflight."""

import argparse
import math
from pathlib import Path

from sonic_refine.common import now, read_json, sha, write_json


def project(preflight, design, remaining, steady=None, b3_reserve=3.0):
    summaries = preflight["summaries"]
    timings = [point for summary in summaries for point in summary["points"]]
    if steady is not None:
        timings += [{"config": point["config"], "timing": point["timing"]}
                    for summary in steady["summaries"] for point in summary["inference_with_metrics_resident"]]
    transformer = {}
    for guided in (False, True):
        transformer[str(guided)] = max(
            record["timing"]["transformer_seconds"] / record["timing"]["transformer_evaluations"]
            for record in timings if (record["config"]["guidance"] > 1) == guided)
    overhead = max((record["timing"]["seconds"] - record["timing"]["transformer_seconds"])
                   / math.ceil(30 / record["config"]["segment_seconds"]) for record in timings)
    metric_seconds = max(summary["metric_seconds"] for summary in summaries)
    if steady is not None:
        metric_seconds = max(record["seconds"] for summary in steady["summaries"]
                             for record in summary["metric_repetitions"][1:])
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
    return {"utc": now(), "decision": "within_cap_conditional_b3" if b2_hours + b3_reserve <= remaining else "projection_exceeds_cap",
            "b2_projected_t4_hours": b2_hours, "b3_worst_selected_pair_reserve_t4_hours": b3_hours,
            "b3_initial_reserve_t4_hours": b3_reserve,
            "remaining_phase_t4_hours": remaining, "projected_remaining_total_t4_hours": b2_hours + b3_reserve,
            "worst_pair_scenario_total_t4_hours": b2_hours + b3_hours,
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
                            "The original 3 T4-hour B3 allocation is conditional until validation locks actual configurations",
                            "The worst-pair scenario separately uses the two most expensive points, three seeds and 128 sources",
                            "Reproject exact B3 cost at CP3; the current authorized phase cap remains mandatory",
                            "Later shard timings must replace this projection before further submission"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--steady", type=Path)
    parser.add_argument("--output-name")
    args = parser.parse_args()
    root = args.root
    active = read_json(root / "b2/active-run.json")
    if active["pending_verification"]:
        raise ValueError("Verify preflight first")
    receipt = root / "b2/verifications/preflight-a1.json"
    ledger = read_json(root / "b2/budget-ledger.json")
    steady = read_json(args.steady) if args.steady else None
    projection = project(read_json(receipt), read_json(root / "b1/b2-design.json"),
                         ledger["remaining_phase_t4_hours"], steady, ledger["b3_reserved_t4_hours_initial"])
    projection["preflight_verification_sha256"] = sha(receipt)
    if args.steady:
        projection["steady_verification_sha256"] = sha(args.steady)
    output_name = args.output_name or ("steady-budget-projection.json" if args.steady else "preflight-budget-projection.json")
    if Path(output_name).name != output_name or not output_name.endswith(".json"):
        raise ValueError("Projection filename must be a single JSON filename")
    path = root / "b2" / output_name
    if path.exists():
        raise ValueError("Preserve the previous budget projection")
    write_json(path, projection)
    ledger["b3_reserved_t4_hours"] = projection["b3_initial_reserve_t4_hours"]
    ledger["projection_sha256"] = sha(path)
    ledger["projection_path"] = str(path)
    write_json(root / "b2/budget-ledger.json", ledger)
    print({key: value for key, value in projection.items() if key not in {"points", "assumptions"}})
