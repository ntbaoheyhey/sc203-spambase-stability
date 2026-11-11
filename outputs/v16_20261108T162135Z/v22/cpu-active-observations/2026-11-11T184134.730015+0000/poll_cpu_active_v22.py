"""Serialized status-only observation of original CPU continuation owners."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z/v20b')
jobs = sys.argv[1:] or ['f0-train-cpu-v22', 'f0-cpu-check-v22', 'blend-dev-source-03-v22']
assert all(name.startswith(('f0-train-', 'f0-cpu-', 'f0-eval-', 'blend-dev-source-', 'fgd-f0-cpu-', 'dft-f0-cpu-')) for name in jobs)
dest = base.parent / 'v22/cpu-active-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/original CPU owner status: authority=v22 5b/5e; duplicate check=committed '
         'original identities, terminal owners skipped; account=lquangnhtt/GPU=0. Serialized read-only polls, '
         'no resubmission, metrics or model calls.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
paths, rows = [dest], []
for name in jobs:
    folder = base / name
    for filename in ('spec.json', 'submission.json'):
        path = folder / filename
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
    assert spec['account'] == 'lquangnhtt' and not spec['gpu'] and identity['kernel_id']
    prior = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
    if prior.get('status') in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
        rows.append(dict(job=name, prior_terminal=prior, remote_calls=0))
        continue
    assert not Path('STOP').exists()
    before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
    result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/bounded_observation_v22.py',
                             'poll', str(folder), '--remote'], env=env, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    status = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None
    rows.append(dict(job=name, account=spec['account'], kernel_id=identity['kernel_id'],
                     returncode=result.returncode, observation=status))
    paths.extend(sorted(set((folder / 'polls').iterdir()) - before))
    if (folder / 'latest-status.json').exists():
        paths.append(folder / 'latest-status.json')
record = dict(utc=utc(), documents=docs, observations=rows, new_jobs=0, metric_calls=0, gpu_hours=0, remote_retries=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
states = [(row['job'], (row.get('observation') or row.get('prior_terminal') or {}).get('status')) for row in rows]
progress('RESULT v22/original CPU owner status: ' + json.dumps(states) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 observe original CPU continuation owners',
           'Collect original terminal CPU certification, F0 recovery or Pareto owners once. Prepare native '
           'evaluation input timing and bind scoring only to complete checkpoints; keep F1/F2 gated.', paths)
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), states=states)), flush=True)
