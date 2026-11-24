import runpy
from pathlib import Path

import pytest

from sonic_refine.common import write_json


def test_projection_counts_nontransformer_work_before_allowing_sweep(tmp_path):
    project = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/project_budget.py"))["project"]
    for index in range(64):
        write_json(tmp_path / "baseline" / str(index) / "receipt.json", {
            "timing": {"seconds": 6.6, "transformer_seconds": 0.6, "transformer_evaluations": 10},
        })
    plan = {"runs": [{"config": {"segment_seconds": 10, "steps": 50, "solver": "rk4"}}]}
    projection = project(tmp_path, plan, remaining=0.8)
    assert projection["total_segment_calls"] == 192
    assert projection["total_transformer_evaluations"] == 38400
    assert projection["optimistic_transformer_only_t4_hours"] == pytest.approx(0.64)
    assert projection["optimistic_frozen_adapter_t4_hours"] == pytest.approx(0.96)
    assert projection["exceeds_remaining_even_in_optimistic_scenario"] is False
    assert projection["exceeds_remaining_with_frozen_adapter"] is True
    assert projection["decision"] == "blocked_by_registered_budget"


def test_remaining_projection_counts_verified_clips_and_worker_imbalance():
    project_remaining = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/project_sweep.py"))["project_remaining"]
    config = {"segment_seconds": 30, "steps": 10, "solver": "Euler", "guidance": 1}
    spec = {"rows": [{"id": "a"}, {"id": "b"}],
            "runs": [{"run_id": "config_01", "config": config, "repeat": False}]}
    initial = {"measured_transformer_seconds_per_evaluation": {"False": .1, "True": .2},
               "measured_overhead_seconds_per_segment": 1., "baseline_full_seconds": 4.,
               "measured_metric_seconds": 1., "setup_t4_hours_per_shard": .2,
               "all_cache_warm_seconds": 2.}
    record = {"id": "a", "run_id": "config_01", "config": config, "worker": 0,
              "attempt_id": "sweep-a1", "utc": "2026-11-06T08:00:00Z",
              "timing": {"seconds": 2., "transformer_seconds": 1., "transformer_evaluations": 10},
              "metric_seconds": 1., "wall_seconds": 3.}
    carry = {"completed": 1, "records": [record]}
    sessions = {"sweep-a1": {"wall_seconds": 10.}}
    result = project_remaining(initial, spec, carry, sessions, remaining=4., reserve=3.)
    assert result["remaining_clips"] == 1
    assert result["points"][0]["pending_per_worker"] == [0, 1]
    # Both allocated GPUs are charged through the slower worker's remaining clip.
    assert result["b2_projected_t4_hours"] == pytest.approx(.2 + 1.25 * 2 * (2 + 1 + .25 + 2) / 3600)
    assert result["decision"] == "within_cap_conditional_b3"
    blocked = project_remaining(initial, spec, carry, sessions, remaining=3.1, reserve=3.)
    assert blocked["decision"] == "projection_exceeds_cap"
    carry["records"].append(dict(record, id="b", worker=1))
    carry["completed"] = 2
    finished = project_remaining(initial, spec, carry, sessions, remaining=4., reserve=3.)
    assert finished["remaining_clips"] == 0
    assert finished["b2_projected_t4_hours"] == 0
    carry["records"].append(record)
    with pytest.raises(ValueError, match="allocation"):
        project_remaining(initial, spec, carry, sessions, remaining=4., reserve=3.)
