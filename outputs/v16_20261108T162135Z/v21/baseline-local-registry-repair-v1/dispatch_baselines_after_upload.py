"""Perform first submissions only after local-only dispatch failures."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import read, sha

plan = Path('outputs/v16_20261108T162135Z/v21/baseline-generation-parts-v2/distribution.json')
assert subprocess.check_output(['git', 'show', 'HEAD:'+str(plan)]) == plan.read_bytes()
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'),
           PYTHONPATH=os.pathsep.join(['scripts/v20', os.environ.get('PYTHONPATH', '')]))
for job in read(plan)['jobs']:
    folder = Path(job['folder'])
    if any((folder/name).exists() for name in ['submission-intent.json', 'submission.json', 'submission-result-after-local-lock.json']):
        print(json.dumps(dict(folder=str(folder), status='EXISTING_ACTION_RECONCILE_NO_REPEAT')), flush=True)
        continue
    run = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/baseline_gpu_operation_after_local_lock.py', 'submit', str(folder)], env=env)
    print(json.dumps(dict(folder=str(folder), returncode=run.returncode, automatic_retry=False)), flush=True)
    if run.returncode:
        raise SystemExit('Inspect original action receipt before next submission')
