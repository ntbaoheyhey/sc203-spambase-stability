"""Dispatch committed SC203 CPU packages at the observed five-session limit."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import hashlib
from functools import lru_cache
import json
from pathlib import Path
import shutil
import re
import subprocess
import sys
import time

from dispatch_io import read_json,write_json,read_status
from kaggle_access import ALLOWED, authenticate, quota
from guard_c3 import guard, current_campaign_allowed
from account_pool_c3 import ready_accounts

ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
TERMINAL = {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'}


def check():
    guard()

def command(*args):
    # A stalled read-only collector must not hold all admission indefinitely.
    action = args[1] if args[:1] == ('scripts/lanes/c3/job_c3.py',) else None
    timeout = {'collect': 900, 'status': 120}.get(action)
    try:
        result = subprocess.run([sys.executable,*args],capture_output=True,text=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Metadata ' + str(action) + ' exceeded ' + str(timeout) +
                           's; no resubmission; inspect manifest and partial files') from None
    if result.returncode:
        # Preserve useful diagnostics without logging API URLs, tokens or bodies.
        types=re.findall(r'^([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception)):',result.stderr,re.M)
        diagnostic=dict(utc=datetime.now(timezone.utc).isoformat(),command=list(args),
            returncode=result.returncode,exception_type=types[-1] if types else 'Unknown',
            stdout_sha256=hashlib.sha256(result.stdout.encode()).hexdigest(),
            stderr_sha256=hashlib.sha256(result.stderr.encode()).hexdigest(),raw_api_output_saved=False)
        Path('outputs/lanes/c3/process').mkdir(parents=True,exist_ok=True)
        with Path('outputs/lanes/c3/process/command_failures.jsonl').open('a') as f: f.write(json.dumps(diagnostic)+'\n')
        raise RuntimeError('Metadata command failed: '+args[0]+'; type='+diagnostic['exception_type']+'; inspect manifest')


def rank(path):
    return (read_json(path).get('priority',10),path.parent.name)


def candidate(path):
    return path.parent.name.startswith('c3-')


def launch_allowed(path):
    row=read_json(path)
    if not current_campaign_allowed(row):
        return False
    guard(row['account'],row['kernel_ref'],path.parent)
    return row.get('bootstrap') is True or row['account'] in ready_accounts()


def cycle(held_accounts=(), collect_only=False):
    check()
    held_accounts=set(held_accounts)
    root=Path('outputs/lanes/c3/jobs'); counts=Counter(); gpu_counts=Counter(); targets=[]
    deferred_reads = []
    for path in sorted(root.glob('*/manifest.json')):
        row=read_json(path)
        gpu=read_json(path.with_name('kernel-metadata.json'))['enable_gpu']
        guard(row['account'],row['kernel_ref'],path.parent)
        # An uncertain save stays intact while its owner is explicitly held.
        # Other live jobs on that owner may still be polled and collected.
        if row['status'] in ACTIVE and not (row['account'] in held_accounts and row['status']=='SUBMITTING'):
            # Kaggle authentication owns process-global environment/singletons.
            # Each owner poll gets a fresh process; never switch account state in
            # this long-lived collector or infer a remote state after a failed read.
            try:
                command('scripts/lanes/c3/job_c3.py','status',str(path.parent))
            except RuntimeError:
                if not collect_only:
                    raise
                # An unreadable session remains unknown. Preserve its manifest,
                # continue other independent reads, and retry in the next cycle.
                deferred_reads.append(dict(job=path.parent.name, action='status'))
                continue
            row=read_json(path)
        if row['status'] in ACTIVE:
            (gpu_counts if gpu else counts)[row['account']]+=1
        if candidate(path):
            targets.append(path)
            if row['status'] in TERMINAL and not row.get('end_utc'):
                try:
                    command('scripts/lanes/c3/job_c3.py','collect',str(path.parent))
                except RuntimeError:
                    if not collect_only:
                        raise
                    deferred_reads.append(dict(job=path.parent.name, action='collect'))
                    continue
                row=read_json(path)
                command('scripts/lanes/c3/registry_c3.py',str(path))
                print(json.dumps(dict(event='CPU_COLLECTED',job=path.parent.name,status=row['status'])),flush=True)
    if collect_only:
        print(json.dumps(dict(event='CPU_RECONCILED_NO_SUBMISSIONS',
            utc=datetime.now(timezone.utc).isoformat(),jobs=len(targets), deferred_reads=deferred_reads)),flush=True)
        return True
    for path in sorted(targets,key=rank):
        row=read_json(path)
        gpu=read_json(path.with_name('kernel-metadata.json'))['enable_gpu']
        capacity=gpu_counts if gpu else counts
        limit=2 if gpu else 5
        if row['status']!='PREPARED' or row['account'] in held_accounts or capacity[row['account']]>=limit or not launch_allowed(path):
            continue
        # A newly edited/uncommitted package waits for its exact manifest commit.
        committed=subprocess.run(['git','show','HEAD:'+str(path)],capture_output=True)
        if committed.returncode or committed.stdout!=path.read_bytes():
            continue
        check()
        if gpu and quota(authenticate(row['account']))['available_hours']<=0:
            capacity[row['account']]=limit
            print(json.dumps(dict(event='GPU_QUOTA_EMPTY',account=row['account'])),flush=True)
            continue
        command('scripts/lanes/c3/job_c3.py','submit',str(path.parent))
        row=read_json(path)
        if row['status']=='SUBMITTED':
            assert row['private_verified']
            capacity[row['account']]+=1
            print(json.dumps(dict(event='CPU_SUBMITTED',job=path.parent.name,account=row['account'])),flush=True)
        elif row['status']=='SUBMISSION_REJECTED':
            # Preserve rejection evidence; never retry uncertain acceptance.
            capacity[row['account']]=limit
            print(json.dumps(dict(event='CPU_REJECTED',job=path.parent.name)),flush=True)
        elif row.get('submission_skipped_existing_ref') and row['status'] in ACTIVE|TERMINAL:
            if row['status'] in ACTIVE:
                capacity[row['account']]+=1
            print(json.dumps(dict(event='CPU_EXISTING_REF_RECONCILED',
                job=path.parent.name,status=row['status'])),flush=True)
        else:
            raise RuntimeError('Uncertain submission state: '+path.parent.name)
    states=Counter(read_json(p)['status'] for p in targets)
    print(json.dumps(dict(event='CPU_QUEUE',utc=datetime.now(timezone.utc).isoformat(),
        states=dict(states),known_active=dict(counts),known_gpu_active=dict(gpu_counts),held_accounts=sorted(held_accounts))),flush=True)
    return not any(s in states for s in ['PREPARED',*ACTIVE])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--watch',action='store_true')
    parser.add_argument('--collect-only',action='store_true')
    parser.add_argument('--hold-account',action='append',default=[],choices=sorted(guard()['leases']['C3']))
    parser.add_argument('--max-hours',type=float,default=72);args=parser.parse_args()
    assert 0<args.max_hours<=72
    Path('.qa/c3').mkdir(parents=True,exist_ok=True)
    check()
    with Path('.qa/c3/dispatch.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        deadline=time.monotonic()+args.max_hours*3600
        while True:
            try:
                done=cycle(args.hold_account,collect_only=args.collect_only)
            except Exception as error:
                print(json.dumps(dict(event='CPU_DISPATCH_STOP',error_type=type(error).__name__,
                    reason=str(error) if isinstance(error,(AssertionError,RuntimeError)) else 'Platform API; inspect before resume')),flush=True)
                raise SystemExit(1) from None
            if not args.watch or time.monotonic()>=deadline:
                return
            time.sleep(60)


if __name__=='__main__':
    main()
