from pathlib import Path
import runpy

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
