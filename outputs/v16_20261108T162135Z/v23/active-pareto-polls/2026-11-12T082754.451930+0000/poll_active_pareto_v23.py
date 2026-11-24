"""Observe active original gate/Pareto identities; never submit or score."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/active-pareto-polls' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/active original gate and Pareto observation: authority=5b/5e/W.6; duplicate check=registered immutable identities and previous terminal receipts; accounts=eight approved SC203 profiles/CPU/GPU=0. Read-only serialized per-account polls; no jobs, downloads or scientific calls.')
terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}
paths, rows = [dest], []
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
for registered in read(base / 'v20b/kaggle-runs.json')['runs']:
    folder = Path(registered['folder'])
    if not (folder.name.startswith(('blend-score-', 'blend-plan-', 'blend-render-')) or '-f0-gate-' in folder.name):
        continue
    if not (folder / 'submission.json').exists() or (folder / 'rejected-no-job.json').exists():
        continue
    old = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    if old.get('status') in terminal:
        continue
    assert registered['account'] in {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
    assert not Path('STOP').exists()
    before = set((folder / 'polls').glob('*'))
    run = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/bounded_observation_v22.py',
        'poll', str(folder), '--remote'], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (folder.name + '.redacted.log')).write_text(run.stdout.replace(str(Path.home()), '<HOME>'))
    now = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    rows.append(dict(folder=str(folder), account=registered['account'], returncode=run.returncode, observation=now))
    paths += sorted(set((folder / 'polls').glob('*')) - before)
    if (folder / 'latest-status.json').exists():
        paths.append(folder / 'latest-status.json')
    print(json.dumps(dict(job=folder.name, status=now.get('status'), returncode=run.returncode)), flush=True)
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs, observations=rows,
    submissions=0, metric_calls=0, downloads=0, gpu_hours=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original gate and Pareto observations saved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 observe original active gate and Pareto jobs',
    'Collect terminal original gate/Pareto reports; first-submit only verified unique unsubmitted owners within free CPU slots. Preserve sealed scores and independent F0/F1/F2 gates.', paths)
