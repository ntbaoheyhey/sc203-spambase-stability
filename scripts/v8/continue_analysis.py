"""Wait for recognized R2 shards, audit, then run the sealed CPU analysis once."""
import fcntl
import os
import re
import subprocess
import threading
import time
from pathlib import Path

from sonic_refine.common import now, read_json, sha, write_json

OUT = Path('outputs/v8_20261107T051659Z')
SCIENCE = '../../.venv/bin/python'
GROUPS = [g + '-fad_' + k for g in ('all', 'single', 'multi') for k in ('original', 'v5')]


def guard():
    if Path('STOP').exists():
        raise InterruptedError('STOP requested; preserve partial bootstrap blocks')


def check_ready():
    guard()
    for index in (1, 2):
        path = OUT / f'r2-s{index}/verification.json'
        if not path.exists():
            return False
        assert read_json(path)['status'] == 'verified', 'Shard not recognized'
    return True


def check_locks():
    for name in ('r1-lock.json', 'audio-adapter-lock.json', 'r2-analysis-code-lock.json'):
        for path, expected in read_json(OUT / name)['files'].items():
            assert sha(path) == expected, 'Sealed source changed: ' + path


def redact(value):
    token = os.environ.get('KAGGLE_API_TOKEN')
    if token:
        value = value.replace(token, '[redacted]')
    value = value.replace(str(Path.cwd()), '.').replace(str(Path.home()), 'runtime-home')
    value = re.sub(r'(https?://[^\s?]+)\?[^\s]+', r'\1?[redacted]', value)
    return re.sub(r'File "(/[^"\n]+)"', lambda m: 'File "runtime-path/' + Path(m[1]).name + '"', value)


def drain(process, stream):
    for line in process.stdout:
        stream.write(redact(line))
        stream.flush()


def run_batch(commands, label):
    """At most two CPU processes; no GPU or upload entrypoint is reachable here."""
    assert 1 <= len(commands) <= 2
    guard()
    environment = dict(os.environ, PYTHONPATH='outputs/v5_panel_20261106T025157Z/verify-deps:src',
                       OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1',
                       OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONUNBUFFERED='1')
    folder = OUT / 'analysis-driver-logs'
    folder.mkdir(exist_ok=True)
    jobs = []
    try:
        for index, command in enumerate(commands):
            assert command[0] in ('audit_registry.py', 'aggregate_r2.py', 'report_r2.py')
            stream = (folder / f'{label}-{index}-{time.time_ns()}.log').open('x')
            process = subprocess.Popen([SCIENCE, 'scripts/v8/' + command[0], *command[1:]],
                                       env=environment, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            reader = threading.Thread(target=drain, args=(process, stream))
            reader.start()
            jobs.append((process, stream, reader))
        deadline = time.monotonic() + 3600
        while any(process.poll() is None for process, _, _ in jobs):
            guard()
            if any(process.poll() not in (None, 0) for process, _, _ in jobs):
                raise RuntimeError('CPU analysis failed; inspect retained log, no automatic retry')
            if time.monotonic() >= deadline:
                raise TimeoutError('CPU analysis stage exceeded one hour')
            time.sleep(2)
        assert all(process.returncode == 0 for process, _, _ in jobs), 'CPU analysis failed'
    finally:
        for process, stream, reader in jobs:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            reader.join()
            process.stdout.close()
            stream.close()


def main():
    with (OUT / '.analysis-driver.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        check_locks()
        print({'utc': now(), 'status': 'waiting_for_two_verified_shards'}, flush=True)
        deadline = time.monotonic() + 12 * 3600
        while not check_ready():
            # A terminal orchestration failure requires agent inspection, not
            # a second driver or an unbounded wait for a nonexistent receipt.
            if list(OUT.glob('driver-stop-*.json')) or list(OUT.glob('launcher-stop-*.json')):
                raise RuntimeError('R2 orchestration stopped; inspect its receipt before analysis')
            if time.monotonic() >= deadline:
                raise TimeoutError('Waiting for R2 verification expired')
            time.sleep(30)
        check_locks()
        run_batch([['audit_registry.py', '--write-receipt']], 'registry')
        final = OUT / 'r2-analysis/summary.json'
        if not final.exists():
            for start in range(0, len(GROUPS), 2):
                run_batch([['aggregate_r2.py', '--only-fad', group] for group in GROUPS[start:start + 2]],
                          'fad-' + str(start))
                print({'utc': now(), 'status': 'bootstrap_pair_completed', 'groups': GROUPS[start:start + 2]}, flush=True)
            run_batch([['aggregate_r2.py']], 'aggregate')
        summary = read_json(final)
        assert all(d['recognized'] for d in summary['decisions'].values()), 'Missing metric; do not issue a table verdict'
        gate_path = OUT / 'r2-gate-F.json'
        report = Path('docs/v8/REPRODUCTION_REPORT.md')
        if not gate_path.exists():
            assert not report.exists(), 'Interrupted report creation; preserve and inspect'
            run_batch([['report_r2.py']], 'report')
        gate = read_json(gate_path)
        assert gate['summary_sha256'] == sha(final) and gate['report_sha256'] == sha(report)
        done = OUT / 'r2-analysis-completion.json'
        if not done.exists():
            write_json(done, {'utc': now(), 'status': 'reported_pending_agent_R3_R4',
                             'summary_sha256': sha(final), 'gate_F_sha256': sha(gate_path),
                             'registry_check_sha256': sha(OUT / 'registry-check.json'),
                             'next': 'agent must review F, document R3 decision and finish authorized R4'})
        print({'utc': now(), 'status': 'reported_pending_agent_R3_R4', 'decision': gate['decision']}, flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        receipt = {'utc': now(), 'status': 'stopped', 'error_type': type(error).__name__,
                   'reason': redact(str(error)),
                   'action': 'inspect stage receipts/logs; no upload, inference or retry by this driver'}
        write_json(OUT / f'analysis-driver-stop-{time.time_ns()}.json', receipt)
        print(receipt, flush=True)
        raise SystemExit(1)
