"""Lock the registered B2 design and project its cost from B1 CUDA timings."""

import argparse
from itertools import product
from pathlib import Path

import numpy as np

from sonic_refine.common import digest, now, read_json, sha, write_json


def design():
    names = ["steps", "guidance", "solver", "prompt", "segment_seconds"]
    baseline = dict(zip(names, [10, 1, "Euler", "original", 30]))
    grid = [dict(zip(names, values)) for values in product(
        [5, 10, 20, 50], [1, 2, 3, 5], ["Euler", "rk4"],
        ["original", "short", "empty"], [10, 20, 30])]
    candidates = [point for point in grid if point != baseline]
    rng = np.random.Generator(np.random.PCG64(7203))
    points = [candidates[index] for index in rng.choice(len(candidates), 47, replace=False)]
    points.append(baseline)
    rng.shuffle(points)
    runs = []
    for index, point in enumerate(points, 1):
        runs.append({"run_id": f"config_{index:02d}", "config": point,
                     "config_sha256": digest(point), "repeat": False, "generation_seed": 0})
        if index % 16 == 0:
            runs.append({"run_id": f"baseline_repeat_{index // 16}", "config": baseline,
                         "config_sha256": digest(baseline), "repeat": True, "generation_seed": 0})
    return {"seed": 7203, "generator": "NumPy PCG64", "n_unique": len(points),
            "n_runs": len(runs), "n_sources": 64, "runs": runs}


def project(panel, plan, remaining):
    receipts = [read_json(path) for path in sorted((panel / "baseline").glob("*/receipt.json"))]
    if len(receipts) != 64 or any(row["timing"]["transformer_evaluations"] != 10 for row in receipts):
        raise ValueError("Projection requires all 64 B1 baseline timing receipts")
    timing = [row["timing"] for row in receipts]
    seconds_per_evaluation = np.array([row["transformer_seconds"] / 10 for row in timing])
    nontransformer_seconds = np.array([row["seconds"] - row["transformer_seconds"] for row in timing])
    if (not np.isfinite(seconds_per_evaluation).all() or np.any(seconds_per_evaluation <= 0)
            or not np.isfinite(nontransformer_seconds).all() or np.any(nontransformer_seconds < 0)):
        raise ValueError("Invalid measured inference timings")
    transformer_evaluations = 0
    segment_calls = 0
    for run in plan["runs"]:
        point = run["config"]
        segments = (30 + point["segment_seconds"] - 1) // point["segment_seconds"]
        evaluations_per_step = 4 if point["solver"] == "rk4" else 1
        segment_calls += 64 * segments
        transformer_evaluations += 64 * segments * point["steps"] * evaluations_per_step
    # Perfect utilization of both T4s eliminates idle-device charge in this optimistic scenario.
    optimistic_hours = transformer_evaluations * float(seconds_per_evaluation.min()) / 3600
    fixed_hours = segment_calls * float(nontransformer_seconds.min()) / 3600
    adapter_hours = optimistic_hours + fixed_hours
    mean_adapter_hours = (transformer_evaluations * float(seconds_per_evaluation.mean())
                          + segment_calls * float(nontransformer_seconds.mean())) / 3600
    return {"utc": now(), "status": "timing_based_projection_assumption",
            "n_measured_sources": 64, "design_sha256": digest(plan),
            "total_transformer_evaluations": transformer_evaluations,
            "total_segment_calls": segment_calls,
            "measured_seconds_per_evaluation_min": float(seconds_per_evaluation.min()),
            "measured_seconds_per_evaluation_mean": float(seconds_per_evaluation.mean()),
            "optimistic_transformer_only_t4_hours": optimistic_hours,
            "measured_nontransformer_seconds_min": float(nontransformer_seconds.min()),
            "measured_nontransformer_seconds_mean": float(nontransformer_seconds.mean()),
            "optimistic_nontransformer_t4_hours": fixed_hours,
            "optimistic_frozen_adapter_t4_hours": adapter_hours,
            "mean_frozen_adapter_t4_hours": mean_adapter_hours,
            "remaining_phase_t4_hours": remaining,
            "exceeds_remaining_even_in_optimistic_scenario": optimistic_hours > remaining,
            "exceeds_remaining_with_frozen_adapter": adapter_hours > remaining,
            "decision": "blocked_by_registered_budget" if adapter_hours > remaining else "preflight_required",
            "assumptions": ["Linear scaling by transformer evaluations measured at Euler 10 guidance 1",
                            "Guidance batch expansion has zero extra cost",
                            "Each zero-padded segment retains the measured frozen adapter nontransformer work",
                            "Nontransformer work includes VAE encode, two decodes, text encoding and transfers",
                            "The transformer-only subtotal excludes all nontransformer work",
                            "Metrics, setup, export and B3 costs are excluded from both estimates",
                            "Both allocated GPUs are perfectly utilized",
                            "Minimum measured costs apply to every configuration in the optimistic estimate",
                            "Caching or removing auxiliary adapter work requires separate timing and output equivalence verification"],
            "scope": "Projection only. The 48-point B2 sweep has not run.",
            "evidence": {str(path.relative_to(panel)): sha(path)
                         for path in sorted((panel / "baseline").glob("*/receipt.json"))}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--panel", type=Path)
    parser.add_argument("--remaining-t4-hours", type=float)
    args = parser.parse_args()
    if args.out.is_absolute() or args.out.parts[0] != "outputs" or ".." in args.out.parts:
        raise ValueError("Use a relative v5 output directory")
    args.out.mkdir(parents=True, exist_ok=True)
    plan = design()
    plan_path = args.out / "b2-design.json"
    if plan_path.exists() and read_json(plan_path) != plan:
        raise ValueError("The locked B2 design changed")
    write_json(plan_path, plan)
    if args.panel is not None:
        if args.remaining_t4_hours is None:
            raise ValueError("Remaining T4-hour budget is required for the projection")
        write_json(args.out / "b2-budget-projection.json", project(args.panel, plan, args.remaining_t4_hours))


if __name__ == "__main__":
    main()
