"""Run unchanged full and vocal workers in separate sequential processes."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

COMPONENTS = {
    'main': ('src.lanes.c3.eval.devfit_score_worker', 'c3-v33-devfit-scores'),
    'vocal': ('src.lanes.c3.eval.vocal_worker_v33', 'c3-v33-vocal'),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def launch_component(name, spec, source_root, destination, timeout_s):
    module, result_root = COMPONENTS[name]
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    for relative, digest in spec['source_hashes'].items():
        relative = Path(relative)
        assert not relative.is_absolute() and '..' not in relative.parts
        source = Path(source_root) / relative
        assert sha(source) == digest
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    (destination / 'spec.json').write_text(json.dumps(spec, allow_nan=False) + '\n')
    # A real file survives the pinned bootstrap's os.execv restart unchanged.
    launcher = ('import json,sys\nfrom pathlib import Path\n'
                'sys.path.insert(0,str(Path.cwd()))\n'
                'from ' + module + ' import main\n'
                'main(json.loads(Path("spec.json").read_text()))\n')
    (destination / 'run_component.py').write_text(launcher)
    environment = dict(os.environ)
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    started = time.monotonic()
    timed_out = False
    with (destination / 'worker.log').open('w') as log:
        process = subprocess.Popen([sys.executable, '-B', 'run_component.py'], cwd=destination,
                                   env=environment, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        try:
            process.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            # Include pip/ViSQOL descendants; never leave a timed-out child on GPU.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
    path = destination / result_root / 'result.json'
    rows = destination / result_root / 'rows.jsonl'
    result = json.loads(path.read_text()) if path.exists() else None
    return dict(component=name, process_id=process.pid, returncode=process.returncode,
                timed_out=timed_out, process_wall_s=time.monotonic() - started,
                timeout_s=timeout_s, result_status=result.get('status') if result else None,
                result_sha256=sha(path) if result else None,
                n_score_rows=result.get('n_score_rows') if result else None,
                rows_sha256=sha(rows) if rows.exists() else None,
                separate_process=True, numerical_sources_unchanged=True)


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Scientific workers execute on Kaggle only'
    started = time.monotonic()
    source_root = Path.cwd()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest
    budget = spec['gpu_budget']
    assert budget['submission_authorized'] is True
    assert budget['allocated_gpu_count'] == 2 and budget['server_timeout_seconds'] == 7200
    assert budget['reserved_gpu_hours'] == 4 and budget['failure_refund_allowed'] is False
    limits = spec['component_timeout_seconds']
    assert limits == {'main': 6000, 'vocal': 900}
    assert spec['worker_deadline_seconds'] == 6900
    output = Path('c3-v33-full-vocal'); output.mkdir(exist_ok=False)
    components = []
    for name in ['main', 'vocal']:
        remaining = spec['worker_deadline_seconds'] - (time.monotonic() - started) - 30
        if remaining <= 0:
            components.append(dict(component=name, result_status='NOT_STARTED_DEADLINE',
                                   timed_out=True, n_score_rows=0))
            continue
        component = dict(spec['components'][name], account=spec['account'], code_commit=spec['code_commit'])
        report = launch_component(name, component, source_root, output / name, min(limits[name], remaining))
        components.append(report)
        print(json.dumps(report), flush=True)
        (output / 'progress.json').write_text(json.dumps(components, indent=2) + '\n')
    expected = len(spec['items']) * len(spec['candidate_arms'])
    complete = all(c.get('returncode') == 0 and c['result_status'] == 'COMPLETE'
                   and c['n_score_rows'] == expected and not c['timed_out'] for c in components)
    result = dict(status='COMPLETE_COMPONENT_RUNS' if complete else 'PARTIAL_CHECKPOINT',
                  components=components, expected_rows_per_component=expected,
                  split_lock_sha256=spec['split_lock_sha256'], request_sha256=spec['request_sha256'],
                  source_hashes=spec['source_hashes'], gpu_budget=budget,
                  component_timeout_seconds=limits, worker_deadline_seconds=spec['worker_deadline_seconds'],
                  worker_deadline_scope='From parent start; server timeout also includes pre-script startup',
                  wall_s=time.monotonic() - started, gate_eligible=False,
                  score_join_applied=False, numerical_sources_unchanged=True,
                  full_certification=False, billed_gpu_hours=None)
    (output / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
