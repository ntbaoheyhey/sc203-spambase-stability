"""Dispatch committed SC203 CPU packages at the observed five-session limit."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2]/'v25'), str(Path(__file__).resolve().parents[2]/'v24')]
from guards import check_local, c4_guard, science_allowed
from dispatch_io import read_json
from kaggle_access import ALLOWED, authenticate, quota

ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
TERMINAL = {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'}


def check():
    check_local(Path.cwd())


def command(*args):
    # A stalled read-only collector must not hold all admission indefinitely.
    action = args[1] if args[:1] == ('scripts/lanes/c4/job_c4.py',) else None
    timeout = {'collect': 900, 'status': 120}.get(action)
    try:
        result = subprocess.run([sys.executable,*args],capture_output=True,text=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Metadata ' + str(action) + ' exceeded ' + str(timeout) +
                           's; no resubmission; inspect manifest and partial files') from None
    if result.returncode:
        for line in result.stderr.splitlines():
            try:
                detail=json.loads(line)
            except (ValueError,TypeError):
                continue
            if isinstance(detail,dict) and detail.get('event')=='C4_JOB_ERROR':
                # Copy only the explicitly safe fields, never arbitrary subprocess text.
                fields=['event','utc','stage','exception_type','http_status',
                        'automatic_save_retry','kernel_ref','manifest_status','save_may_have_occurred']
                print(json.dumps({k:detail[k] for k in fields if k in detail}),flush=True)
        raise RuntimeError('Metadata command failed: '+args[0]+'; inspect manifest/log')


def rank(path):
    row=read_json(path)
    priority={'guard-test':0,'bootstrap':1,'parity':2,'smoke':3,'dev':4,'confirm':5}
    return (priority.get(row.get('authority',{}).get('phase'),99),path.parent.name)


def candidate(path):
    return path.parent.name.startswith('c4-')


def launch_allowed(path):
    row=read_json(path)
    c4_guard(row['account'],row['kernel_ref'])
    if row['authority'].get('phase') in ('v35-ext-blend', 'v35-val-blend'):
        return False  # Its launcher checks the C1 release and private source versions.
    return science_allowed(row)


def cycle(held_accounts=(), collect_only=False):
    check()
    held_accounts=set(held_accounts)
    root=Path('outputs/lanes/c4/jobs'); counts=Counter(); gpu_counts=Counter(); targets=[]
    deferred_reads=[]
    for path in sorted(root.glob('*/manifest.json')):
        row=read_json(path)
        gpu=read_json(path.with_name('kernel-metadata.json'))['enable_gpu']
        assert row['kernel_ref'].startswith(row['account']+'/sc203-c4-')
        # An uncertain save stays intact while its owner is explicitly held.
        # Other live jobs on that owner may still be polled and collected.
        if row['status'] in ACTIVE and not (row['account'] in held_accounts and row['status']=='SUBMITTING'):
            # Kaggle authentication owns process-global state. Poll each owner
            # in a separate process and never infer a status after a failed read.
            try:
                command('scripts/lanes/c4/job_c4.py','status',str(path.parent))
            except RuntimeError:
                if not collect_only:
                    raise
                deferred_reads.append(dict(job=path.parent.name,action='status'))
                continue
            row=read_json(path)
        if row['status'] in ACTIVE:
            (gpu_counts if gpu else counts)[row['account']]+=1
        if candidate(path):
            targets.append(path)
            if row['status'] in TERMINAL and not row.get('end_utc'):
                try:
                    command('scripts/lanes/c4/job_c4.py','collect',str(path.parent))
                except RuntimeError:
                    if not collect_only:
                        raise
                    deferred_reads.append(dict(job=path.parent.name,action='collect'))
                    continue
                row=read_json(path)
                print(json.dumps(dict(event='C4_COLLECTED',job=path.parent.name,status=row['status'])),flush=True)
    if collect_only:
        print(json.dumps(dict(event='C4_RECONCILED_NO_SUBMISSIONS',
            utc=datetime.now(timezone.utc).isoformat(),jobs=len(targets),deferred_reads=deferred_reads)),flush=True)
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
        command('scripts/lanes/c4/job_c4.py','submit',str(path.parent))
        row=read_json(path)
        if row['status']=='SUBMITTED':
            assert row['private_verified']
            capacity[row['account']]+=1
            print(json.dumps(dict(event='C4_SUBMITTED',job=path.parent.name,account=row['account'])),flush=True)
        elif row['status']=='SUBMISSION_REJECTED':
            # Preserve rejection evidence; never retry uncertain acceptance.
            capacity[row['account']]=limit
            print(json.dumps(dict(event='C4_REJECTED',job=path.parent.name)),flush=True)
        elif row.get('submission_skipped_existing_ref') and row['status'] in ACTIVE|TERMINAL:
            if row['status'] in ACTIVE:
                capacity[row['account']]+=1
            print(json.dumps(dict(event='C4_EXISTING_REF_RECONCILED',
                job=path.parent.name,status=row['status'])),flush=True)
        else:
            raise RuntimeError('Uncertain submission state: '+path.parent.name)
    states=Counter(read_json(p)['status'] for p in targets)
    print(json.dumps(dict(event='C4_QUEUE',utc=datetime.now(timezone.utc).isoformat(),
        states=dict(states),known_active=dict(counts),known_gpu_active=dict(gpu_counts),held_accounts=sorted(held_accounts))),flush=True)
    return not any(s in states for s in ['PREPARED',*ACTIVE])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--watch',action='store_true')
    parser.add_argument('--collect-only',action='store_true')
    parser.add_argument('--hold-account',action='append',default=[],choices=sorted(ALLOWED))
    parser.add_argument('--max-hours',type=float,default=72);args=parser.parse_args()
    assert 0<args.max_hours<=72
    Path('.qa/c4').mkdir(parents=True,exist_ok=True)
    with Path('.qa/c4/dispatch.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        deadline=time.monotonic()+args.max_hours*3600
        while True:
            try:
                done=cycle(args.hold_account,collect_only=args.collect_only)
            except Exception as error:
                print(json.dumps(dict(event='C4_DISPATCH_STOP',error_type=type(error).__name__,
                    reason=str(error) if isinstance(error,(AssertionError,RuntimeError)) else 'Platform API; inspect before resume')),flush=True)
                raise SystemExit(1) from None
            if not args.watch or time.monotonic()>=deadline:
                return
            time.sleep(60)


if __name__=='__main__':
    main()
