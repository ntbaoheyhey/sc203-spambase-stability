"""Estimate the registered sweep and reserve held-out work from measured preflight."""

import argparse
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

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


def upper_mean(values):
    return mean(values) + (2 * stdev(values) / math.sqrt(len(values)) if len(values) > 1 else 0)


def project_remaining(initial, spec, carry, sessions, remaining, reserve):
    """Project only pending clips using verified timing and allocated-worker imbalance."""
    grouped = defaultdict(list)
    completed = set()
    worker_by_id = {row["id"]: index % 2 for index, row in enumerate(spec["rows"])}
    points_by_id = {point["run_id"]: point for point in spec["runs"]}
    attempts = defaultdict(lambda: [[], []])
    for record in carry["records"]:
        key = record["run_id"], record["id"]
        point = points_by_id[record["run_id"]]
        if (key in completed or record["worker"] != worker_by_id[record["id"]]
                or record["config"] != point["config"]):
            raise ValueError("Carry timing does not match the registered worker allocation")
        completed.add(key)
        grouped[record["run_id"]].append(record)
        attempts[record["attempt_id"]][record["worker"]].append(record)
    if carry["completed"] != len(completed):
        raise ValueError("Carry count differs from its unique receipts")

    transformer = dict(initial["measured_transformer_seconds_per_evaluation"])
    overhead = initial["measured_overhead_seconds_per_segment"]
    baseline = initial["baseline_full_seconds"]
    metric_seconds = initial["measured_metric_seconds"]
    cold_keys = set()
    for workers in attempts.values():
        for records in workers:
            if records:
                first = min(records, key=lambda record: record["utc"])
                cold_keys.add((first["run_id"], first["id"]))
    for run_id, records in grouped.items():
        point = points_by_id[run_id]
        if point["repeat"]:
            baseline = max(baseline, upper_mean([record["timing"]["seconds"] for record in records]))
        else:
            branch = str(point["config"]["guidance"] > 1)
            transformer[branch] = max(transformer[branch], upper_mean([
                record["timing"]["transformer_seconds"] / record["timing"]["transformer_evaluations"]
                for record in records]))
            segment_count = math.ceil(30 / point["config"]["segment_seconds"])
            overhead = max(overhead, upper_mean([
                (record["timing"]["seconds"] - record["timing"]["transformer_seconds"]) / segment_count
                for record in records]))
        warm_metrics = [record["metric_seconds"] for record in records
                        if (record["run_id"], record["id"]) not in cold_keys]
        if warm_metrics:
            metric_seconds = max(metric_seconds, upper_mean(warm_metrics))

    setup = initial["setup_t4_hours_per_shard"]
    for attempt, workers in attempts.items():
        worker_work = [sum(record["wall_seconds"] for record in records) for records in workers]
        cold_seconds = max((max(0, min(records, key=lambda record: record["utc"])["metric_seconds"] - metric_seconds)
                            for records in workers if records), default=0)
        setup = max(setup, 2 * (sessions[attempt]["wall_seconds"] - max(worker_work) + cold_seconds) / 3600)

    work = [0.0, 0.0]
    pending_sources = [set(), set()]
    points = []
    for point in spec["runs"]:
        config = point["config"]
        segment_count = math.ceil(30 / config["segment_seconds"])
        calls = config["steps"] * (4 if config["solver"] == "rk4" else 1) * segment_count
        inference = baseline if point["repeat"] else transformer[str(config["guidance"] > 1)] * calls + overhead * segment_count
        pending_counts = [0, 0]
        for row in spec["rows"]:
            if (point["run_id"], row["id"]) in completed:
                continue
            worker = worker_by_id[row["id"]]
            pending_counts[worker] += 1
            pending_sources[worker].add(row["id"])
            work[worker] += inference + metric_seconds + 0.25
        points.append({"run_id": point["run_id"], "repeat": point["repeat"], "config": config,
                       "pending_per_worker": pending_counts, "inference_seconds_per_source": inference,
                       "metric_seconds_per_source": metric_seconds})
    for worker in range(2):
        work[worker] += len(pending_sources[worker]) * initial["all_cache_warm_seconds"]
    work_hours = 1.25 * 2 * max(work) / 3600
    shard_count = math.ceil(work_hours / 3.4)
    b2_hours = work_hours + shard_count * setup
    slowest = sorted([point["inference_seconds_per_source"] for point in points if not point["repeat"]], reverse=True)[:2]
    b3_hours = 1.25 * (384 * (baseline + sum(slowest) + 3 * metric_seconds)
                      + 128 * initial["all_cache_warm_seconds"]) / 3600
    b3_hours += math.ceil(b3_hours / 3.4) * setup
    return {**initial, "utc": now(), "decision": "within_cap_conditional_b3" if b2_hours + reserve <= remaining else "projection_exceeds_cap",
            "completed_clips": len(completed), "remaining_clips": len(spec["rows"]) * len(spec["runs"]) - len(completed),
            "b2_projected_t4_hours": b2_hours, "b3_initial_reserve_t4_hours": reserve,
            "b3_worst_selected_pair_reserve_t4_hours": b3_hours,
            "remaining_phase_t4_hours": remaining, "projected_remaining_total_t4_hours": b2_hours + reserve,
            "worst_pair_scenario_total_t4_hours": b2_hours + b3_hours,
            "measured_transformer_seconds_per_evaluation": transformer,
            "measured_overhead_seconds_per_segment": overhead, "measured_metric_seconds": metric_seconds,
            "baseline_full_seconds": baseline, "setup_t4_hours_per_shard": setup,
            "estimated_b2_shards": shard_count, "points": points,
            "timing_update_rule": "Per-configuration mean plus two standard errors, bounded below by preflight estimates. First metric clip per worker/attempt is charged to setup. Remaining work counts fixed worker allocation and retains 25 percent margin."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/v5_panel_20261106T025157Z"))
    parser.add_argument("--steady", type=Path)
    parser.add_argument("--output-name")
    parser.add_argument("--carry", type=Path)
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
    if args.carry:
        verification = read_json(active["verification"])
        if (sha(active["verification"]) != active["verification_sha256"]
                or sha(args.carry) != verification["carry_sha256"]):
            raise ValueError("Remaining-work projection requires the latest verified carry")
        spec_path = root / "b2/sweep-spec.json"
        carry = read_json(args.carry)
        if carry["spec_sha256"] != sha(spec_path):
            raise ValueError("Carry differs from the locked sweep specification")
        sessions = {}
        for attempt in {record["attempt_id"] for record in carry["records"]}:
            entry = ledger["attempts"][attempt]
            session_path = Path(entry["evidence"]) / "session.json"
            if sha(session_path) != entry["session_sha256"]:
                raise ValueError("Charged session receipt changed")
            sessions[attempt] = read_json(session_path)
        projection = project_remaining(projection, read_json(spec_path), carry, sessions,
                                       ledger["remaining_phase_t4_hours"], ledger["b3_reserved_t4_hours"])
        projection["carry_sha256"] = sha(args.carry)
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
