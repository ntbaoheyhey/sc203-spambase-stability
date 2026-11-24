"""Dispatch committed SC203 CPU packages at the observed five-session limit."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
from functools import lru_cache
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'v24'))
from dispatch_io import read_json,write_json,read_status
from kaggle_access import ALLOWED, authenticate, quota
from prepare_t0 import unpack

ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
TERMINAL = {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'}


def check():
    from account_pool import c1_guard
    c1_guard()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'research-v5-panel'


def command(*args):
    # A stalled read-only collector must not hold all admission indefinitely.
    timeout = 900 if args[:2] == ('scripts/v25/job.py', 'collect') else None
    try:
        result = subprocess.run([sys.executable,*args],capture_output=True,text=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Metadata collection exceeded 900s; no resubmission; inspect partial files') from None
    if result.returncode:
        raise RuntimeError('Metadata command failed: '+args[0]+'; inspect manifest/log')


@lru_cache(maxsize=256)
def score_configs(script_path, modified_ns):
    return {r['config_id'] for r in unpack(Path(script_path))['spec']['entries']}


def rank(path):
    name=path.parent.name
    if name.startswith('v29-'):
        return (-4, 0, name)
    # Completed-cohort aggregates take the next free slot; never preempt a job.
    if name.startswith(('v26-k1plus-owner-aggregate-', 'v26-k5-owner-aggregate-',
                        'v26-k2-aggregate-', 'v26-k3-aggregate-')):
        return (-3,0,name)
    # v28b: decision-scale evidence first; scheduling never changes science.
    if name.startswith('v26-k1plus-score-scale-'):
        return (-2,0,name)
    if name.startswith('v26-k5-score-scale-'):
        return (-2,1,name)
    if name.startswith('v26-k2-score-pilot-'):
        return (-2,2,name)
    if name.startswith('v26-k3-score-pilot-'):
        return (-2,3,name)
    # Finish frozen pilot decisions before admitting further scale scorers.
    # Scheduling only: never interrupt or duplicate an active exact ref.
    if name.startswith(('v26-', 'v28-')) and '-aggregate-' in name:
        return (0,-8,name)
    if name.startswith(('v26-k2-score-pilot-', 'v26-k3-score-pilot-',
                        'v26-k5-score-pilot-', 'v26-k7-score-pilot-',
                        'v26-k7-latent-score-pilot-')):
        return (0,-7,name)
    if name.startswith('v28-v0-'):
        return (0,-4,name)
    # v27: finish pilot verdicts before the slower long-proxy diagnostics.
    # This only reorders committed CPU jobs; scientific packages stay pinned.
    if name.startswith(('v26-k1plus-aggregate-', 'v26-k6-aggregate-')):
        return (0,-6,name)
    if name.startswith('v26-k6-score-oracle-'):
        return (0,-5,name)
    if name.startswith('v26-k1plus-score-long-'):
        return (0,3,name)
    if name.startswith(('v26-boundary-tests-','v26-k5-tests-')):
        return (-1,-1,name)
    if name.startswith('v26-k4-'):
        return (-1,0,name)
    if name.startswith('v26-train-c-'):
        return (-1,1,name)
    if name.startswith('v26-pilot-tests-'):
        return (-1,0,name)
    if name.startswith(('v26-k2-stage-','v26-k3-stage-','v26-k5-stage-','v26-k7-stage-')):
        # Short input-only staging frees the GPU lane while K1+/K6 score.
        return (0,-4,name)
    if name.startswith('v26-k1plus-'):
        return (0,-3,name)
    if name.startswith('v26-k6-'):
        return (0,-2,name)
    if name.startswith('v26-k2-'):
        return (0,0,name)
    if name.startswith('v26-k3-'):
        return (0,1,name)
    if name.startswith('v26-k5-'):
        return (0,2,name)
    if name.startswith('v26-k7-'):
        return (0,4,name)
    codes=['e1','intelligibility','e2m','e2','e4','e5','e3','e9','e6','e8','e7']
    if name.startswith('ear-pair-'):
        code=name.split('-')[2]
        return (0,codes.index(code) if code in codes else 99,name)
    if name.startswith('w3-score-p'):
        return (1,0,name)
    if name.startswith(('w2-score-','w2-aggregate-','w3-aggregate-','w4-','r1-examples-','w5-audit-')):
        return (1,1,name)
    if name.startswith(('a-analysis-','a-ofat-','a-importance-')):
        return (2,0,name)
    if name in ['a-sweep-p10-aajayagh-score-p9-r1','a-sweep-p10-aajayagh-score-p10-r1'] or name.startswith('a-reused-pilot-score-'):
        # O00 and locked pilot reuse unlock paired analysis; no quality-based scheduling.
        return (2,1,name)
    if name.startswith('a-sweep-') and '-score-' in name:
        script=path.with_name('run.py')
        configs=score_configs(str(script),script.stat().st_mtime_ns)
        if 'O00' in configs:
            return (2,1,name)
        if any(cid.startswith('O') for cid in configs):
            return (2,2,name)
    if name.startswith('transport-mentor-'):
        return (0,-1,name)
    return (3,0,name)


def candidate(path):
    name=path.parent.name
    if name.startswith(('v30-h1-', 'v30-h2-', 'v30-h3-', 'v30-h4-', 'v30-h5-', 'v30-h7-')):
        return True
    if name.startswith(('v26-k4-','v26-train-c-','v26-pilot-tests-','v26-k1plus-','v26-k6-',
                        'v26-boundary-tests-','v26-k2-','v26-k3-','v26-k5-','v26-k7-','v26-generality-','v28-v0-','v29-')):
        return True
    return (name.startswith(('ear-pair-','w2-score-','w2-aggregate-','w3-score-p','w3-aggregate-','w4-',
                            'r1-examples-','w5-audit-','a-analysis-','a-ofat-','a-importance-','transport-mentor-')) or
            (name.startswith('a-sweep-') and '-score-' in name) or name.startswith('a-reused-pilot-score-'))


def launch_allowed(path):
    if path.parent.name.startswith(('v30-h1-', 'v30-h2-', 'v30-h3-', 'v30-h4-', 'v30-h5-', 'v30-h7-')):
        from v30_authority import allowed
        if not allowed(read_json(path)):
            return False
    if path.parent.name.startswith('v29-'):
        from v29_authority import allowed
        if not allowed(read_json(path)):
            return False
    if read_json(path).get('v28a_profile_pending'):
        return False
    if path.parent.name.startswith('v26-k4-p'):
        proof=Path('outputs/v25/jobs/v26-k4-tests-r1/collected/k4-tests/result.json')
        if not proof.exists() or not read_json(proof).get('all_pass'):
            return False
    # The focus request changes launches, not collection of existing jobs.
    if not Path('docs/v25/REQUEST_v25j_FOCUS.md').exists():
        return True
    delivery=Path('outputs/v25/provenance/r1_delivery.json')
    if delivery.exists() and read_json(delivery).get('delivered') is True:
        return True
    name=path.parent.name
    if name.startswith(('w5-','transport-mentor-','ear-pair-intelligibility-')):
        return False
    if name.startswith(('w2-score-','w2-aggregate-','w4-')):
        freeze=Path('outputs/v25/provenance/m1_freeze.json')
        return freeze.exists() and read_json(freeze).get('frozen') is True
    return True


def cycle(held_accounts=(), collect_only=False, observe_only=False):
    check()
    held_accounts=set(held_accounts)
    root=Path('outputs/v25/jobs'); counts=Counter(); gpu_counts=Counter(); targets=[]
    for path in sorted(root.glob('*/manifest.json')):
        row=read_json(path)
        gpu=read_json(path.with_name('kernel-metadata.json'))['enable_gpu']
        if gpu and not path.parent.name.startswith(('v29-', 'v30-h1-', 'v30-h2-length-infer-', 'v30-h3-', 'v30-h4-')):
            continue
        assert row['kernel_ref'].startswith(row['account']+'/sc203-')
        # An uncertain save stays intact while its owner is explicitly held.
        # Other live jobs on that owner may still be polled and collected.
        if row['status'] in ACTIVE and not (row['account'] in held_accounts and row['status']=='SUBMITTING'):
            row['status']=read_status(row['account'],row['kernel_ref'])
            row['last_checked_utc']=datetime.now(timezone.utc).isoformat()
            write_json(path,row)
        if row['status'] in ACTIVE:
            (gpu_counts if gpu else counts)[row['account']]+=1
        if candidate(path):
            targets.append(path)
            if observe_only:
                continue
            if row['status'] in TERMINAL and not row.get('end_utc'):
                command('scripts/v25/job.py','collect',str(path.parent))
                row=read_json(path)
                if row['status']=='COMPLETE' and any(Path(o['path']).name=='RUN_REGISTRY.csv' for o in row.get('outputs',[])):
                    command('-m','src.v25.toolkit.registry',str(path))
                    if path.parent.name.startswith('v26-') and '-score-' in path.parent.name:
                        command('scripts/v28/update_scorer_registry.py')
                print(json.dumps(dict(event='CPU_COLLECTED',job=path.parent.name,status=row['status'])),flush=True)
    if collect_only or observe_only:
        print(json.dumps(dict(event='CPU_RECONCILED_NO_SUBMISSIONS',
            utc=datetime.now(timezone.utc).isoformat(),jobs=len(targets),
            observe_only=observe_only,known_active=dict(counts),
            known_gpu_active=dict(gpu_counts))),flush=True)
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
        command('scripts/v25/job.py','submit',str(path.parent))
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
    parser.add_argument('--observe-only',action='store_true',
        help='Reconcile active references without collecting or admitting jobs')
    parser.add_argument('--hold-account',action='append',default=[],choices=sorted(ALLOWED))
    parser.add_argument('--max-hours',type=float,default=72);args=parser.parse_args()
    assert 0<args.max_hours<=72
    # v33 closes the legacy science queue. Explicit new packages use the guarded
    # admission path; a resumed watcher must not launch old PREPARED work.
    if Path('docs/v33/REQUEST_C1_v33.md').is_file():
        args.observe_only = True
    Path('.qa/v25j').mkdir(parents=True,exist_ok=True)
    with Path('.qa/v25j/cpu_dispatch.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        deadline=time.monotonic()+args.max_hours*3600
        while True:
            try:
                done=cycle(args.hold_account,collect_only=args.collect_only,
                    observe_only=args.observe_only)
            except Exception as error:
                print(json.dumps(dict(event='CPU_DISPATCH_STOP',error_type=type(error).__name__,
                    reason=str(error) if isinstance(error,(AssertionError,RuntimeError)) else 'Platform API; inspect before resume')),flush=True)
                raise SystemExit(1) from None
            if (done and not args.observe_only) or not args.watch or time.monotonic()>=deadline:
                return
            time.sleep(60)


if __name__=='__main__':
    main()
