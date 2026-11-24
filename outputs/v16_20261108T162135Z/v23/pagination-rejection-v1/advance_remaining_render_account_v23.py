"""Finite account-local original render collection and first scorer dispatch."""
import json
import os
from pathlib import Path
import subprocess
import sys
import datetime as dt

account = sys.argv[1]
assert account in {'tnpham1710', 'tietietie', 'mnhcutephoomaique', 'sirvesta128', 'aajayagh', 'cementtttt'}
base = Path('outputs/v16_20261108T162135Z/v20b')
read = lambda p: json.loads(Path(p).read_text())
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
remote = '.qa/v15-remote/bin/python'
wrapper = '.qa/v21/scripts/run_sc203_locked_v23.py'

def run(label, command):
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    log = Path('.qa/v21/scripts') / ('remaining-' + account + '-' + label + '-' + stamp + '.log')
    with log.open('x') as stream:
        value = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
    print(json.dumps(dict(stage=label, returncode=value.returncode, log=str(log))), flush=True)
    if value.returncode:
        raise SystemExit(2)

for row in read(base / 'kaggle-runs.json')['runs']:
    folder = Path(row['folder'])
    if row['account'] != account or '-f0-render-' not in folder.name or not folder.name.endswith('v23'):
        continue
    if not (folder / 'submission.json').exists() or (folder / 'rejected-no-job.json').exists():
        continue
    if read(folder / 'latest-status.json')['status'] != 'COMPLETE':
        continue
    inputs = read(folder / 'inputs.json')
    if inputs['partition_index'] <= 1:
        continue
    score = base / (inputs['arm'].lower() + '-f0-score-' + format(inputs['partition_index'], '02d') + '-v23')
    if (score / 'submission-intent.json').exists() or (score / 'submission-result.json').exists():
        continue
    assert not Path('STOP').exists()
    processes = subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()
    if any('collect' in p and str(folder) in p and ' -lc ' not in p for p in processes):
        print(json.dumps(dict(stage='PRESERVE_ACTIVE_COLLECTOR', folder=str(folder))), flush=True)
        continue
    if not (folder / 'summary-collection.json').exists():
        run('collect-' + folder.name, [remote, wrapper, '.qa/v21/scripts/collect_f0_reports_v23.py', str(folder), '--kind', 'render'])
    assert read(folder / 'summary-collection.json')['status'] == 'COMPLETE'
    run('advance-' + score.name, ['python3', '.qa/v21/scripts/advance_one_score_current_v23.py', str(folder)])
    run('poll-' + score.name, [remote, wrapper, 'scripts/v21/phase_r_step.py', 'poll', str(score), '--next', 'Continue remaining original F0 score partitions; collect sealed JSON and run full-support gates on Kaggle only.'])
