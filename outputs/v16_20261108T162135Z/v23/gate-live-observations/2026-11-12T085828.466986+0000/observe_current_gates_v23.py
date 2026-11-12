"""Bounded original gate logs; no analysis, submission or interruption."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/gate-live-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/original gate progress: authority=5b/5e/W.6; duplicate check=original submitted gates, read-only logs; account=sirvesta128/GPU=0. Serial bounded reads; no scientific execution or interruption.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
paths, observations = [dest], []
for name in ('dft-f0-gate-v23', 'fgd-f0-gate-v23'):
    folder = base / 'v20b' / name
    identity = folder / 'submission.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
    before = set((folder / 'polls').glob('*'))
    result = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
        env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    created = sorted(set((folder / 'polls').glob('*')) - before)
    paths.extend(created)
    observations.append(dict(job=name, returncode=result.returncode, evidence=list(map(str, created))))
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs, observations=observations,
    metric_calls=0, submissions=0, gpu_hours=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original gate progress observed; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 inspect original F0 gate progress',
    'Continue unique original gates and Pareto request ownership preparation; collect only terminal reports and preserve scientific thresholds.', paths)
print(json.dumps(observations), flush=True)
