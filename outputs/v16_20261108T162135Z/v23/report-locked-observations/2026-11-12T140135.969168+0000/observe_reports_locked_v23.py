"""Read existing logs in-process so the account lock wrapper is effective."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, utc
import kaggle_progress

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/report-locked-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
names = sys.argv[1:]
assert names and len(names) == len(set(names))
progress('PRE-STEP v23/original report logs with serialized account locks: authority=5b/5e/W.6/fix-1; duplicate check=committed original identities, read-only bounded stream; accounts=explicit eight-profile scope/GPU=0. Remedy for local observer lock contention only; no remote retry, metric or job interruption.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
paths, observations = [dest], []
for name in names:
    assert '/' not in name and (name.startswith(('blend-score-', 'blend-plan-')) or name in ('dft-f0-gate-v23', 'fgd-f0-gate-v23'))
    folder = base / 'v20b' / name
    spec = read(folder / 'spec.json')
    assert spec['account'] in {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
    identity = folder / 'submission.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(identity)]) == identity.read_bytes()
    before = set((folder / 'polls').glob('stream-*'))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        kaggle_progress.main(folder)
    (dest / (name + '.redacted.log')).write_text(output.getvalue().replace(str(Path.home()), '<HOME>'))
    created = sorted(set((folder / 'polls').glob('stream-*')) - before)
    paths.extend(created)
    summaries = [read(p / 'summary.json') for p in created if (p / 'summary.json').exists()]
    observations.append(dict(job=name, summaries=summaries, paths=list(map(str, created))))
    print(json.dumps(observations[-1]), flush=True)
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=docs, observations=observations,
    metric_calls=0, statistical_calls=0, new_jobs=0, interrupted_jobs=0, gpu_hours=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original report log reads retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 inspect original reports through serialized account locks',
    'Preserve running F0 gate jobs; collect terminal original Pareto reports, close deferred unique owners and finish complete raw-seal reporting on Kaggle.', paths)
