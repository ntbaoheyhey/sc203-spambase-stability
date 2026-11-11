"""Read original CPU profile and Pareto logs once, serially and bounded."""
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
dest = base.parent / 'v22/cpu-continuation-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/original CPU continuation logs: authority=v22 5b/5e; duplicate check=original '
         'committed CPU profile and third Pareto identities, no submission or scoring; account=lquangnhtt/GPU=0. '
         'Bounded read-only log streams serialized on the account.')
paths, rows = [dest], []
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
for name in ('f0-train-cpu-v22', 'blend-dev-source-03-v22'):
    folder = base / name
    identity = folder / 'submission.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
    assert read(folder / 'spec.json')['account'] == 'lquangnhtt'
    assert not Path('STOP').exists()
    before = set((folder / 'polls').iterdir())
    result = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
                            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    observed = sorted(set((folder / 'polls').iterdir()) - before)
    assert all(p.name.startswith('stream-') for p in observed)
    paths.extend(observed)
    (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    rows.append(dict(job=name, returncode=result.returncode, observations=[str(p) for p in observed]))
record = dict(utc=utc(), documents=docs, observations=rows, new_jobs=0, metric_calls=0,
              gpu_hours=0, remote_retries=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/original CPU continuation logs retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 observe original CPU profile and Pareto progress',
           'Inspect original CPU timing and Pareto logs; collect only terminal original owners; '
           'finish CPU runtime certification and bind matched recovery only if all 77 steps fit.', paths)
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), observations=rows)), flush=True)
