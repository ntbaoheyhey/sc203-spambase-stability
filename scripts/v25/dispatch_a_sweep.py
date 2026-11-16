"""Submit only the committed Phase A plan as observed GPU slots become free."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v24'))
from kaggle_access import authenticate
from a_budget import load as phase_a_budget

ACTIVE = {'QUEUED', 'RUNNING', 'SUBMITTED', 'SUBMITTING', 'CANCEL_REQUESTED'}
TERMINAL = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}


def write(path, row):
    path.write_text(json.dumps(row, indent=2) + '\n')


def check_local():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'


def command(*args):
    proc = subprocess.run([sys.executable, *args], capture_output=True, text=True)
    # Do not echo HTTP exceptions, credential-bearing URLs or raw API responses.
    if proc.returncode:
        raise RuntimeError('Orchestration command failed: ' + args[0] + '; inspect manifest before retry')


def cycle():
    check_local()
    root = Path('outputs/v25/jobs')
    plan_path = root / 'a-projection-r1/collected/a-projection/result.json'
    digest = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    plan = json.loads(plan_path.read_text())
    assert plan['status'] == 'COMPLETE_A_TIMING_PROJECTION' and plan['total_cap_quota_hours'] <= 32
    assert plan['n_configs'] == 62 and plan['quality_numbers_read'] == 0
    reservation=phase_a_budget()
    paths=reservation['paths']
    # Refresh only known SC203 GPU sessions. Queued sessions count toward two.
    counts = Counter()
    for path in sorted(root.glob('*/manifest.json')):
        row = json.loads(path.read_text())
        if row.get('account') not in {'aajayagh', 'lquangnhtt'} or row['status'] not in ACTIVE:
            continue
        if not json.loads(path.with_name('kernel-metadata.json').read_text())['enable_gpu']:
            continue
        assert row['kernel_ref'].startswith(row['account'] + '/sc203-')
        row['status'] = authenticate(row['account']).kernels_status(row['kernel_ref']).status.name
        row['last_checked_utc'] = datetime.now(timezone.utc).isoformat()
        write(path, row)
        if row['status'] not in TERMINAL:
            counts[row['account']] += 1
    for path in paths:
        row = json.loads(path.read_text())
        if row['status'] in TERMINAL and not row.get('end_utc'):
            command('scripts/v25/job.py', 'collect', str(path.parent))
            row = json.loads(path.read_text())
            if row['status'] == 'COMPLETE':
                command('-m', 'src.v25.toolkit.registry', str(path))
        if row['status'] in {'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'SUBMISSION_REJECTED'}:
            raise RuntimeError('Review required; no automatic retry: ' + path.parent.name)
    # Mentor work has a separate budget and precedes new Phase A allocations.
    for name in ['ear-pair-intelligibility-pilot-r1','ear-pair-intelligibility-pilot-r2','ear-pair-intelligibility-pilot-r3','ear-pair-e2m-pilot-r1','ear-pair-e2m-pilot-r2','t5-novocal-assets-r1','w2-stems-r1']:
        path = root / name / 'manifest.json'
        if not path.exists():
            continue
        row = json.loads(path.read_text())
        if row['status'] in TERMINAL and not row.get('end_utc'):
            command('scripts/v25/job.py','collect',str(path.parent))
            row = json.loads(path.read_text())
            if row['status'] == 'COMPLETE' and any(Path(o['path']).name == 'RUN_REGISTRY.csv' for o in row.get('outputs',[])):
                command('-m','src.v25.toolkit.registry',str(path))
            print(json.dumps(dict(event='MENTOR_COLLECTED',job=name,status=row['status'])),flush=True)
        if row['status'] != 'PREPARED' or counts[row['account']] >= 2:
            continue
        committed = subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
        if committed.returncode or committed.stdout != path.read_bytes():
            continue
        check_local()
        command('scripts/v25/job.py','submit',str(path.parent))
        row = json.loads(path.read_text())
        assert row['status'] == 'SUBMITTED' and row['private_verified'], 'Uncertain mentor submission; do not duplicate'
        counts[row['account']] += 1
        print(json.dumps(dict(event='MENTOR_SUBMITTED',job=name,account=row['account'])),flush=True)
    for path in sorted(paths, key=lambda p: json.loads(p.read_text())['phase_a_contract']['job_index']):
        row = json.loads(path.read_text())
        if row['status'] != 'PREPARED' or counts[row['account']] >= 2:
            continue
        # v25j grants mentor validation first access to the next owner-local slot.
        # Do not cancel running jobs or count a prepared package as a live session.
        mentor_waiting = []
        for name in ['ear-pair-intelligibility-pilot-r3','ear-pair-e2m-pilot-r1','ear-pair-e2m-pilot-r2','t5-novocal-assets-r1','w2-stems-r1']:
            pending = root / name / 'manifest.json'
            if pending.exists():
                item = json.loads(pending.read_text())
                if item['account'] == row['account'] and item['status'] == 'PREPARED':
                    mentor_waiting.append(name)
        if mentor_waiting:
            continue
        check_local()
        # job.py rechecks exact committed package, complete budget, slots and fresh quota.
        command('scripts/v25/job.py', 'submit', str(path.parent))
        row = json.loads(path.read_text())
        assert row['status'] == 'SUBMITTED' and row['private_verified'], 'Submission rejected; do not duplicate'
        counts[row['account']] += 1
        print(json.dumps(dict(event='SUBMITTED', job=path.parent.name, account=row['account'])), flush=True)
    states = Counter(json.loads(p.read_text())['status'] for p in paths)
    print(json.dumps(dict(event='A_PLAN_STATUS', utc=datetime.now(timezone.utc).isoformat(),
                          states=dict(states), gpu_active=dict(counts), total_cap_quota_hours=reservation['total_cap_quota_hours'])), flush=True)
    return states['COMPLETE'] == len(paths)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--max-hours', type=float, default=36)
    args = parser.parse_args()
    assert 0 < args.max_hours <= 72
    Path('.qa').mkdir(exist_ok=True)
    with Path('.qa/v25i_a_dispatch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        deadline = time.monotonic() + args.max_hours * 3600
        while True:
            try:
                complete = cycle()
            except Exception as error:
                # Stop on uncertainty rather than retry a possibly accepted submission.
                print(json.dumps(dict(event='DISPATCH_STOP', error_type=type(error).__name__,
                    reason=str(error) if isinstance(error, (AssertionError, RuntimeError)) else 'Platform API error; inspect before resume')),
                    flush=True)
                raise SystemExit(1) from None
            if complete or not args.watch:
                return
            if time.monotonic() >= deadline:
                raise SystemExit('Bounded dispatcher duration reached; manifests preserve pending work')
            # Each wait is bounded; no scientific computation occurs locally.
            time.sleep(60)


if __name__ == '__main__':
    main()
