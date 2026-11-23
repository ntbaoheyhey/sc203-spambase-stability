from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c2'))
import package_pr5_timing as pr5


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
