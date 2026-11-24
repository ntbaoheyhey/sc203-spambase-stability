from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c2'))
import package_pr5_timing as pr5


@pytest.mark.parametrize("initial_mask,visible", [(None, 1), ("1,0", 2)])
def test_r2_preflight_child_inherits_mask_before_pr5_setup(tmp_path, monkeypatch, initial_mask, visible):
    """Exercise the issued subprocess call with a synthetic driver and Torch, before model setup."""
    release = ROOT / "outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r2"
    package = pr5.issued_package(release)
    worker = runpy.run_path(str(release / "run.py"))
    driver = tmp_path / "nvidia-smi"
    driver.write_text("#!/bin/sh\nprintf 'Tesla T4\\nTesla T4\\n'\n")
    driver.chmod(0o700)
    trace = tmp_path / "child.json"
    (tmp_path / "torch.py").write_text(
        "import json, os, sys\n"
        "from pathlib import Path\n"
        "from types import SimpleNamespace\n"
        "view = dict(pid=os.getpid(), ppid=os.getppid(), executable=sys.executable,\n"
        "            mask=os.getenv('CUDA_VISIBLE_DEVICES'))\n"
        "Path(os.environ['C2_FIXTURE_TRACE']).write_text(json.dumps(view))\n"
        "cuda = SimpleNamespace(device_count=lambda: int(os.environ['C2_FIXTURE_COUNT']),\n"
        "                       get_device_name=lambda i: 'Tesla T4')\n"
    )
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    monkeypatch.setenv("C2_FIXTURE_TRACE", str(trace))
    monkeypatch.setenv("C2_FIXTURE_COUNT", str(visible))
    if initial_mask is None:
        monkeypatch.delenv("CUDA_VISIBLE_DEVICES", raising=False)
    else:
        monkeypatch.setenv("CUDA_VISIBLE_DEVICES", initial_mask)

    out = tmp_path / "selector_pr5"
    spec = dict(ref=package["ref"], role=package["role"], image=package["image"], items=range(168))
    render_calls = []
    worker["timed_render"](spec, out, lambda *_: render_calls.append(True))
    child = json.loads(trace.read_bytes())
    guard = json.loads((out / "hardware_check.json").read_bytes())
    assert child["ppid"] == os.getpid() and child["pid"] != child["ppid"]
    assert child["mask"] == os.getenv("CUDA_VISIBLE_DEVICES") == initial_mask
    assert child["executable"] == sys.executable
    assert guard["driver_devices"] == ["Tesla T4"] * 2
    assert guard["cuda_devices"] == ["Tesla T4"] * visible
    assert guard["started_pr5"] == bool(render_calls) == (visible == 2)


@pytest.fixture(params=sorted(pr5.ISSUED_PACKAGES))
def job(tmp_path, request):
    release = ROOT / 'outputs/lanes/c2/jobs' / request.param.split('/sc203-')[1]
    for name in ('package.json', 'run.py'):
        shutil.copyfile(release / name, tmp_path / name)
    (tmp_path / 'collected/selector_pr5').mkdir(parents=True)
    return tmp_path


def test_only_the_issued_worker_and_mounts_can_run(job):
    package = pr5.issued_package(job)
    meta, manifest = pr5.job_fields(package)
    pr5.validate_job(job, manifest, meta, package['image'])
    for key, value in [('dataset_sources', []), ('kernel_sources', []), ('enable_internet', True)]:
        with pytest.raises(ValueError):
            pr5.validate_job(job, manifest, dict(meta, **{key: value}), package['image'])
    with pytest.raises(ValueError):
        pr5.validate_job(job, dict(manifest, timeout_s=14400), meta, package['image'])
    other_ref = next(ref for ref in pr5.ISSUED_PACKAGES if ref != package['ref'])
    with pytest.raises(ValueError):
        pr5.validate_job(job, dict(manifest, kernel_ref=other_ref), meta, package['image'])
    with (job/'run.py').open('ab') as f:
        f.write(b'\n')
    with pytest.raises(ValueError):
        pr5.issued_package(job)


@pytest.mark.parametrize("job", [ref for ref in pr5.ISSUED_PACKAGES if ref.startswith("doanemily/")], indirect=True)
def test_unmeasured_render_and_original_clocks(job):
    package = pr5.issued_package(job)
    dest = job/'collected/selector_pr5'
    hardware = dict(ref=package['ref'], version=1, protocol='C4-v35-015', requested_rows=168,
                    started_pr5=False, n_rendered=0, status='ALLOCATION_MISMATCH',
                    allocation_check_s=1.8, allocation_check_gpu_hours=0.001)
    (dest/'hardware_check.json').write_text(json.dumps(hardware))
    report = pr5.collection(job, {'version': 1})
    assert report['n_ready'] == 0 and report['allocation_check_gpu_hours'] == 0.001
    assert 'pr5_worker_wall_s' not in report and 'from_model_load_s' not in report
    initial = dict(ref=package['ref'], version=1, recipe=package['recipe'], roster_sha256=package['roster_sha256'],
                   n_requested=168, status='PARTIAL', n_ready=0, n_new=0, n_reused=0, n_sources_ready=0,
                   setup_s=None, model_load_s=None, pr5_worker_wall_s=0.000004304, new_audio_seconds=0,
                   rows=[{'status': 'PENDING', 'row_id': str(i)} for i in range(168)])
    (dest/'manifest.json').write_text(json.dumps(initial))
    report = pr5.collection(job, {'version': 1})
    assert report['n_pending'] == 168 and 'pr5_gpu_hours' not in report
    assert 'from_model_load_s' not in report and 'pr5_worker_wall_s' not in report
    (dest/'manifest.json').unlink()
    hardware.update(started_pr5=True, status='ELIGIBLE',
                    driver_devices=['Tesla T4', 'Tesla T4'], cuda_devices=['Tesla T4'])
    (dest/'hardware_check.json').write_text(json.dumps(hardware))
    with pytest.raises(ValueError, match='CUDA-visible T4s'):
        pr5.collection(job, {'version': 1})
    hardware['cuda_devices'].append('Tesla T4')
    (dest/'hardware_check.json').write_text(json.dumps(hardware))
    assert pr5.collection(job, {'version': 1})['status'] == 'PR5_MANIFEST_UNAVAILABLE'
    result = dict(ref=package['ref'], version=1, recipe=package['recipe'], roster_sha256=package['roster_sha256'],
                  n_requested=168, status='FINAL', n_ready=168, n_new=168, n_reused=0, n_sources_ready=24,
                  setup_s=10., model_load_s=4., pr5_worker_wall_s=100., gpu_hours=2.*100/3600,
                  new_audio_seconds=5040.)
    raw = (json.dumps(result, indent=2) + '\n').encode()
    (dest/'manifest.json').write_bytes(raw)
    report = pr5.collection(job, {'version': 1})
    assert report['from_model_load_s'] == 90. and report['model_load_s'] == 4.
    assert report['pr5_gpu_hours'] == result['gpu_hours']
    assert report['manifest_sha256'] == sha256(raw).hexdigest()
    with pytest.raises(ValueError):
        pr5.collection(job, {'version': 2})


@pytest.mark.parametrize("job", ["hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r3"], indirect=True)
def test_paired_worker_uses_bound_bytes_and_keeps_stale_manifest_separate(job):
    package = pr5.issued_package(job)
    dest = job / "collected/selector_pr5"
    ref, attempt = package["ref"], "a1" * 16
    check = dict(ref=ref, version=1, protocol="C4-v35-015", requested_rows=168, started_pr5=False,
                 n_rendered=0, status="ALLOCATION_MISMATCH", allocation_check_s=2., allocation_check_gpu_hours=2/900)
    raw_name = attempt + "_frozen_hardware_check.json"
    raw = json.dumps(check).encode()
    issued = json.dumps(dict(check, attempt_id=attempt)).encode()
    (dest / raw_name).write_bytes(raw)
    (dest / "hardware_check.json").write_bytes(issued)
    (dest / "manifest.json").write_bytes(b'{"from":"previous attempt"}')
    assert pr5.collection(job, {"version": 1})["status"] == "UNBOUND_HARDWARE_CHECK"

    proc = dict(ref=ref, version=1, attempt_id=attempt, pid=10, ppid=5,
                cuda_visible_devices_at_entry=None, torch_version="fixture", cuda_version="fixture",
                driver_devices=[{"name": "T4"}]*2, cuda_devices=[{"name": "T4"}]*2)
    pair = dict(ref=ref, version=1, attempt_id=attempt, frozen_source_sha256=package["frozen_source_sha256"],
                diagnostic_gpu_hours=0.001, parent=proc, child=dict(proc, pid=11, ppid=10),
                pr5_entry=dict(proc, role="pr5", torch_imported_at_entry=False), original_outputs={
                    "hardware_check.json": dict(bound=True, raw_path=raw_name,
                                                frozen_sha256=sha256(raw).hexdigest(),
                                                issued_sha256=sha256(issued).hexdigest()),
                    "manifest.json": dict(bound=False)})
    (dest / "device_pair.json").write_text(json.dumps(pair))
    report = pr5.collection(job, {"version": 1})
    assert report["status"] == "ALLOCATION_MISMATCH" and report["device_pair_status"] == "OBSERVED"
    assert report["bound_outputs"] == ["hardware_check.json"] and report["attempt_id"] == attempt
    assert report["unbound_manifest_sha256"] == sha256((dest / "manifest.json").read_bytes()).hexdigest()
    assert "pr5_gpu_hours" not in report
    (dest / raw_name).write_bytes(issued)
    with pytest.raises(ValueError, match="original bytes"):
        pr5.collection(job, {"version": 1})
