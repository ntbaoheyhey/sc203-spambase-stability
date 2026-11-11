"""Observe original F0 jobs and checkpoint current metadata, without new compute."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-continuation-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
names = sys.argv[1:] or ['fgd-f0-cpu-r1-v22', 'dft-f0-render-01-v23']
progress('PRE-STEP v23/F0 original continuation: authority=D-0, W.1/W.6 and 5b/5e; '
         'duplicate check=original committed spec/submission and existing result collections; '
         'account=lquangnhtt read-only/quota=0 GPU. Poll and read small logs only; '
         'retain original training/rendering, prepared datasets and all sealed metrics.')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
paths, observations = [dest], []
for name in names:
    folder = base / 'v20b' / name
    for filename in ('spec.json', 'submission.json'):
        file = folder / filename
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(file)]) == file.read_bytes()
    spec = read(folder / 'spec.json')
    assert spec['account'] == 'lquangnhtt' and not spec['gpu']
    before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
    result = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/bounded_observation_v22.py',
        'poll', str(folder), '--remote'], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (name + '-poll.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    status = read(folder / 'latest-status.json')
    observation = dict(job=name, status=status, poll_returncode=result.returncode)
    if not (folder / 'summary-collection.json').exists():
        logs = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
            env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (dest / (name + '-stream.redacted.log')).write_text(logs.stdout.replace(str(Path.home()), '<HOME>'))
        observation['stream_returncode'] = logs.returncode
    added = sorted(set((folder / 'polls').iterdir()) - before)
    paths.extend(added)
    paths.append(folder / 'latest-status.json')
    observation['new_observation_paths'] = list(map(str, added))
    observations.append(observation)
pins = {}
for rel in ('v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v23/dft-final-render-binding-v1/receipt.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json'):
    file = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(file)]) == file.read_bytes()
    pins[str(file)] = sha(file)
record = dict(utc=utc(), documents=documents, observations=observations, pins=pins,
              free_bytes=shutil.disk_usage('.').free, submissions=0, metrics=0, model_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 original continuation: ' + json.dumps([(o['job'], o['status']['status']) for o in observations])
         + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 observe original F0 training and dev render',
           'Inspect original render setup/logs, then submit only unique prepared partitions after setup succeeds. '
           'Collect final FGD metadata when COMPLETE and bind its matched 77-step CPU checkpoint. '
           'W1/W2 are complete; quality/F1/F2 remain gated.', paths)
print(json.dumps(record), flush=True)
