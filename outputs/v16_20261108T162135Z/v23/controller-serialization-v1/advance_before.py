"""Prepare, verify and submit one unique F0 score owner using existing helpers.

This orchestrator computes no metrics, trains no model and never retries a
remote request. It exits for inspection if a prior intent or any failed step
exists. Each existing helper writes the required progress/state checkpoint.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

base = Path('outputs/v16_20261108T162135Z/v20b')
render = Path(sys.argv[1])
assert render.parent == base
inputs = json.loads((render/'inputs.json').read_text())
assert json.loads((render/'summary-collection.json').read_text())['status'] == 'COMPLETE'
name = inputs['arm'].lower()+'-f0-score-'+format(inputs['partition_index'], '02d')+'-v23'
folder = base/name
assert inputs['partition_index'] > 1
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
python = '.qa/v15-remote/bin/python'
wrapper = '.qa/v21/scripts/run_sc203_locked_v23.py'


def run(label, command):
    assert not Path('STOP').exists()
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    log = Path('.qa/v21/scripts')/(name+'-'+label+'-'+stamp+'.log')
    with log.open('x') as stream:
        value = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
    print(json.dumps(dict(stage=label, owner=name, returncode=value.returncode, log=str(log))), flush=True)
    if value.returncode:
        raise SystemExit(2)


if not folder.exists():
    run('bind', ['python3', '.qa/v21/scripts/prepare_final_score_with_temp_v23.py', str(render)])
assert not (folder/'submission-intent.json').exists(), 'Existing original intent: preserve it'
assert not (folder/'submission-result.json').exists(), 'Inspect prior dispatch before any continuation'
spec = json.loads((folder/'spec.json').read_text())
scorer = json.loads((folder/'inputs.json').read_text())
assert scorer['checkpoint'] == inputs['checkpoint'] and scorer['rows'] == inputs['rows']
assert scorer['arm'] == inputs['arm'] and not spec['gpu']
digest = hashlib.sha256((folder/'spec.json').read_bytes()).hexdigest()


def verified():
    for path in (base.parent/'v23/final-score-access').glob('*/receipt.json'):
        item = json.loads(path.read_text())
        if (item.get('status') == 'PRIVATE_SCORE_INPUTS_VERIFIED' and
            item.get('spec') == dict(path=str(folder/'spec.json'), sha256=digest)):
            return True
    return False


if not verified():
    run('access', [python, wrapper, '.qa/v21/scripts/verify_prepared_inputs_r2_v23.py', str(folder)])
assert verified(), 'Private input verification must pass before submit'
# Latest per-account original-owner polls must be fresh enough to bound the
# known SC203 CPU load. Unknown external activity is never used as quota.
active = []
now = dt.datetime.now(dt.timezone.utc)
for item in json.loads((base/'kaggle-runs.json').read_text())['runs']:
    if item['account'] != spec['account'] or item.get('gpu'):
        continue
    owner = Path(item['folder'])
    if not (owner/'submission.json').exists() or (owner/'rejected-no-job.json').exists():
        continue
    status_path = owner/'latest-status.json'
    if not status_path.exists():
        raise RuntimeError('Poll original owner before capacity-dependent submit: '+owner.name)
    status = json.loads(status_path.read_text())
    if status['status'] not in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}:
        age = (now-dt.datetime.fromisoformat(status['utc'])).total_seconds()
        assert age < 540, 'Fresh original-owner poll required: '+owner.name
        active.append(owner.name)
assert len(active) < 5, 'Preserve current CPU sessions; wait for a free slot'
run('submit', [python, wrapper, 'scripts/v21/phase_r_step.py', 'submit', str(folder), '--next',
              'Collect remaining original F0 renders, score each unique partition once, then audit all nineteen partitions per arm on Kaggle before unchanged F0 gates.'])
result = json.loads((folder/'submission-result.json').read_text())
assert result['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU', 'Reconcile original request; never resubmit'
print(json.dumps(dict(status='UNIQUE_SCORER_ADVANCED', owner=name, account=spec['account'])), flush=True)
