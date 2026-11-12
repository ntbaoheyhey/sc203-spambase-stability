"""Finite first-submit wave from frozen owners; preserve intents and full slots."""
import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import read, sha, utc

parser = argparse.ArgumentParser()
parser.add_argument('--kind', choices=['all', 'blend', 'pq'], default='all')
parser.add_argument('--limit', type=int, default=55)
args = parser.parse_args()
base = Path('outputs/v16_20261108T162135Z')
binding = base / 'v23/frozen-pareto-score-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(binding)]) == binding.read_bytes()
jobs = read(binding)['jobs']
terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}
last_poll = 0
submitted = 0

def run_helper(helper, *arguments):
    log = Path('.qa/v21/scripts') / ('pareto-wave-' + helper.stem + '-' + utc().replace(':', '') + '.log')
    with log.open('x') as stream:
        result = subprocess.run(['.qa/v15-remote/bin/python',
            '.qa/v21/scripts/run_sc203_all_locks_v23.py', str(helper), *map(str, arguments)],
            stdout=stream, stderr=subprocess.STDOUT)
    print(json.dumps(dict(helper=str(helper), arguments=list(map(str, arguments)),
                         returncode=result.returncode, log=str(log))), flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)

for job in jobs:
    if args.kind != 'all' and job['kind'] != args.kind:
        continue
    if submitted >= args.limit:
        break
    assert not Path('STOP').exists()
    folder = Path(job['folder'])
    if (folder / 'submission-intent.json').exists() or (folder / 'submission.json').exists():
        print(json.dumps(dict(job=folder.name, action='PRESERVE_EXISTING_INTENT_OR_IDENTITY')), flush=True)
        continue
    if time.monotonic() - last_poll > 240:
        run_helper(Path('.qa/v21/scripts/poll_active_pareto_v23.py'))
        last_poll = time.monotonic()
    active = []
    for row in read(base / 'v20b/kaggle-runs.json')['runs']:
        peer = Path(row['folder'])
        if row['account'] != job['account'] or row.get('gpu') or not (peer / 'submission.json').exists() or (peer / 'rejected-no-job.json').exists():
            continue
        status_path = peer / 'latest-status.json'
        # A successful first submit has an immutable identity before its first
        # observation. Count it conservatively as active; absence is not failure.
        status = read(status_path) if status_path.exists() else dict(
            utc=read(peer / 'submission-intent.json')['utc'], status='NOT_YET_POLLED')
        if status['status'] not in terminal:
            assert (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(status['utc'])).total_seconds() < 540
            active.append(peer.name)
    if len(active) >= 5:
        print(json.dumps(dict(job=folder.name, account=job['account'], action='PRESERVE_FULL_CPU_CAPACITY', active=active)), flush=True)
        continue
    prior = [p for p in (base / 'v23/parallel-input-access').glob('*/receipt.json')
             if read(p).get('status') == 'PRIVATE_PARALLEL_INPUTS_VERIFIED'
             and read(p).get('spec') == dict(path=str(folder / 'spec.json'), sha256=sha(folder / 'spec.json'))]
    if not prior:
        run_helper(Path('.qa/v21/scripts/verify_parallel_inputs_v23.py'), folder)
    run_helper(Path('.qa/v21/scripts/submit_unique_pareto_v23.py'), folder)
    assert read(folder / 'submission-result.json')['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
    submitted += 1
print(json.dumps(dict(status='FINITE_ORIGINAL_PARETO_WAVE_FINISHED', submitted=submitted)), flush=True)
