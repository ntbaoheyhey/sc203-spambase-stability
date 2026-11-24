"""Observe all active original F0 and reserved Pareto owners, metadata only."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, utc

base = Path('outputs/v16_20261108T162135Z')
lock = (base / 'local-only/watch/v23-current-observer.lock').open('a')
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
documents = reenter()
dest = base / 'v23/reached-owner-polls' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/reached owner observation: authority=5b/5e/W.6; duplicate check=original registry and terminal receipts; approved SC203 accounts, read-only/GPU=0. Include gates and reserved renders; no submit, download or scientific call.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
paths, rows = [dest], []
terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}
allowed = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
for registered in read(base / 'v20b/kaggle-runs.json')['runs']:
    folder = Path(registered['folder'])
    if not ('-f0-' in folder.name or folder.name.startswith('blend-')):
        continue
    if not (folder / 'submission.json').exists():
        continue
    previous = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    if previous.get('status') in terminal:
        continue
    assert registered['account'] in allowed and not Path('STOP').exists()
    before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
    result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/bounded_observation_v22.py', 'poll', str(folder), '--remote'], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (folder.name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    current = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    rows.append(dict(folder=str(folder), account=registered['account'], returncode=result.returncode, observation=current))
    if (folder / 'polls').exists():
        paths.extend(sorted(set((folder / 'polls').iterdir()) - before))
    if (folder / 'latest-status.json').exists():
        paths.append(folder / 'latest-status.json')
    print(json.dumps(dict(job=folder.name, status=current.get('status'), returncode=result.returncode)), flush=True)
record = dict(utc=utc(), documents=documents, observations=rows, metric_calls=0, submissions=0, downloads=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/reached owner observation: ' + str(len(rows)) + ' original owners; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 observe original gates scores and reserved renders', 'Collect terminal original F0 and Pareto reports; evaluate only full-support unchanged gates. Continue unique reserved rendering, then freeze global request ownership before scoring. F1/F2 remain gated.', paths)
print(json.dumps(dict(status='ORIGINAL_REACHED_OWNERS_OBSERVED', receipt=str(dest / 'receipt.json'))), flush=True)
