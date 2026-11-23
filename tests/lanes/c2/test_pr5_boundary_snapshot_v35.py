"""CPU replay of the r6 allocation gate with a proposed shared parent observation."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c2"))
from package_gate_trace import unpack
from package_pr5_timing import issued_package

JOB = ROOT / "outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r6"
RELEASE = JOB / "collected/selector_pr5"


def digest(sample):
    data = json.dumps(sample, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def observe_once(identity, read_mask, clock_pair):
    before = clock_pair()
    mask = read_mask()
    after = clock_pair()
    sample_id = f"{identity['attempt_id']}/{identity['pid']}/before_spawn/{before['perf_ns']}"
    sample = dict(identity, sample_id=sample_id, read_start=before, read_end=after, mask=mask)
    return {"sample": sample, "sha256": digest(sample)}


def compare(parent, spawn, gate_start, gate_end, identity):
    for record in (parent, spawn):
        if digest(record["sample"]) != record["sha256"]:
            raise ValueError("sample digest mismatch")
        if any(record["sample"][key] != value for key, value in identity.items()):
            raise ValueError("wrong attempt or parent")
    if parent["sha256"] != spawn["sha256"] or parent["sample"]["sample_id"] != spawn["sample"]["sample_id"]:
        raise ValueError("different parent samples")
    sample = parent["sample"]
    points = [gate_start, sample["read_start"], sample["read_end"],
              spawn["call_start"], spawn["call_end"], gate_end]
    monotonic = [point["perf_ns"] for point in points]
    if monotonic != sorted(monotonic):
        raise ValueError("invalid monotonic nesting")
    gate_ns = monotonic[-1] - monotonic[0]
    wall_ns = gate_end["unix_ns"] - gate_start["unix_ns"]
    return gate_ns, wall_ns - gate_ns


@pytest.fixture(scope="module")
def issued_functions():
    issued_package(JOB)
    _, outer, _ = unpack((JOB / "run.py").read_text())
    worker, spec, _ = unpack(outer["frozen_source"])
    names = {"timed_render", "call_pr5_gate_child"}
    functions = {n.name: compile(ast.get_source_segment(worker, n), f"issued_r6_{n.name}", "exec")
                 for n in ast.parse(worker).body if isinstance(n, ast.FunctionDef) and n.name in names}
    hardware = json.loads((RELEASE / "hardware_check.json").read_bytes())
    return functions, spec, hardware


def test_issued_spawn_and_parent_marker_can_observe_different_values(tmp_path, monkeypatch, issued_functions):
    functions, _, _ = issued_functions
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "selector_pr5"
    out.mkdir()
    attempt = dict(ref="fixture/selector", version=1, attempt_id="fixture-attempt")
    (out / "device_pair.json").write_text(json.dumps(attempt))
    read_mask = Mock(side_effect=[{"python": "0", "libc": "0"}, {"python": None, "libc": None}])
    parent = {}

    def mark_parent(stage):
        parent[stage] = read_mask()

    namespace = dict(live_cuda_mask=read_mask, mark_parent=mark_parent)
    exec(functions["call_pr5_gate_child"], namespace)
    stdout = namespace["call_pr5_gate_child"]([sys.executable, "-c", "print('fixture')"], text=True, timeout=10)
    spawn = json.loads((out / "gate_spawn.json").read_bytes())
    assert stdout.strip() == "fixture" and spawn["attempt_id"] == attempt["attempt_id"]
    assert read_mask.call_count == 2
    assert spawn["mask"] == {"python": "0", "libc": "0"}
    assert parent == {"before_spawn": {"python": None, "libc": None}}


@pytest.mark.parametrize("wall_step_ns", [0, 35_900_000_000, -35_900_000_000])
def test_same_sample_across_wall_clock_steps(tmp_path, issued_functions, wall_step_ns):
    functions, spec, original = issued_functions
    # Gate start, read brackets, spawn brackets and gate end use one monotonic axis.
    ticks = [0, 10_000_000, 10_010_000, 50_000_000, 2_050_000_000, 2_114_807_350]
    points = [dict(perf_ns=t, unix_ns=10**18 + t + (wall_step_ns if i >= 4 else 0))
              for i, t in enumerate(ticks)]
    gate_start, read_start, read_end, call_start, call_end, gate_end = points
    gate_clock = Mock(side_effect=[gate_start["perf_ns"], gate_end["perf_ns"]])
    read_clock = Mock(side_effect=[read_start, read_end])
    read_mask = Mock(side_effect=[{"python": "0", "libc": "0"}, {"python": None, "libc": None}])
    identity = dict(ref="fixture/selector", version=1, attempt_id="fixture-attempt", pid=9)
    parent_path, spawn_path = tmp_path / "parent.json", tmp_path / "spawn.json"

    def observe():
        captured = observe_once(identity, read_mask, read_clock)
        parent_path.write_text(json.dumps(captured))
        spawn_path.write_text(json.dumps(dict(captured, call_start=call_start, call_end=call_end)))
        return original["driver_devices"], original["cuda_devices"]

    namespace = dict(observe_devices=observe, mark_parent=lambda *args: None, json=json,
                     subprocess=subprocess, time=SimpleNamespace(perf_counter_ns=gate_clock))
    exec(functions["timed_render"], namespace)
    render = Mock()
    out = tmp_path / "selector_pr5"
    namespace["timed_render"](dict(spec, ref=identity["ref"]), out, render)
    read_mask.assert_called_once_with()
    render.assert_not_called()
    result = json.loads((out / "hardware_check.json").read_bytes())
    assert result["ref"] == identity["ref"] and result["version"] == identity["version"]
    assert result["status"] == "ALLOCATION_MISMATCH" and result["requested_rows"] == 168
    assert result["started_pr5"] is False and result["n_rendered"] == 0
    parent = json.loads(parent_path.read_bytes())
    spawn = json.loads(spawn_path.read_bytes())
    gate_ns, divergence_ns = compare(parent, spawn, gate_start, gate_end, identity)
    assert gate_ns == round(result["allocation_check_s"] * 10**9)
    assert divergence_ns == wall_step_ns

    # A second read can have its own valid digest and still be the wrong sample.
    second = observe_once(identity, read_mask, Mock(side_effect=[call_start, call_start]))
    with pytest.raises(ValueError, match="different parent samples"):
        compare(parent, dict(spawn, **second), gate_start, gate_end, identity)
    with pytest.raises(ValueError, match="sample digest mismatch"):
        compare(parent, dict(spawn, sample=second["sample"]), gate_start, gate_end, identity)
    with pytest.raises(ValueError, match="wrong attempt or parent"):
        compare(parent, spawn, gate_start, gate_end, dict(identity, attempt_id="another-attempt"))
    with pytest.raises(ValueError, match="invalid monotonic nesting"):
        compare(parent, dict(spawn, call_end=read_end), gate_start, gate_end, identity)


def test_r6_preserves_both_independent_readings():
    parent = json.loads((RELEASE / "gate_parent.json").read_bytes())
    spawn = json.loads((RELEASE / "gate_spawn.json").read_bytes())
    gate = json.loads((RELEASE / "hardware_check.json").read_bytes())
    assert all(parent[key] == spawn[key] for key in ("ref", "version", "attempt_id", "pid"))
    assert gate["attempt_id"] == parent["attempt_id"]
    samples = {s["stage"]: s for s in parent["samples"]}
    assert samples["before_spawn"]["mask"] == {"python": None, "libc": None}
    assert spawn["mask"] == {"python": "0", "libc": "0"}
    assert spawn["after_call_unix_ns"] - samples["allocation_start"]["unix_ns"] == 38_017_291_397
    assert round(gate["allocation_check_s"] * 10**9) == 2_114_807_350
