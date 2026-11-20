"""C2-only adaptation of the v25 dispatcher; no C1 mutation or science admission."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'v24'))
from dispatch_io_c2 import read_json, write_json, read_status
from kaggle_access import authenticate, quota
from account_pool_c2 import c2_guard, lease_record
from authority_c2 import admission

ROOT = Path(__file__).resolve().parents[3]
JOBS = ROOT/'outputs/lanes/c2/jobs'
ACTIVE = {'QUEUED', 'RUNNING', 'SUBMITTED', 'SUBMITTING', 'CANCEL_REQUESTED'}
TERMINAL = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}


def check():
    c2_guard()
    assert Path.cwd().resolve() == ROOT
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'lane/c2-method-b'


def command(*args):
    timeout = 900 if args[:2] == ('scripts/lanes/c2/job_c2.py', 'collect') else None
    try:
        result = subprocess.run([sys.executable, '-B', *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Metadata collection exceeded 900s; no resubmission; inspect partial files') from None
    if result.returncode:
        raise RuntimeError('Metadata command failed: '+args[0]+'; inspect C2 manifest/log')


def cycle(held_accounts=(), collect_only=False):
    check()
    leased = set(lease_record()['leases']['C2'])
    held_accounts = set(held_accounts)
    targets = sorted(JOBS.glob('*/manifest.json'))
    counts = Counter()
    gpu_counts = Counter()
    for path in targets:
        row = read_json(path)
        assert path.parent.name.startswith('c2-')
        assert row['kernel_ref'].startswith(row['account']+'/sc203-c2-')
        gpu = bool(read_json(path.with_name('kernel-metadata.json'))['enable_gpu'])
        # Read-only status/collection remains allowed after a lease transfer.
        if row['status'] == 'SUBMITTING':
            held_accounts.add(row['account'])
        elif row['status'] in ACTIVE:
            row['status'] = read_status(row['account'], row['kernel_ref'])
            row['last_checked_utc'] = datetime.now(timezone.utc).isoformat()
            write_json(path, row)
        if row['status'] in ACTIVE:
            (gpu_counts if gpu else counts)[row['account']] += 1
        if row['status'] in TERMINAL and not row.get('end_utc'):
            command('scripts/lanes/c2/job_c2.py', 'collect', str(path.parent.relative_to(ROOT)))
            row = read_json(path)
            print(json.dumps(dict(event='C2_COLLECTED', job=path.parent.name, status=row['status'])), flush=True)
    if collect_only:
        print(json.dumps(dict(event='C2_RECONCILED_NO_SUBMISSIONS', jobs=len(targets))), flush=True)
        return True
    for path in targets:
        row = read_json(path)
        gpu = bool(read_json(path.with_name('kernel-metadata.json'))['enable_gpu'])
        capacity = gpu_counts if gpu else counts
        limit = 2 if gpu else 5
        if row['status'] != 'PREPARED' or row['account'] not in leased or row['account'] in held_accounts or capacity[row['account']] >= limit:
            continue
        relative = path.relative_to(ROOT)
        committed = subprocess.run(['git', 'show', 'HEAD:'+str(relative)], capture_output=True)
        if committed.returncode or committed.stdout != path.read_bytes():
            continue
        check()
        # job_c2 rechecks full package bytes, exact ref, live account sessions,
        # actual quota, and the latest lease immediately before its save.
        admission(ROOT, path.parent, row)
        if gpu and quota(authenticate(row['account']))['available_hours'] <= 0:
            capacity[row['account']] = limit
            print(json.dumps(dict(event='C2_GPU_QUOTA_EMPTY', account=row['account'])), flush=True)
            continue
        command('scripts/lanes/c2/job_c2.py', 'submit', str(path.parent.relative_to(ROOT)))
        row = read_json(path)
        if row['status'] == 'SUBMITTED':
            assert row['private_verified']
            capacity[row['account']] += 1
        elif row['status'] == 'SUBMISSION_REJECTED':
            capacity[row['account']] = limit
            held_accounts.add(row['account'])
        elif row.get('submission_skipped_existing_ref') and row['status'] in ACTIVE | TERMINAL:
            if row['status'] in ACTIVE:
                capacity[row['account']] += 1
        else:
            raise RuntimeError('Uncertain submission state: '+path.parent.name)
    states = Counter(read_json(path)['status'] for path in targets)
    print(json.dumps(dict(event='C2_QUEUE', utc=datetime.now(timezone.utc).isoformat(),
        states=dict(states), held_accounts=sorted(held_accounts))), flush=True)
    return not any(state in states for state in ['PREPARED', *ACTIVE])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--collect-only', action='store_true')
    parser.add_argument('--hold-account', action='append', default=[])
    parser.add_argument('--max-hours', type=float, default=72)
    args = parser.parse_args()
    assert 0 < args.max_hours <= 72
    assert set(args.hold_account) <= set(lease_record()['leases']['C2'])
    check()
    directory = ROOT/'.qa/c2'
    directory.mkdir(parents=True, exist_ok=True)
    with (directory/'dispatch_c2.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        deadline = time.monotonic()+args.max_hours*3600
        while True:
            try:
                cycle(args.hold_account, collect_only=args.collect_only)
            except Exception as error:
                print(json.dumps(dict(event='C2_DISPATCH_STOP', error_type=type(error).__name__,
                    reason=str(error) if isinstance(error, (AssertionError, RuntimeError)) else 'Platform API; inspect before resume')), flush=True)
                raise SystemExit(1) from None
            if not args.watch or time.monotonic() >= deadline:
                return
            time.sleep(60)


if __name__ == '__main__':
    main()
