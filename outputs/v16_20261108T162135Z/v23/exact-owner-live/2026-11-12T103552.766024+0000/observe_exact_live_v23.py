"""Observe one immutable original or recovery owner without affecting execution."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
name = sys.argv[1]
assert '/' not in name and name.startswith(('blend-score-', 'blend-plan-'))
folder = base / 'v20b' / name
identity = folder / 'submission.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
assert not (folder / 'rejected-no-job.json').exists()
spec = read(folder / 'spec.json')
assert spec['account'] in {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
progress('PRE-STEP v23/exact owner live log: authority=5b/5e/W.6; duplicate check=original committed submission identity, bounded read only; account=' + spec['account'] + '/CPU/GPU=0. Preserve active job and all metrics.')
dest = base / 'v23/exact-owner-live' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
before = set((folder / 'polls').glob('stream-*'))
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
run = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)], env=env, capture_output=True, text=True)
(dest / 'observer.redacted.log').write_text((run.stdout + run.stderr).replace(str(Path.home()), '<HOME>'))
after = sorted(set((folder / 'polls').glob('stream-*')) - before)
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs, folder=str(folder), observations=list(map(str, after)), returncode=run.returncode, metric_calls=0, submissions=0, jobs_interrupted=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/exact owner live log retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 observe exact Pareto recovery progress', 'Collect terminal exact Pareto reports, then distribute only remaining frozen request owners; preserve both original F0 gates.', [dest, *after])
print(run.stdout, flush=True)
