"""Run the C2 gate-child trace through the paired observers, exec and the actual -c call."""
import hashlib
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


@pytest.mark.parametrize("condition", ["same", "cwd_module", "child_mask"])
def test_identify_which_process_observed_the_visible_cards(tmp_path, condition, monkeypatch):
    _, package = build()
    observer, payload, outer_entry = unpack((R3.with_name("c2-v35-selector-pr5-timing-r4") / "run.py").read_text())
    traced, spec, inner_entry = unpack(payload["frozen_source"])
    # Replace only the numerical workload beyond the gate for this CPU fixture.
    stub = ("\ndef fixture_render(spec, out):\n"
            "    (out / 'manifest.json').write_text(json.dumps(dict(ref=spec['ref'],version=1)))\n"
            "_frozen_pr5_main = fixture_render\n")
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
    if condition == "child_mask":
        (shared / "sitecustomize.py").write_text(
            "import os,sys\nif sys.argv[0]=='-c': os.environ['CUDA_VISIBLE_DEVICES']='0'\n")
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
    assert child["ref"] == REF and child["version"] == 1
    assert child["ppid"] == pair["pr5_entry"]["pid"] and child["pid"] != child["ppid"]
    assert child["gate_names"] == gate["cuda_devices"] == ["Tesla T4"] * (2 if condition == "same" else 1)
    assert child["cuda_runtime_count_after_gate"] == len(child["cuda_uuids"]) == len(child["gate_names"])
    assert child["torch_file"] == str((work if condition == "cwd_module" else shared) / "torch.py")
    assert child["cuda_visible_devices_at_entry"] == ("0" if condition == "child_mask" else None)
    assert child["path0"] == "" and child["started_unix_ns"] <= child["ended_unix_ns"]
    assert package["gate_child_report"] == "selector_pr5/gate_child.json"
    if condition != "same":
        fixture_package = dict(package, frozen_source_sha256=payload["frozen_source_sha256"])
        monkeypatch.setattr(package_pr5_timing, "issued_package", lambda _: fixture_package)
        result = package_pr5_timing.collection(tmp_path, {"version": 1})
        assert result["gate_child_status"] == "OBSERVED"
        comparison = result["gate_child_comparison"]
        assert comparison["masks_at_entry"] == [None, None, None, child["cuda_visible_devices_at_entry"]]
        assert comparison["same_torch_module"] == (condition == "child_mask")
        assert comparison["gate_runtime_count"] == 1 and str(tmp_path) not in json.dumps(comparison)
