"""One-time queue extension activation, only in the existing dispatcher's idle window."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import time


def processes():
    rows = []
    for line in subprocess.check_output(['ps', '-axo', 'pid=,ppid=,args='], text=True).splitlines():
        fields = line.split(maxsplit=2)
        if len(fields) == 3:
            rows.append((int(fields[0]), int(fields[1]), fields[2]))
    return rows


def dispatchers(rows):
    return [r for r in rows if 'scripts/v25/dispatch_mentor_cpu.py --watch' in r[2]
            and Path(r[2].split()[0]).name in ('Python', 'python', 'python3', 'python3.11')]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--receipt', default='outputs/v28/provenance/dispatcher_v0_queue.json')
    parser.add_argument('--reason', default='Reload the committed SC203 CPU queue extension')
    args = parser.parse_args()
    receipt_path = Path(args.receipt)
    assert receipt_path.parent == Path('outputs/v28/provenance')
    assert not receipt_path.exists(), 'Preserve prior dispatcher receipts; choose a new path'
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    source = Path('scripts/v25/dispatch_mentor_cpu.py')
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(source)]) == source.read_bytes()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    initial = dispatchers(processes()); assert len(initial) == 1
    old = initial[0][0]
    log = Path('.qa/v28/cpu_dispatch.log')
    deadline = time.monotonic()+60
    while True:
        rows = processes(); assert dispatchers(rows) == initial, 'Dispatcher changed; do not replace'
        children = [r for r in rows if r[1] == old]
        records = []
        for line in log.read_text().splitlines()[-10:]:
            try: record = json.loads(line)
            except json.JSONDecodeError: continue
            if record.get('event') == 'CPU_QUEUE': records.append(record)
        age = (datetime.now(timezone.utc)-datetime.fromisoformat(records[-1]['utc'])).total_seconds() if records else 999
        if 0 <= age < 30 and all(Path(r[2].split()[0]).name == 'caffeinate' for r in children):
            os.kill(old, signal.SIGTERM)
            break
        assert time.monotonic() < deadline, 'No proven idle window; original process stays alive'
        time.sleep(1)
    for _ in range(50):
        if not dispatchers(processes()): break
        time.sleep(.1)
    else: raise RuntimeError('Original remains; no replacement was started')
    with Path('.qa/v25j/cpu_dispatch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(lock, fcntl.LOCK_UN)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    command = ['caffeinate', '-i', str(Path('.qa/v15-remote/bin/python').absolute()),
               str(source), '--watch', '--max-hours', '48']
    with log.open('a') as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(50):
        new = dispatchers(processes())
        if len(new) == 1: break
        assert len(new) == 0, 'Unexpected second dispatcher'
        time.sleep(.1)
    else: raise RuntimeError('No new dispatcher observed; inspect log')
    Path('.qa/v28/cpu_dispatch.pid').write_text(str(new[0][0])+'\n')
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), old_pid=old,
        launch_pid=process.pid, dispatcher_pid=new[0][0], observed_process=new[0][2],
        helper_processes=[r for r in processes() if r[1] == new[0][0]],
        exactly_one_dispatcher=True, idle_window_verified=True, kaggle_jobs_cancelled=0,
        source=str(source), commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        reason=args.reason, log=str(log))
    with receipt_path.open('x') as stream:
        stream.write(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__': main()
