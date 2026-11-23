"""Run the C2 gate-child trace through the paired observers, exec and the actual -c call."""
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
from pr5_spawn_mask import initial_cuda_mask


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


@pytest.mark.parametrize("spawn_trace,condition", [
    (False, "same"), (False, "cwd_module"), (False, "child_mask"),
    (True, "same"), (True, "parent_native_mask"), (True, "parent_python_mask"), (True, "child_mask")])
def test_identify_which_process_observed_the_visible_cards(tmp_path, spawn_trace, condition, monkeypatch):
    source, package = build(spawn_trace=spawn_trace)
    destination = R3.with_name(package["ref"].split("/sc203-")[1])
    assert (destination / "run.py").read_text() == source
    assert issued_package(destination) == package
    observer, payload, outer_entry = unpack(source)
    traced, spec, inner_entry = unpack(payload["frozen_source"])
    # Replace only the numerical workload beyond the gate for this CPU fixture.
    stub = ("\ndef fixture_render(spec, out):\n"
            "    (out / 'manifest.json').write_text(json.dumps(dict(ref=spec['ref'],version=1)))\n"
            "_frozen_pr5_main = fixture_render\n")
    if condition == "parent_native_mask":
        stub += "import os\nos.putenv('CUDA_VISIBLE_DEVICES', '0')\n"
    elif condition == "parent_python_mask":
        stub += "import os\nos.environ['CUDA_VISIBLE_DEVICES']='0'\n"
    inner = pack(traced + stub, spec, inner_entry)
    payload.update(frozen_source=inner, frozen_source_sha256=hashlib.sha256(inner.encode()).hexdigest())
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
            spawn_path = out / "gate_spawn.json"
            spawn = json.loads(spawn_path.read_bytes())
            limited = dict(child, initial_exec_mask={"status": "UNAVAILABLE", "reason": "PermissionError"})
            assert package_pr5_timing.spawn_mask_evidence(spawn_path, limited, pair["pr5_entry"])["gate_spawn_status"] == "PARTIAL"
            spawn_path.write_text(json.dumps(dict(spawn, attempt_id="other")))
            assert package_pr5_timing.spawn_mask_evidence(spawn_path, child, pair["pr5_entry"])["gate_spawn_status"] == "UNBOUND"
