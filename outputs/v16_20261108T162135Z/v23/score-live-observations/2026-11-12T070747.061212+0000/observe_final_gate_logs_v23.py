"""Read bounded logs for explicitly named original scorers, without interruption."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/score-live-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
names = sys.argv[1:]
assert names and len(names) == len(set(names))
progress('PRE-STEP v23/original F0 scorer logs: authority=5b/5e/W.6; duplicate check=committed original scorer identities and read-only stream, no metric/submit; accounts=explicit named SC203 scorer owners/CPU/GPU=0. Bounded log reads only; preserve every remote job and score.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
rows, paths = [], [dest]
for name in names:
    assert ('-f0-score-' in name or '-f0-gate-' in name) and name.endswith('-v23') and '/' not in name
    folder = base / 'v20b' / name
    spec = read(folder / 'spec.json')
    assert spec['account'] in {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique',
                               'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
    identity = folder / 'submission.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
    before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
    run = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
                         env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    observed = sorted(path for path in set((folder / 'polls').iterdir()) - before
                      if path.name.startswith('stream-'))
    paths.extend(observed)
    (dest / (name + '.redacted.log')).write_text(run.stdout.replace(str(Path.home()), '<HOME>'))
    rows.append(dict(job=name, returncode=run.returncode, observations=list(map(str, observed))))
record = dict(utc=utc(), documents=documents, observations=rows, metric_calls=0,
              submissions=0, gpu_hours=0, job_interrupted=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original scorer logs retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 inspect original final scorer progress',
           'Continue original score collection and exact private input access; audit 19 complete partitions per arm and run unchanged gates on Kaggle. Keep F1/F2 gated and preserve the active blend chain.', paths)
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), observations=rows)), flush=True)
