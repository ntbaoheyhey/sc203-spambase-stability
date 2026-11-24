"""User-authorized checkpoint stop of the existing selected scorer; no new pass."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import time

ROOT = Path('outputs/v16_20261108T162135Z')
DEST = ROOT / 'v19/user-stop'
LOCAL = ROOT / 'local-only/b1-selected-test'


def now():
    return datetime.now(timezone.utc).isoformat()


def fresh(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')
        stream.flush()
        os.fsync(stream.fileno())


def process(pid):
    result = subprocess.run(['ps', '-p', str(pid), '-o', 'stat=,command='],
                            capture_output=True, text=True)
    line = result.stdout.strip()
    assert result.returncode == 0 and 'scripts/v19/run_selected.py' in line
    assert not line.startswith('Z')
    return line.split()[0]


def inventory():
    return dict(
        completed=len(list((LOCAL/'samples').glob('*-complete.json'))),
        pending_score_intents=[str(p) for p in (LOCAL/'scores').glob('*/*/intent.json')
            if not (p.parent/'result.json').exists() or not (p.parent/'complete.json').exists()],
        pending_render_intents=[str(p) for p in (LOCAL/'renders/selected').glob('*/intent.json')
            if not (p.parent/'result.json').exists()])


def suspend(pid):
    process(pid)
    os.kill(pid, signal.SIGSTOP)
    for _ in range(100):
        if process(pid).startswith('T'):
            return
        time.sleep(.01)
    raise RuntimeError('Suspend not observed; no STOP file written')


def start():
    DEST.mkdir(exist_ok=False)
    pid = json.loads((ROOT/'v19/selected-dispatch.json').read_text())['pid']
    process(pid)
    fresh(DEST/'intent.json', dict(utc=now(), pid=pid,
        user_request='checkpoint C dung luon',
        action='Suspend existing scorer, finish an in-flight request if needed, then cooperative stop at a durable boundary; stop watcher',
        new_scoring_passes=0, new_controllers=0))
    suspend(pid)
    fresh(ROOT/'watch/STOP_WATCHER', dict(utc=now(), reason='Explicit user checkpoint-and-stop request'))
    value = dict(utc=now(), pid=pid, state='SUSPENDED', **inventory())
    fresh(DEST/'suspended.json', value)
    print(json.dumps(value), flush=True)


def finish():
    pid = json.loads((DEST/'intent.json').read_text())['pid']
    assert process(pid).startswith('T')
    observations = []
    # Never set root STOP while an intended metric lacks a persisted result:
    # its post-compute verifier would otherwise discard that in-flight output.
    for _ in range(300):
        row = inventory()
        observations.append(dict(utc=now(), **row))
        if not row['pending_score_intents'] and not row['pending_render_intents']:
            fresh(DEST/'durable-boundary.json', dict(utc=now(), pid=pid,
                observations=observations, no_unpersisted_intents=True))
            fresh(Path('STOP'), dict(utc=now(), user_request='checkpoint C dung luon',
                checkpoint=str(DEST/'durable-boundary.json'), wait_for_user=True))
            os.kill(pid, signal.SIGCONT)
            fresh(DEST/'cooperative-stop-issued.json', dict(utc=now(), pid=pid,
                completed=row['completed'], new_controllers=0, new_scoring_passes=0))
            print(json.dumps(dict(status='COOPERATIVE_STOP_ISSUED', **row)), flush=True)
            return
        os.kill(pid, signal.SIGCONT)
        time.sleep(.10)
        suspend(pid)
    fresh(DEST/'still-suspended.json', dict(utc=now(), pid=pid, observations=observations))
    print(json.dumps(dict(status='SUSPENDED_PENDING_REQUEST', **inventory())), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['start', 'finish'])
    args = parser.parse_args()
    start() if args.action == 'start' else finish()
