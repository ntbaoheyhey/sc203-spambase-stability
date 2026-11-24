"""One bounded original-job log observation, with a state checkpoint."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, utc

documents = reenter()
folder = Path('outputs/v16_20261108T162135Z/v20b/full-cache-r1-v22')
assert (folder / 'submission.json').exists()
progress('PRE-STEP v22/full-cache original progress observation: authority=sections 5b/5e; '
         'duplicate check=single original running full-cache-r1-v22 identity; account=lquangnhtt/GPU=0. '
         'Bounded read-only live logs, no retry or job mutation.')
before = set((folder / 'polls').iterdir())
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
result = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
    env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
dest = Path('outputs/v16_20261108T162135Z/v22/full-cache-live-observations') / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
paths = sorted(set((folder / 'polls').iterdir()) - before)
assert all(p.name.startswith('stream-') for p in paths)
from pathlib import Path as _Path
record = dict(utc=utc(), documents=documents, returncode=result.returncode,
              original_job=str(folder), observations=[str(p) for p in paths],
              new_jobs=0, metric_calls=0, gpu_hours=0, original_job_untouched=True)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'command.redacted.log').write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/full-cache original log observation saved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 observe original full-cache progress',
    'Inspect original bounded log, retain the running cache audit; finish second Pareto owner private preflight '
    'and gated paired F0 compact binding from original audit results.', [dest, *paths])
print(json.dumps(record), flush=True)
