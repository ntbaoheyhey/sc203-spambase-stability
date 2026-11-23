"""Import the frozen C3 producer issued for the C1-190 selector timing run."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from dispatch_io_c2 import read_json, write_json

ROOT = Path(__file__).resolve().parents[3]
REF = 'doanemily/sc203-c2-v35-selector-pr5-timing-r1'
JOB = REF.split('/sc203-')[1]
PACKAGE_SHA = '0228374400afb60966005c698fcf782ff49bba9504fe47facbb52be0789ce89c'
ISSUED_PACKAGES = {
    REF: PACKAGE_SHA,
    'doanemily/sc203-c2-v35-selector-pr5-timing-r2': '47bef45c77b4e2dfd607eb5c96eccf6677103be20d801f9b3db72aeb50f033f8',
}
PR5_PIN = '83ce298eac92c06251fcd123d2893c618c89d58a'


def issued_package(folder):
    raw = (folder / 'package.json').read_bytes()
    package = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != ISSUED_PACKAGES.get(package.get('ref')):
        raise ValueError('Expected an original C3-issued C1-190 package for this producer')
    source = (folder / 'run.py').read_bytes()
    if hashlib.sha256(source).hexdigest() != package['source_sha256']:
        raise ValueError('The C2 producer ref or PR5 script differs from the issued package')
    return package


def job_fields(package):
    ref = package['ref']
    owner, slug = ref.split('/')
    meta = {k: package[k] for k in ('code_file', 'is_private', 'enable_gpu', 'enable_tpu',
                                     'enable_internet', 'kernel_sources', 'dataset_sources', 'competition_sources')}
    meta.update(id=ref, title=slug, language='python', kernel_type='script')
    manifest = dict(account=owner, kernel_ref=ref, authority_path='docs/lanes/c2/REQUEST_C2_v34.md',
                    pr5_timing_request='C1-190', data_scope='VAL_SELECTOR', claim_id='H-C1',
                    purpose='Measure upstream PR5 on the 168 registered selector inputs',
                    code_commit=PR5_PIN, script_sha256=package['source_sha256'],
                    timeout_s=package['timeout_s'], planned_sources=package['n_sources'],
                    input_versions={source_ref: 1 for source_ref in package['kernel_sources'] + package['dataset_sources']},
                    result_path=package['output_manifest'], collect_roots=['selector_pr5'],
                    collect_paths=[package['output_manifest'], package['hardware_check']])
    return meta, manifest


def validate_job(folder, manifest, meta, image):
    package = issued_package(folder)
    expected_meta, expected = job_fields(package)
    if (meta != expected_meta or image != package['image']
            or any(manifest.get(k) != v for k, v in expected.items())):
        raise ValueError('C1-190 producer settings or private inputs differ from the C3 release')


def prepare(release):
    package = issued_package(release)
    meta, fields = job_fields(package)
    dest = ROOT / 'outputs/lanes/c2/jobs' / meta['title'].removeprefix('sc203-')
    if dest.exists():
        validate_job(dest, read_json(dest / 'manifest.json'), read_json(dest / 'kernel-metadata.json'), package['image'])
        return dest
    with TemporaryDirectory(dir=dest.parent) as temp:
        staging = Path(temp) / dest.name
        staging.mkdir()
        for name in ('package.json', 'run.py'):
            (staging / name).write_bytes((release / name).read_bytes())
        write_json(staging / 'kernel-metadata.json', meta)
        write_json(staging / 'manifest.json', dict(fields, status='PREPARED'))
        validate_job(staging, fields, meta, package['image'])
        staging.rename(dest)
    return dest


def collection(folder, manifest):
    package = issued_package(folder)
    ref = package['ref']
    if manifest.get('kernel_ref', ref) != ref:
        raise ValueError('PR5 job belongs to a different producer')
    collected = folder / 'collected'
    check_path = collected / package['hardware_check']
    render_path = collected / package['output_manifest']
    if not check_path.is_file():
        return dict(status='HARDWARE_CHECK_UNAVAILABLE', n_ready=0, n_sources=0)
    check = read_json(check_path)
    if ((check['ref'], check['version']) != (ref, manifest['version'])
            or check['protocol'] != 'C4-v35-015' or check['requested_rows'] != package['n_rows']):
        raise ValueError('Hardware check belongs to a different PR5 attempt')
    if check['started_pr5']:
        t4_names = {'t4', 'tesla t4', 'nvidia t4', 'nvidia tesla t4'}
        observed = (check.get('driver_devices', []), check.get('cuda_devices', []))
        if check['status'] != 'ELIGIBLE' or any(
                len(devices) != 2 or any(name.casefold() not in t4_names for name in devices)
                for devices in observed):
            raise ValueError('Started PR5 without the registered two driver and two CUDA-visible T4s')
    elif check.get('n_rendered') != 0:
        raise ValueError('Stopped PR5 preflight reported rendered rows')
    report = dict(status=check['status'], started_pr5=check['started_pr5'], n_ready=0, n_sources=0,
                  hardware_check_sha256=hashlib.sha256(check_path.read_bytes()).hexdigest(),
                  allocation_check_s=check['allocation_check_s'],
                  allocation_check_gpu_hours=check['allocation_check_gpu_hours'])
    if not render_path.is_file():
        return dict(report, status='PR5_MANIFEST_UNAVAILABLE') if check['started_pr5'] else report
    result = read_json(render_path)
    if ((result['ref'], result['version']) != (ref, manifest['version'])
            or result['recipe'] != package['recipe'] or result['roster_sha256'] != package['roster_sha256']
            or result['n_requested'] != package['n_rows']):
        raise ValueError('Unexpected selector PR5 render evidence')
    report['manifest_sha256'] = hashlib.sha256(render_path.read_bytes()).hexdigest()
    if not check['started_pr5']:
        if (result['status'] != 'PARTIAL'
                or any(result[k] != 0 for k in ('n_ready', 'n_new', 'n_reused', 'new_audio_seconds'))
                or result['setup_s'] is not None or result['model_load_s'] is not None
                or len(result['rows']) != result['n_requested']
                or any(row['status'] != 'PENDING' or any(row.get(k) for k in ('x','s','latent'))
                       for row in result['rows'])):
            raise ValueError('Stopped PR5 preflight has conflicting render evidence')
        report.update(initial_manifest_status=result['status'], n_pending=len(result['rows']), new_audio_seconds=0)
        return report
    report.update({k: result[k] for k in ('status', 'n_ready', 'n_new', 'n_reused', 'setup_s',
                                          'model_load_s', 'pr5_worker_wall_s', 'new_audio_seconds')})
    report.update(n_sources=result['n_sources_ready'], pr5_gpu_hours=result['gpu_hours'])
    if result['setup_s'] is not None and result['model_load_s'] is not None:
        report['from_model_load_s'] = result['pr5_worker_wall_s'] - result['setup_s']
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    print(prepare(parser.parse_args().release))
