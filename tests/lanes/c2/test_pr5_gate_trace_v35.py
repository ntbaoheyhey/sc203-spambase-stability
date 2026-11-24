"""Run the C2 gate-child trace through the paired observers, exec and the actual -c call."""
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c2"))
from package_gate_trace import GATE_CODE, R3, REF, build, pack, unpack
from package_pr5_timing import issued_package
import package_pr5_timing
from package_prepared_pr5 import build as build_prepared, prepare_runtime
from pr5_spawn_mask import initial_cuda_mask
from pr5_parent_trace import ParentMaskTrace


def test_parent_observer_leaves_existing_profiler_in_place(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "getprofile", lambda: object())
    monkeypatch.setattr(sys, "setprofile", lambda _: pytest.fail("replaced another profiler"))
    context = dict(ref="fixture/selector", version=1, attempt_id="d"*32, report=str(tmp_path/"device_pair.json"))
    trace = ParentMaskTrace(context, lambda: {"python": None, "libc": None})
    trace.record("before_spawn")
    result = json.loads((tmp_path/"gate_parent.json").read_bytes())
    assert result["profile_state"] == "existing_profiler" and trace.finished


def test_exec_mask_preserves_absent_empty_and_duplicate_fields(monkeypatch):
    for raw, expected in (
        (b"CUDA_VISIBLE_DEVICES_EXTRA=0\0OTHER=value\0", []),
        (b"CUDA_VISIBLE_DEVICES=\0", [""]),
        (b"A=fixture\0CUDA_VISIBLE_DEVICES=1\0B=fixture\0CUDA_VISIBLE_DEVICES=0\0", ["1", "0"]),
    ):
        monkeypatch.setattr("builtins.open", lambda *_: io.BytesIO(raw))
        assert initial_cuda_mask() == {"status": "OBSERVED", "values": expected}

    def unavailable(path, mode):
        assert path == "/proc/self/environ" and mode == "rb"
        raise PermissionError
    monkeypatch.setattr("builtins.open", unavailable)
    assert initial_cuda_mask() == {"status": "UNAVAILABLE", "reason": "PermissionError"}


def test_gate_trace_keeps_the_registered_pr5_and_both_clocks():
    source, package = build()
    destination = R3.with_name("c2-v35-selector-pr5-timing-r4")
    assert issued_package(destination) == package
    assert (destination / "run.py").read_text() == source
    _, old, _ = unpack((R3 / "run.py").read_text())
    _, new, _ = unpack(source)
    original, spec3, original_entry = unpack(old["frozen_source"])
    traced, spec4, entry = unpack(new["frozen_source"])
    child = (ROOT / "scripts/lanes/c2/pr5_gate_child.py").read_text()
    assert traced.replace("    code = " + repr(child), GATE_CODE) == original
    assert hashlib.sha256(pack(original, spec4, entry).encode()).hexdigest() == package["registered_source_sha256"]
    assert entry == original_entry and spec4 == dict(spec3, ref=REF)


def test_parent_markers_leave_the_r5_gate_and_numerical_worker_in_place():
    source5, _ = build(spawn_trace=True)
    source6, package = build(parent_trace=True)
    inner5, spec5, entry5 = unpack(unpack(source5)[1]["frozen_source"])
    inner6, spec6, entry6 = unpack(unpack(source6)[1]["frozen_source"])
    assert spec6 == dict(spec5, ref=package["ref"]) and entry5 == entry6
    tree = ast.parse(inner6)
    tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef) and node.name == "mark_parent")]

    class RemoveStageSamples(ast.NodeTransformer):
        def visit_Expr(self, node):
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "mark_parent":
                return None
            return node

    assert ast.dump(RemoveStageSamples().visit(tree)) == ast.dump(ast.parse(inner5))


def test_shared_observation_preserves_all_168_inputs_and_the_registered_gate():
    source6, p6 = build(parent_trace=True)
    source7, p7 = build(shared_clock=True)
    inner6, spec6, entry6 = unpack(unpack(source6)[1]["frozen_source"])
    inner7, spec7, entry7 = unpack(unpack(source7)[1]["frozen_source"])
    assert entry6 == entry7 and spec7 == dict(spec6, ref=p7["ref"])
    assert len(spec7["items"]) == 168 and p7["image"] == p6["image"]
    functions = [[node for node in ast.parse(inner).body if isinstance(node, ast.FunctionDef)]
                 for inner in (inner6, inner7)]
    mains6, mains7 = [[ast.dump(node) for node in group if node.name == "main"] for group in functions]
    assert mains6 == mains7
    old_gate, new_gate = [next(n for n in group if n.name == "timed_render") for group in functions]
    text7 = ast.unparse(new_gate).replace("    gate_start = clock_pair(start)\n", "")
    timing = ("    end = time.perf_counter_ns()\n"
              "    status['gate_clock'] = dict(start=gate_start, end=clock_pair(end))\n"
              "    elapsed = (end - start) / 1000000000.0")
    assert text7.count(timing) == 1
    assert text7.replace(timing, "    elapsed = (time.perf_counter_ns() - start) / 1000000000.0") == ast.unparse(old_gate)


def test_prepared_release_preserves_the_gate_and_all_numerical_inputs():
    original, _ = build(shared_clock=True)
    source, package = build_prepared()
    _, prior, _ = unpack(original)
    _, current, launcher = unpack(source)
    gate7, spec7, entry7 = unpack(prior["frozen_source"])
    gate8, spec8, entry8 = unpack(current["frozen_source"])
    assert gate7 == gate8 and entry7 == entry8
    assert spec8 == dict(spec7, ref=package["ref"]) and len(spec8["items"]) == 168
    assert current["observer_source"] == prior["observer_source"]
    assert launcher.index("prepare_runtime(") < launcher.index("main(spec,")
    assert current["runtime_preparation"]["bootstrap"] == spec7["offline_bootstrap"]
    assert hashlib.sha256(current["runtime_preparation"]["files"]["wheels-expected.json"].encode()).hexdigest() == spec7["offline_bootstrap"]["expected_sha256"]


def use_fixture_bootstrap(setup, marker):
    # Use a real interpreter restart without installing packages in the test environment.
    source = (
        "import json, os, sys\nfrom pathlib import Path\n"
        "def main(spec):\n"
        "    started = Path('.v20-install-attempted')\n"
        "    if not started.exists():\n"
        "        started.write_text('fixture')\n"
        "        os.environ['CUDA_VISIBLE_DEVICES'] = '0'\n"
        "        os.execv(sys.executable, [sys.executable, *sys.argv])\n"
        "    assert os.environ['CUDA_VISIBLE_DEVICES'] == '0'\n"
        "    Path(spec['fixture_marker']).touch()\n"
        "    out = Path('offline-bootstrap')\n    out.mkdir()\n"
        "    (out/'result.json').write_text(json.dumps(dict(status='PASS_OFFLINE_PINNED_BOOTSTRAP',"
        " runtime={'setup_verified':True}, archive_sha256=spec['archive_sha256'], expected_sha256=spec['expected_sha256'],"
        " model_calls=0, metric_calls=0, audio_downloads=0)))\n"
    )
    setup["files"]["offline_bootstrap_worker.py"] = source
    setup["files_sha256"]["offline_bootstrap_worker.py"] = hashlib.sha256(source.encode()).hexdigest()
    setup["bootstrap"]["fixture_marker"] = str(marker)


def test_preparation_failure_is_recorded_before_the_gate(tmp_path):
    source, package = build_prepared()
    _, envelope, _ = unpack(source)
    setup = envelope["runtime_preparation"]
    setup["files"]["kaggle_runtime.py"] += "# changed"
    out = tmp_path / "selector_pr5"
    with pytest.raises(ValueError, match="digest"):
        prepare_runtime(setup, out)
    proof = package_pr5_timing.runtime_preparation_evidence(tmp_path, package)
    assert proof["runtime_preparation_status"] == "FAILED"
    assert proof["runtime_preparation_wall_s"] >= 0
    assert not (out / "hardware_check.json").exists()
    report = out / "runtime_preparation.json"
    data = json.loads(report.read_bytes())
    data["ref"] = "wrong"
    report.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="pinned job"):
        package_pr5_timing.runtime_preparation_evidence(tmp_path, package)


@pytest.mark.parametrize("mode,condition", [
    ("gate", "same"), ("gate", "cwd_module"), ("gate", "child_mask"),
    ("spawn", "same"), ("spawn", "parent_native_mask"), ("spawn", "parent_python_mask"), ("spawn", "child_mask"),
    ("parent", "same"), ("parent", "parent_native_mask"), ("parent", "parent_python_mask"), ("parent", "child_mask"),
    ("shared", "same"), ("shared", "parent_native_mask"), ("shared", "parent_python_mask"), ("shared", "child_mask"),
    ("shared", "bootstrap_restart"), ("prepared", "same"), ("prepared", "child_mask")])
def test_identify_which_process_observed_the_visible_cards(tmp_path, mode, condition, monkeypatch):
    parent_trace = mode in ("parent", "shared", "prepared")
    spawn_trace = mode == "spawn" or parent_trace
    if mode == "prepared":
        source, package = build_prepared()
    else:
        source, package = build(spawn_trace=spawn_trace, parent_trace=parent_trace, shared_clock=mode == "shared")
    destination = R3.with_name(package["ref"].split("/sc203-")[1])
    assert (destination / "run.py").read_text() == source
    assert issued_package(destination) == package
    observer, payload, outer_entry = unpack(source)
    traced, spec, inner_entry = unpack(payload["frozen_source"])
    # Replace only the numerical workload beyond the gate for this CPU fixture.
    stub = ("\ndef fixture_render(spec, out):\n"
            "    assert sys.getprofile() is None\n"
            "    (out / 'manifest.json').write_text(json.dumps(dict(ref=spec['ref'],version=1)))\n"
            "_frozen_pr5_main = fixture_render\n")
    if condition == "bootstrap_restart":
        # Model the pinned asset setup's cuda:0 policy and configure()'s one-time interpreter restart.
        stub = (
            "\ndef fixture_render(spec, out):\n"
            "    import os\n"
            "    (out / 'first_gate.json').write_bytes((out / 'hardware_check.json').read_bytes())\n"
            "    (out / 'manifest.json').write_text(json.dumps(dict(ref=spec['ref'], version=1)))\n"
            "    os.environ['CUDA_VISIBLE_DEVICES'] = '0'\n"
            "    os.execv(sys.executable, [sys.executable, *sys.argv])\n"
            "_frozen_pr5_main = fixture_render\n"
        )
    if parent_trace:
        stub += "import os\nos.environ['C2_FIXTURE_UNRELATED']='fixture'\n"
    if condition == "parent_native_mask":
        stub += "import os\nos.putenv('CUDA_VISIBLE_DEVICES', '0')\n"
    elif condition == "parent_python_mask":
        stub += "import os\nos.environ['CUDA_VISIBLE_DEVICES']='0'\n"
    inner = pack(traced + stub, spec, inner_entry)
    payload.update(frozen_source=inner, frozen_source_sha256=hashlib.sha256(inner.encode()).hexdigest())
    if mode == "prepared":
        use_fixture_bootstrap(payload["runtime_preparation"], tmp_path / "env-ready")
    worker = tmp_path / "launcher.py"
    worker.write_text(pack(observer, payload, outer_entry))
    shared = tmp_path / "runtime"
    work = tmp_path / "collected"
    for directory in (shared, work, tmp_path / "input"):
        directory.mkdir()
    torch = (
        "import os\nfrom types import SimpleNamespace\n"
        "__version__='fixture'\nversion=SimpleNamespace(cuda='fixture')\n"
        "def count(): return 1 if os.getenv('CUDA_VISIBLE_DEVICES')=='0' else 2\n"
        "cuda=SimpleNamespace(device_count=count, get_device_name=lambda _: 'Tesla T4',\n"
        "    get_device_properties=lambda i: SimpleNamespace(name='Tesla T4',uuid=str(i)))\n"
        "_C=SimpleNamespace(_cuda_getDeviceCount=count)\n"
    )
    (shared / "torch.py").write_text(torch)
    if condition == "cwd_module":
        (work / "torch.py").write_text(torch.replace("else 2", "else 1"))
    startup = ""
    if spawn_trace and not Path("/proc/self/environ").is_file():
        # The macOS fixture supplies the NUL-delimited Linux exec record before its startup mutation.
        startup += (
            "import builtins,io,os,sys\n"
            "if sys.argv[0]=='-c':\n"
            "    mask=os.getenv('CUDA_VISIBLE_DEVICES')\n"
            "    image=b'OTHER=fixture\\0' if mask is None else b'CUDA_VISIBLE_DEVICES='+mask.encode()+b'\\0'\n"
            "    original_open=builtins.open\n"
            "    def fixture_open(path,*args,**kwargs):\n"
            "        if path=='/proc/self/environ': return io.BytesIO(image)\n"
            "        return original_open(path,*args,**kwargs)\n"
            "    builtins.open=fixture_open\n")
    if condition == "child_mask":
        startup += "import os,sys\nif sys.argv[0]=='-c': os.environ['CUDA_VISIBLE_DEVICES']='0'\n"
    if startup:
        (shared / "sitecustomize.py").write_text(startup)
    driver = shared / "nvidia-smi"
    driver.write_text("#!/bin/sh\ncase \"$1\" in *index,uuid*) printf '0,GPU-0,Tesla T4\\n1,GPU-1,Tesla T4\\n' ;; "
                      "*) printf 'Tesla T4\\nTesla T4\\n' ;; esac\n")
    driver.chmod(0o700)
    env = dict(os.environ, PATH=str(shared) + os.pathsep + os.environ["PATH"], PYTHONPATH=str(shared))
    env.pop("CUDA_VISIBLE_DEVICES", None)
    env.pop("PYTHONSAFEPATH", None)
    subprocess.run([sys.executable, str(worker)], cwd=work, env=env, check=True, capture_output=True, timeout=90)
    out = work / "selector_pr5"
    gate = json.loads((out / "hardware_check.json").read_bytes())
    child = json.loads((out / "gate_child.json").read_bytes())
    pair = json.loads((out / "device_pair.json").read_bytes())
    for role in ("parent", "child"):
        assert len(pair[role]["cuda_devices"]) == 2
        assert pair[role]["torch_file"] == str(shared / "torch.py")
        assert pair[role]["cuda_visible_devices_at_entry"] is None
    if mode == "prepared":
        proof = json.loads((out / "runtime_preparation.json").read_bytes())
        assert (tmp_path / "env-ready").is_file()
        assert proof["status"] == "COMPLETE" and proof["installed"]
        assert proof["end_perf_ns"] < gate["gate_clock"]["start"]["perf_ns"]
        assert gate["started_pr5"] == (condition == "same") == (out / "manifest.json").exists()
        assert gate["status"] == ("ELIGIBLE" if condition == "same" else "ALLOCATION_MISMATCH")
        return
    if condition == "bootstrap_restart":
        first = json.loads((out / "first_gate.json").read_bytes())
        spawn = json.loads((out / "gate_spawn.json").read_bytes())
        parent = json.loads((out / "gate_parent.json").read_bytes())
        assert first["status"] == "ELIGIBLE" and first["started_pr5"]
        assert gate["status"] == "ALLOCATION_MISMATCH" and not gate["started_pr5"]
        assert spawn["shared"] == parent["samples"][-1]["shared"]
        assert spawn["shared"]["sample"]["mask"] == {"python": None, "libc": None}
        assert first["gate_clock"]["start"]["perf_ns"] == parent["allocation_start_perf_ns"]
        assert spawn["call_end"]["perf_ns"] <= first["gate_clock"]["end"]["perf_ns"]
        assert first["gate_clock"]["end"]["perf_ns"] < gate["gate_clock"]["start"]["perf_ns"]
        assert gate["gate_clock"]["start"]["perf_ns"] <= child["started_perf_ns"] <= child["ended_perf_ns"] <= gate["gate_clock"]["end"]["perf_ns"]
        assert child["cuda_visible_devices_at_entry"] == "0" and child["gate_names"] == ["Tesla T4"]
        assert (out / "manifest.json").is_file()
        return
    assert gate["started_pr5"] == (condition == "same") == (out / "manifest.json").exists()
    assert child["attempt_id"] == gate["attempt_id"] == pair["attempt_id"]
    assert child["ref"] == package["ref"] and child["version"] == 1
    assert child["ppid"] == pair["pr5_entry"]["pid"] and child["pid"] != child["ppid"]
    assert child["gate_names"] == gate["cuda_devices"] == ["Tesla T4"] * (2 if condition == "same" else 1)
    assert child["cuda_runtime_count_after_gate"] == len(child["cuda_uuids"]) == len(child["gate_names"])
    assert child["torch_file"] == str((work if condition == "cwd_module" else shared) / "torch.py")
    parent_masked = condition in ("parent_python_mask", "parent_native_mask")
    assert child["cuda_visible_devices_at_entry"] == ("0" if parent_masked or condition == "child_mask" else None)
    assert child["path0"] == "" and child["started_unix_ns"] <= child["ended_unix_ns"]
    assert package["gate_child_report"] == "selector_pr5/gate_child.json"
    if parent_trace:
        record = json.loads((out / "gate_parent.json").read_bytes())
        assert record["pid"] == pair["pr5_entry"]["pid"] and record["attempt_id"] == pair["attempt_id"]
        assert record["profile_state"] == "released"
        stages = {row["stage"]: row["mask"] for row in record["samples"]}
        assert stages["script_entry"]["python"] is None
        assert stages["gate_entry"]["python"] == ("0" if condition == "parent_python_mask" else None)
        if condition == "parent_python_mask":
            call, = record["mapping_calls"]
            assert call["operation"] == "set" and call["requested_mask"] == "0"
            site = call["callers"][0]
            assert site["file"] == "registered_pr5.py" and site["function"] == "<module>"
            assert "os.environ['CUDA_VISIBLE_DEVICES']='0'" in inner.splitlines()[site["line"]-1]
        else:
            assert record["mapping_calls"] == []
    if condition != "same":
        fixture_package = dict(package, frozen_source_sha256=payload["frozen_source_sha256"])
        monkeypatch.setattr(package_pr5_timing, "issued_package", lambda _: fixture_package)
        result = package_pr5_timing.collection(tmp_path, {"version": 1})
        assert result["gate_child_status"] == "OBSERVED"
        comparison = result["gate_child_comparison"]
        assert comparison["masks_at_entry"] == [None, None, None, child["cuda_visible_devices_at_entry"]]
        assert comparison["same_torch_module"] == (condition != "cwd_module")
        assert comparison["gate_runtime_count"] == 1 and str(tmp_path) not in json.dumps(comparison)
        if spawn_trace:
            boundary = result["mask_boundary"]
            assert result["gate_spawn_status"] == "OBSERVED"
            assert boundary["pr5_entry"] is None
            assert boundary["before_spawn"] == {"python": "0" if condition == "parent_python_mask" else None,
                                                "libc": "0" if parent_masked else None}
            assert boundary["child_exec"] == {"status": "OBSERVED", "values": ["0"] if parent_masked else []}
            assert boundary["child_python_entry"] == {"python": "0", "libc": "0"}
            if parent_trace:
                assert result["gate_parent_status"] == "OBSERVED" and result["last_parent_sample_matches_spawn"]
                assert result["parent_mapping_call_count"] == int(condition == "parent_python_mask")
                assert result["parent_before_allocation_gpu_hours"] == pytest.approx(result["parent_before_allocation_s"] * 2/3600)
                if mode == "shared":
                    assert result["shared_sample_status"] == "OBSERVED"
                    assert result["parent_vs_exec"] == "MATCH"
                    assert result["gate_elapsed_ns"] == round(gate["allocation_check_s"] * 10**9)
                    spawn_record = json.loads((out/"gate_spawn.json").read_bytes())
                    assert record["samples"][-1]["shared"] == spawn_record["shared"]
                    assert spawn_record["call_start"]["perf_ns"] <= child["started_perf_ns"] <= child["ended_perf_ns"] <= spawn_record["call_end"]["perf_ns"]
                    if condition == "child_mask":
                        alternate = dict(boundary, child_exec={"status": "OBSERVED", "values": ["0"]})
                        assert package_pr5_timing.shared_clock_evidence(record, alternate, gate)["parent_vs_exec"] == "DIFFERENT"
                        # Replay an epoch step using the serialized CPU records. Their monotonic fields stay intact.
                        for shift in (-35_900_000_000, 35_900_000_000):
                            changed = json.loads(json.dumps(spawn_record))
                            changed["after_call_unix_ns"] += shift
                            changed["call_end"]["unix_ns"] += shift
                            replay = tmp_path / "clock_step.json"
                            replay.write_text(json.dumps(changed))
                            limits = package_pr5_timing.spawn_mask_evidence(replay, child, pair["pr5_entry"], shared_clock=True)
                            assert limits["gate_spawn_status"] == "OBSERVED"
                            changed_gate = json.loads(json.dumps(gate))
                            changed_gate["gate_clock"]["end"]["unix_ns"] += shift
                            clocks = package_pr5_timing.shared_clock_evidence(record, limits["mask_boundary"], changed_gate)
                            assert clocks["gate_elapsed_ns"] == result["gate_elapsed_ns"]
                            assert clocks["gate_wall_minus_elapsed_ns"] == result["gate_wall_minus_elapsed_ns"] + shift
                    broken = json.loads(json.dumps(record))
                    broken["samples"][-1]["shared"]["sha256"] = "0" * 64
                    (out/"gate_parent.json").write_text(json.dumps(broken))
                    rejected = package_pr5_timing.collection(tmp_path, {"version": 1})
                    assert rejected["shared_sample_status"] == "UNVERIFIED" and rejected["gate_parent_status"] == "PARTIAL"
                    assert rejected["status"] == "ALLOCATION_MISMATCH" and rejected["n_ready"] == 0
                record["attempt_id"] = "other"
                (out/"gate_parent.json").write_text(json.dumps(record))
                assert package_pr5_timing.collection(tmp_path, {"version": 1})["gate_parent_status"] == "UNBOUND"
            spawn_path = out / "gate_spawn.json"
            spawn = json.loads(spawn_path.read_bytes())
            limited = dict(child, initial_exec_mask={"status": "UNAVAILABLE", "reason": "PermissionError"})
            assert package_pr5_timing.spawn_mask_evidence(spawn_path, limited, pair["pr5_entry"])["gate_spawn_status"] == "PARTIAL"
            spawn_path.write_text(json.dumps(dict(spawn, attempt_id="other")))
            assert package_pr5_timing.spawn_mask_evidence(spawn_path, child, pair["pr5_entry"])["gate_spawn_status"] == "UNBOUND"
