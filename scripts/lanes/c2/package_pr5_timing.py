"""Import the frozen C3 producer issued for the C1-190 selector timing run."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from dispatch_io_c2 import read_json, write_json
from pr5_boundary_clock import shared_clock_evidence

ROOT = Path(__file__).resolve().parents[3]
REF = 'doanemily/sc203-c2-v35-selector-pr5-timing-r1'
JOB = REF.split('/sc203-')[1]
PACKAGE_SHA = '0228374400afb60966005c698fcf782ff49bba9504fe47facbb52be0789ce89c'
ISSUED_PACKAGES = {
    REF: PACKAGE_SHA,
    'doanemily/sc203-c2-v35-selector-pr5-timing-r2': '47bef45c77b4e2dfd607eb5c96eccf6677103be20d801f9b3db72aeb50f033f8',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r3': '360b0c6c6f15d5941da0b112feef4370d294e767d189b9dcdd0958e8d4e1d27d',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r4': '08041ba7d673ff68ea749bd95e6af9c6128cc596972a4f0842d0df5f5fdc4e0c',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r5': '7860ac9281e7f90bc22313a785474fe4b292788cad828c9181393a3ad41bffb4',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r6': 'fcf32a30517a97ea7c474b695a9c23f47fb500a0e378685133cf3219226c63b4',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r7': 'ced6123beaac97782f9b562d12fdb19fcb6042ebb93f4cea2f15630fd6fa02a5',
    'hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r8': '283729050062720753bdc7980a1ccc2b88e4de87bed58a8d2d09c272ed581072',
}
PR5_PIN = '83ce298eac92c06251fcd123d2893c618c89d58a'


def issued_package(folder):
    raw = (folder / 'package.json').read_bytes()
    package = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != ISSUED_PACKAGES.get(package.get('ref')):
        raise ValueError('Expected a pinned C1-190 timing package for this producer')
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
    if 'device_report' in package:
        manifest['device_report'] = package['device_report']
        manifest['collect_paths'].append(package['device_report'])
    if 'gate_child_report' in package:
        manifest['collect_paths'].append(package['gate_child_report'])
    if 'gate_spawn_report' in package:
        manifest['collect_paths'].append(package['gate_spawn_report'])
    if 'gate_parent_report' in package:
        manifest['gate_parent_report'] = package['gate_parent_report']
        manifest['collect_paths'].append(package['gate_parent_report'])
    if 'runtime_preparation_report' in package:
        manifest['collect_paths'].append(package['runtime_preparation_report'])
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


def device_pair_evidence(collected, package):
    path = collected / package['device_report']
    if not path.is_file():
        return dict(device_pair_status='MISSING', bound_outputs=[])
    raw = path.read_bytes()
    pair = json.loads(raw)
    ref, attempt = package['ref'], pair['attempt_id']
    if ((pair['ref'], pair['version'], pair['frozen_source_sha256']) !=
            (ref, 1, package['frozen_source_sha256']) or not re.fullmatch(r'[0-9a-f]{32}', attempt)):
        raise ValueError('Device report identifies a different frozen PR5 attempt')
    result = dict(device_pair_status='PARTIAL', attempt_id=attempt,
                  device_pair_sha256=hashlib.sha256(raw).hexdigest(), bound_outputs=[],
                  diagnostic_gpu_hours=pair.get('diagnostic_gpu_hours'))
    for key in ('parent', 'child', 'pr5_entry'):
        proc = pair.get(key)
        if proc and (proc['ref'], proc['version'], proc['attempt_id']) != (ref, 1, attempt):
            raise ValueError('Paired process belongs to a different attempt')
    parent, child, entry = (pair.get(k) for k in ('parent', 'child', 'pr5_entry'))
    if parent and child and entry:
        if child['ppid'] != parent['pid'] or parent['pid'] != entry['pid'] or child['pid'] == parent['pid']:
            raise ValueError('Device observations do not trace to the same PR5 worker')
        if all(proc.get('driver_devices') is not None and proc.get('cuda_devices') is not None
               and 'cuda_visible_devices_at_entry' in proc and proc.get('torch_version')
               and proc.get('cuda_version') for proc in (parent, child)):
            result['device_pair_status'] = 'OBSERVED'
    for name in ('hardware_check.json', 'manifest.json'):
        bound = pair.get('original_outputs', {}).get(name, {})
        if not bound.get('bound'):
            continue
        frozen_name = f'{attempt}_frozen_{name}'
        if bound['raw_path'] != frozen_name:
            raise ValueError('Unexpected path for raw PR5 evidence')
        frozen = (path.parent / frozen_name).read_bytes()
        issued = (path.parent / name).read_bytes()
        tagged = json.loads(issued)
        if (hashlib.sha256(frozen).hexdigest() != bound['frozen_sha256']
                or hashlib.sha256(issued).hexdigest() != bound['issued_sha256']
                or tagged.pop('attempt_id', None) != attempt or json.loads(frozen) != tagged
                or (tagged.get('ref'), tagged.get('version')) != (ref, 1)):
            raise ValueError('PR5 evidence disagrees with the original bytes or attempt')
        result['bound_outputs'].append(name)
    return result


def spawn_mask_evidence(path, child, pr5_entry, shared_clock=False):
    if not path.is_file():
        return dict(gate_spawn_status='MISSING')
    raw = path.read_bytes()
    spawn = json.loads(raw)
    result = dict(gate_spawn_status='UNBOUND', gate_spawn_sha256=hashlib.sha256(raw).hexdigest())
    if (any(spawn[k] != child[k] for k in ('ref', 'version', 'attempt_id'))
            or spawn['pid'] != child['ppid'] or spawn['pid'] != pr5_entry['pid']
            or spawn['env_argument'] != 'inherited'):
        return result
    if shared_clock:
        try:
            start, end = spawn['call_start'], spawn['call_end']
            points = [start['perf_ns'], child['started_perf_ns'], child['ended_perf_ns'], end['perf_ns']]
            if (not all(type(ns) is int for ns in points) or points != sorted(points)
                    or (start['unix_ns'], end['unix_ns']) != (spawn['before_call_unix_ns'], spawn['after_call_unix_ns'])):
                return result
        except (KeyError, TypeError):
            return result
    elif not spawn['before_call_unix_ns'] <= child['started_unix_ns'] <= child['ended_unix_ns'] <= spawn['after_call_unix_ns']:
        return result
    parent = spawn['mask']
    initial = child['initial_exec_mask']
    entry = child['mask_at_python_entry']
    result.update(gate_spawn_status='PARTIAL', mask_boundary=dict(
        parent_pid=spawn['pid'], child_pid=child['pid'], pr5_entry=pr5_entry['cuda_visible_devices_at_entry'],
        before_spawn=parent, child_exec=initial, child_python_entry=entry,
        before_call_unix_ns=spawn['before_call_unix_ns'], after_call_unix_ns=spawn['after_call_unix_ns']))
    if shared_clock:
        envelope = spawn.get('shared', {})
        if not isinstance(envelope, dict):
            envelope = {}
        result['mask_boundary']['shared_spawn'] = dict(sample=envelope.get('sample'), sha256=envelope.get('sha256'),
                                                      call_start=start, call_end=end)
        result['mask_boundary']['child_perf_ns'] = [child['started_perf_ns'], child['ended_perf_ns']]
    if (initial.get('status') == 'OBSERVED' and len(initial['values']) <= 1
            and 'libc' in parent and 'libc' in entry and entry['python'] == child['cuda_visible_devices_at_entry']):
        result['gate_spawn_status'] = 'OBSERVED'
    return result


def parent_mask_evidence(path, report, check, shared_clock=False):
    if not path.is_file():
        return dict(gate_parent_status='MISSING')
    raw = path.read_bytes()
    trace = json.loads(raw)
    result = dict(gate_parent_status='UNBOUND', gate_parent_sha256=hashlib.sha256(raw).hexdigest())
    boundary = report.get('mask_boundary')
    if (not boundary or report.get('gate_child_status') != 'OBSERVED'
            or any(trace.get(k) != check.get(k) for k in ('ref', 'version', 'attempt_id'))
            or not trace.get('attempt_id') or trace.get('pid') != boundary['parent_pid']):
        return result
    result['gate_parent_status'] = 'PARTIAL'
    samples = trace.get('samples', [])
    stages = ['pr5_entry', 'before_run_path', 'script_entry', 'gate_entry', 'allocation_start',
              'before_driver', 'after_driver', 'before_spawn']
    if [row['stage'] for row in samples] != stages:
        return result
    if shared_clock:
        result.update(shared_clock_evidence(trace, boundary, check))
    else:
        start, stop = trace['trace_start_unix_ns'], trace['trace_stop_unix_ns']
        times = [start, *[row['unix_ns'] for row in samples], stop, boundary['before_call_unix_ns']]
        if times != sorted(times) or any(not start <= row['unix_ns'] <= stop for row in trace['mapping_calls']):
            return result
    pre_gate = (trace['allocation_start_perf_ns'] - trace['trace_start_perf_ns']) / 1e9
    if pre_gate < 0 or pre_gate != trace['before_allocation_check_s']:
        return result
    profile = trace['profile_state']
    result.update(gate_parent_status='OBSERVED' if profile == 'released' else 'STAGES_ONLY',
                  parent_profile_state=profile, parent_mapping_call_count=len(trace['mapping_calls']),
                  parent_stage_masks={row['stage']: row['mask'] for row in samples},
                  last_parent_sample_matches_spawn=samples[-1]['mask'] == boundary['before_spawn'],
                  parent_before_allocation_s=pre_gate,
                  parent_before_allocation_gpu_hours=(pre_gate * len(check['driver_devices']) / 3600
                                                      if check.get('driver_devices') else None))
    if shared_clock and result['shared_sample_status'] != 'OBSERVED':
        result['gate_parent_status'] = 'PARTIAL'
    return result


def runtime_preparation_evidence(collected, package):
    path = collected / package['runtime_preparation_report']
    if not path.is_file():
        return dict(runtime_preparation_status='UNAVAILABLE')
    raw = path.read_bytes()
    record = json.loads(raw)
    begin, end = record['start_perf_ns'], record['end_perf_ns']
    if (record['ref'] != package['ref'] or record['version'] != 1
            or record['bootstrap'] != package['runtime_source_sha256']
            or record['status'] not in ('FAILED', 'COMPLETE')
            or not all(type(value) is int for value in (begin, end)) or end < begin
            or record['elapsed_s'] != (end - begin) / 1e9):
        raise ValueError('Runtime preparation does not match the pinned job or monotonic interval')
    return dict(runtime_preparation_status=record['status'], runtime_preparation_wall_s=record['elapsed_s'],
                runtime_preparation_sha256=hashlib.sha256(raw).hexdigest())


def collection(folder, manifest):
    package = issued_package(folder)
    ref = package['ref']
    if manifest.get('kernel_ref', ref) != ref:
        raise ValueError('PR5 job belongs to a different producer')
    collected = folder / 'collected'
    check_path = collected / package['hardware_check']
    render_path = collected / package['output_manifest']
    pair = device_pair_evidence(collected, package) if 'device_report' in package else {}
    if 'runtime_preparation_report' in package:
        pair.update(runtime_preparation_evidence(collected, package))
        if check_path.is_file() and pair['runtime_preparation_status'] != 'COMPLETE':
            raise ValueError('Hardware check requires completed offline preparation for this job')
    if not check_path.is_file():
        return dict(pair, status='HARDWARE_CHECK_UNAVAILABLE', n_ready=0, n_sources=0)
    check = read_json(check_path)
    if 'runtime_preparation_wall_s' in pair and check.get('driver_devices'):
        pair['runtime_preparation_gpu_hours'] = pair['runtime_preparation_wall_s'] * len(check['driver_devices']) / 3600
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
    report = dict(pair, status=check['status'], started_pr5=check['started_pr5'], n_ready=0, n_sources=0,
                  hardware_check_sha256=hashlib.sha256(check_path.read_bytes()).hexdigest(),
                  allocation_check_s=check['allocation_check_s'],
                  allocation_check_gpu_hours=check['allocation_check_gpu_hours'])
    if 'gate_child_report' in package:
        child_path = collected / package['gate_child_report']
        report['gate_child_status'] = 'MISSING'
        if child_path.is_file() and pair.get('attempt_id'):
            raw = child_path.read_bytes()
            child = json.loads(raw)
            observations = read_json(collected / package['device_report'])
            entry = observations.get('pr5_entry') or {}
            bound = ('hardware_check.json' in pair['bound_outputs']
                     and (child['ref'], child['version'], child['attempt_id']) ==
                         (ref, manifest['version'], pair['attempt_id'])
                     and child['ppid'] == entry.get('pid') and child['pid'] != child['ppid']
                     and child['gate_names'] == check['cuda_devices'])
            report.update(gate_child_status='OBSERVED' if bound else 'UNBOUND',
                          gate_child_sha256=hashlib.sha256(raw).hexdigest())
            if bound and pair.get('device_pair_status') == 'OBSERVED':
                parent, peer = observations['parent'], observations['child']
                processes = (parent, peer, entry, child)
                report['gate_child_comparison'] = dict(
                    pids=[proc['pid'] for proc in processes],
                    roles=['observer_parent', 'observer_child', 'pr5_entry', 'gate_child'],
                    masks_at_entry=[proc['cuda_visible_devices_at_entry'] for proc in processes],
                    nvidia_masks_at_entry=[proc.get('nvidia_visible_devices_at_entry') for proc in processes],
                    same_executable=len({proc['executable'] for proc in processes}) == 1,
                    same_working_directory=len({proc['cwd'] for proc in processes}) == 1,
                    same_torch_module=parent['torch_file'] == peer['torch_file'] == child['torch_file'],
                    torch_version=child['torch_version'], cuda_version=child['cuda_version'],
                    mask_after_torch_import=child['cuda_visible_devices_after_import'],
                    parent_cuda_uuids=[gpu.get('uuid') for gpu in parent['cuda_devices']],
                    observer_child_cuda_uuids=[gpu.get('uuid') for gpu in peer['cuda_devices']],
                    gate_cuda_uuids=child.get('cuda_uuids'), gate_names=child['gate_names'],
                    gate_runtime_count=child.get('cuda_runtime_count_after_gate'),
                    started_unix_ns=child['started_unix_ns'], ended_unix_ns=child['ended_unix_ns'],
                    errors=child.get('errors', {}))
            if bound and 'gate_spawn_report' in package:
                report.update(spawn_mask_evidence(collected / package['gate_spawn_report'], child, entry,
                                                  shared_clock=package.get('shared_parent_clock', False)))
    if 'gate_parent_report' in package:
        report.update(parent_mask_evidence(collected / package['gate_parent_report'], report, check,
                                           shared_clock=package.get('shared_parent_clock', False)))
    if pair and 'hardware_check.json' not in pair['bound_outputs']:
        return dict(report, status='UNBOUND_HARDWARE_CHECK')
    if not render_path.is_file():
        return dict(report, status='PR5_MANIFEST_UNAVAILABLE') if check['started_pr5'] else report
    if pair and 'manifest.json' not in pair['bound_outputs']:
        report['unbound_manifest_sha256'] = hashlib.sha256(render_path.read_bytes()).hexdigest()
        return dict(report, status='UNBOUND_PR5_MANIFEST') if check['started_pr5'] else report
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
    if pair and pair['device_pair_status'] != 'OBSERVED':
        report['status'] = 'PENDING_DEVICE_PAIR'
    if str(report.get('parent_profile_state', '')).startswith('release_failed_'):
        report['status'] = 'PENDING_PARENT_TRACE'
    if result['setup_s'] is not None and result['model_load_s'] is not None:
        report['from_model_load_s'] = result['pr5_worker_wall_s'] - result['setup_s']
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    print(prepare(parser.parse_args().release))
