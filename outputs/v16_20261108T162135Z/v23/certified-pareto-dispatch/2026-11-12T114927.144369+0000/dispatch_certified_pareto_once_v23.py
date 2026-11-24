"""One finite pass over frozen owners; no retry or scientific choice."""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
binding = base / 'v23/frozen-pareto-score-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(binding)]) == binding.read_bytes()
dest = base / 'v23/certified-pareto-dispatch' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/finite certified Pareto distribution: authority=V change2/W.6/5c/5e; duplicate check=frozen 55-owner binding, all submitted same-owner descendants and original terminal failures; accounts=eight approved SC203 profiles/CPU/GPU=0. At most one first submission per unique prepared recovery; no retry, rescore, new owner assignment or interruption. Capacity is checked before each submission; all numerical requests and bounds remain unchanged.')
terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}
outcomes = []
last_poll = 0.0
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))

def run(stage, folder, script, *args):
    log = dest / (folder.name + '-' + stage + '.log')
    assert not log.exists()
    with log.open('x') as stream:
        result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/run_sc203_all_locks_v23.py',
            '.qa/v21/scripts/' + script, *map(str, args)], env=env, stdout=stream, stderr=subprocess.STDOUT)
    # Preserve raw tooling logs locally; publish only the sanitized transcript.
    sanitized = log.with_suffix('.redacted.log')
    sanitized.write_text(log.read_text().replace(str(Path.home()), '<HOME>'))
    print(json.dumps(dict(stage=stage, owner=folder.name, returncode=result.returncode)), flush=True)
    return result.returncode

def active_for(account):
    active = []
    for row in read(jobs / 'kaggle-runs.json')['runs']:
        p = Path(row['folder'])
        if row['account'] != account or row.get('gpu') or not (p / 'submission.json').exists() or (p / 'rejected-no-job.json').exists():
            continue
        status = read(p / 'latest-status.json') if (p / 'latest-status.json').exists() else dict(status='UNOBSERVED')
        if status['status'] not in terminal:
            active.append(p.name)
    return active

try:
    for bound in read(binding)['jobs']:
        assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
        parent = Path(bound['folder'])
        original = read(parent / 'inputs.json')
        descendants = []
        for p in jobs.glob('blend-score-*/inputs.json'):
            if p.parent == parent or not (p.parent / 'submission-intent.json').exists():
                continue
            candidate = read(p)
            if (candidate.get('scorer_kind'), candidate.get('render_owner')) == (original['scorer_kind'], original['render_owner']):
                descendants.append(str(p.parent))
        if descendants:
            outcomes.append(dict(owner=str(parent), status='PRESERVE_EXISTING_DESCENDANTS', descendants=descendants))
            continue
        submitted = (parent / 'submission.json').exists()
        if submitted:
            summary = parent / 'summary-collection.json'
            failure = parent / 'collected-summary/pareto-launch-failure.json'
            if not summary.exists() or read(summary)['status'] != 'ERROR' or not failure.exists():
                outcomes.append(dict(owner=str(parent), status='PRESERVE_ORIGINAL_NEEDS_COLLECTION'))
                continue
            reason = read(failure)
            known = ((reason.get('stage'), reason.get('error_type'), reason.get('guard')) ==
                     ('certified-scoring', 'ValueError', 'Missing or ambiguous original rendered waveforms')
                     or (reason.get('stage'), reason.get('error_type')) == ('offline-bootstrap', 'PermissionError'))
            if not known:
                outcomes.append(dict(owner=str(parent), status='PRESERVE_UNKNOWN_FAILURE'))
                continue
        elif (parent / 'submission-intent.json').exists():
            outcomes.append(dict(owner=str(parent), status='PRESERVE_AMBIGUOUS_INTENT'))
            continue
        account = bound['account']
        if len(active_for(account)) >= 5:
            outcomes.append(dict(owner=str(parent), status='DEFER_CPU_CAPACITY', account=account))
            continue
        name = parent.name.removesuffix('-v23') + ('-certified-r1-v23' if submitted else '-certified-v23')
        folder = jobs / name
        if not folder.exists():
            if run('prepare', parent, 'prepare_certified_remaining_owner_v23.py', parent.name):
                outcomes.append(dict(owner=str(parent), status='PARK_PREPARATION'))
                continue
        # Existing receipts are reused only for the exact immutable prepared spec.
        spec_pin = dict(path=str(folder / 'spec.json'), sha256=sha(folder / 'spec.json'))
        verified = any(read(p).get('status') == 'PRIVATE_PARALLEL_INPUTS_VERIFIED' and read(p).get('spec') == spec_pin
                       for p in (base / 'v23/parallel-input-access').glob('*/receipt.json'))
        if not verified and run('verify', parent, 'verify_parallel_inputs_v23.py', folder):
            outcomes.append(dict(owner=str(parent), folder=str(folder), status='PARK_PRIVATE_ACCESS'))
            continue
        if time.monotonic() - last_poll > 150:
            if run('observe', parent, 'poll_active_pareto_v23.py'):
                outcomes.append(dict(owner=str(parent), status='PARK_OBSERVER'))
                continue
            last_poll = time.monotonic()
        if len(active_for(account)) >= 5:
            outcomes.append(dict(owner=str(parent), folder=str(folder), status='DEFER_CPU_CAPACITY', account=account))
            continue
        rc = run('submit', parent, 'submit_unique_pareto_v23.py', folder)
        result_path = folder / 'submission-result.json'
        result = read(result_path) if result_path.exists() else {}
        outcomes.append(dict(owner=str(parent), folder=str(folder), account=account,
                             status=result.get('status', 'PARK_LOCAL_SUBMIT'), returncode=rc))
finally:
    record = dict(utc=utc(), documents=docs, binding=dict(path=str(binding), sha256=sha(binding)),
                  outcomes=outcomes, metric_calls_on_mac=0, scientific_changes=0, gpu_hours=0,
                  automatic_retries=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/finite Pareto distribution recorded; evidence=' + str(dest / 'receipt.json'))
    paths = [dest / 'receipt.json', dest / Path(__file__).name, *dest.glob('*.redacted.log')]
    checkpoint('v23 checkpoint certified Pareto distribution',
               'Poll original active gates and Pareto jobs within nine minutes; collect terminal small reports with the v2 resumed collector. Launch capacity-deferred owners only after a free slot; preserve all frozen requests.', paths)
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), outcomes=outcomes)), flush=True)
