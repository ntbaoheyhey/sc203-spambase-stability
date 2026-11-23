"""Observe an inherited parent/child GPU allocation before the frozen PR5 timing run."""
import csv
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
import uuid


def write_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def process_entry(context, role):
    return dict(ref=context['ref'], version=context['version'], attempt_id=context['attempt_id'],
                role=role, pid=os.getpid(), ppid=os.getppid(), executable=sys.executable,
                cuda_visible_devices_at_entry=os.environ.get('CUDA_VISIBLE_DEVICES'),
                torch_imported_at_entry='torch' in sys.modules)


def observe(entry):
    errors = {}
    entry.update(driver_devices=None, cuda_devices=None, torch_version=None, cuda_version=None, errors=errors)
    try:
        command = ['nvidia-smi', '--query-gpu=index,uuid,name', '--format=csv,noheader']
        raw = subprocess.check_output(command, text=True, timeout=45)
        entry['driver_devices'] = [dict(index=int(index), uuid=uid.strip(), name=name.strip())
                                   for index, uid, name in csv.reader(raw.splitlines(), skipinitialspace=True)]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        errors['driver'] = type(error).__name__
    try:
        import torch
        entry.update(torch_version=str(torch.__version__), cuda_version=torch.version.cuda)
        devices = []
        for index in range(torch.cuda.device_count()):
            properties = torch.cuda.get_device_properties(index)
            uid = getattr(properties, 'uuid', None)
            devices.append(dict(index=index, name=properties.name, uuid=str(uid) if uid is not None else None))
        entry['cuda_devices'] = devices
    except Exception as error:
        errors['torch'] = type(error).__name__
    return entry


def run_phase(phase, context_path):
    context = json.loads(context_path.read_bytes())
    entry = process_entry(context, phase)
    report_path = Path(context['report'])
    child_path = context_path.parent / 'child.json'
    if phase == 'child':
        write_json(child_path, observe(entry))
        return
    if phase == 'parent':
        started = time.perf_counter()
        child = None
        child_error = None
        try:
            # Spawn before importing Torch in the parent. Both observations inherit the allocation.
            subprocess.run([sys.executable, __file__, 'child', str(context_path)], check=True, timeout=120)
            child = json.loads(child_path.read_bytes())
            if child['attempt_id'] != context['attempt_id'] or child['ppid'] != entry['pid']:
                raise ValueError('Unexpected child identity')
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            child, child_error = None, type(error).__name__
        parent = observe(entry)
        seconds = time.perf_counter() - started
        report = json.loads(report_path.read_bytes())
        report.update(parent=parent, child=child, child_error=child_error, diagnostic_wall_s=seconds,
                      diagnostic_gpu_hours=(len(parent['driver_devices']) * seconds / 3600
                                            if parent['driver_devices'] is not None else None))
        write_json(report_path, report)
        # This is the workload process, below the Kaggle launcher. Exec discards the probe's
        # interpreter and CUDA context while preserving its PID, working directory and environment.
        os.execv(sys.executable, [sys.executable, __file__, 'pr5', str(context_path)])
    if phase != 'pr5':
        raise ValueError('Unknown diagnostic phase')
    report = json.loads(report_path.read_bytes())
    if report['attempt_id'] != entry['attempt_id'] or report['parent']['pid'] != entry['pid']:
        raise ValueError('Fresh PR5 process differs from the observed parent')
    report['pr5_entry'] = entry
    write_json(report_path, report)
    sys.argv = [context['frozen']]
    runpy.run_path(context['frozen'], run_name='__main__')


def bind_output(out, name, before, context, may_bind):
    path = out / name
    after = digest(path)
    binding = dict(before_sha256=before, frozen_sha256=after, issued_sha256=after, bound=False)
    if after is None or after == before or not may_bind:
        return binding
    value = json.loads(path.read_bytes())
    if (value.get('ref'), value.get('version')) != (context['ref'], context['version']):
        return binding
    # Keep the exact bytes produced by the registered code before tagging the issued metadata.
    raw_path = out / (context['attempt_id'] + '_frozen_' + name)
    if raw_path.exists() and digest(raw_path) != after:
        raise ValueError('A different raw PR5 artifact already exists')
    raw_path.write_bytes(path.read_bytes())
    value['attempt_id'] = context['attempt_id']
    write_json(path, value)
    binding.update(bound=True, raw_path=raw_path.name, issued_sha256=digest(path))
    return binding


def main(spec, out):
    frozen = spec['frozen_source'].encode()
    if hashlib.sha256(frozen).hexdigest() != spec['frozen_source_sha256']:
        raise ValueError('Frozen PR5 source digest differs')
    out.mkdir(parents=True, exist_ok=True)
    report_path = (out / 'device_pair.json').resolve()
    if report_path.is_file():
        previous = report_path.read_bytes()
        archive = out / ('previous_device_pair_' + hashlib.sha256(previous).hexdigest() + '.json')
        if not archive.exists():
            archive.write_bytes(previous)
    identity = dict(ref=spec['ref'], version=spec['version'], attempt_id=uuid.uuid4().hex)
    report = dict(identity, launcher=process_entry(identity, 'launcher'), frozen_source_sha256=spec['frozen_source_sha256'])
    write_json(report_path, report)
    before = {name: digest(out / name) for name in ('hardware_check.json', 'manifest.json')}
    with tempfile.TemporaryDirectory(prefix='sc203-selector-') as tmp:
        directory = Path(tmp)
        helper = directory / 'probe.py'
        helper.write_text(spec['observer_source'] + "\nif __name__ == '__main__':\n    run_phase(sys.argv[1], Path(sys.argv[2]))\n")
        workload = directory / 'registered_pr5.py'
        workload.write_bytes(frozen)
        context = dict(identity, frozen=str(workload), report=str(report_path))
        config = directory / 'context.json'
        write_json(config, context)
        result = subprocess.run([sys.executable, str(helper), 'parent', str(config)])
    report = json.loads(report_path.read_bytes())
    observed_entry = 'pr5_entry' in report and report['attempt_id'] == identity['attempt_id']
    check = bind_output(out, 'hardware_check.json', before['hardware_check.json'], identity, observed_entry)
    rendered = check['bound'] and json.loads((out / 'hardware_check.json').read_bytes()).get('started_pr5') is True
    manifest = bind_output(out, 'manifest.json', before['manifest.json'], identity, rendered)
    report.update(pr5_exit_code=result.returncode, original_outputs={'hardware_check.json': check, 'manifest.json': manifest})
    write_json(report_path, report)
    result.check_returncode()
