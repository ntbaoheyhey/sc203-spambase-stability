"""Finish interrupted launch preparation while preserving the two original jobs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
progress('PRE-STEP v22/paired F0 launch-control completion: authority=v22 sections 2/V.4 and 5b/5e; '
    'duplicate check=original full-cache and Pareto jobs retained, both pilot arms have no submission; '
    'account=none/GPU=0. Continue interrupted local preparation with crash-window launch guards '
    'and explicit arm tracking; no metric, model or remote request.')
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v22/paired-f0-launch-control-preparation-v1'
assert not dest.exists()
for arm in ('fgd', 'dft'):
    assert not (base / 'v20b' / (arm + '-f0-oracle-v22') / 'submission-intent.json').exists()
state = Path('scripts/v21/state_checkpoint.py')
source = state.read_text()
before = "'full-train-cache-', 'full-cache-')):"
after = "'full-train-cache-', 'full-cache-', 'fgd-f0-', 'dft-f0-')):"
assert source.count(before) == 1
source = source.replace(before, after)
before = '    lines = [\n'
after = ("    f0_jobs = [job for job in jobs if job['name'].startswith(('fgd-f0-', 'dft-f0-'))]\n"
    "    if f0_jobs:\n"
    "        phase_r_summary = phase_r_summary.replace('F0/F1/F2 remain unrun',\n"
    "            'F0 original arms: ' + ', '.join(job['name'] + '=' + job['status'] for job in f0_jobs)\n"
    "            + '; F1/F2 remain gated pending independent scientific results')\n"
    '    lines = [\n')
assert source.count(before) == 1
source = source.replace(before, after)
candidate = Path('.qa/v21/scripts/state_paired_f0_tracking_v22.py')
candidate.write_text(source)
names = ['submit_paired_f0_current_v22.py', 'test_paired_f0_launch_control_v22.py',
         'collect_original_summary_v22.py', 'bind_compact_paired_f0_v22.py']
subprocess.run(['python3', '-m', 'py_compile', str(candidate),
    *[str(Path('.qa/v21/scripts') / name) for name in names]], check=True)
dest.mkdir(parents=True)
env = dict(os.environ, PYTHONPATH='.qa/v21/scripts:src:scripts/v21:scripts/v20')
tested = subprocess.run(['python3', '-m', 'unittest', '-v', 'test_paired_f0_launch_control_v22'],
    env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(dest / 'tests.log').write_text(tested.stdout.replace(str(Path.home()), '<HOME>'))
assert tested.returncode == 0 and 'Ran 6 tests' in tested.stdout, tested.stdout[-2000:]
state.write_text(candidate.read_text())
for name in names:
    shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
shutil.copyfile(__file__, dest / Path(__file__).name)
receipt = dict(utc=utc(), status='PASS_PAIRED_F0_LAUNCH_CONTROL', tests=6,
    source_hashes={name: sha(dest / name) for name in names},
    original_jobs_preserved=True, scientific_worker_changed=False,
    training_jobs=0, remote_requests=0, metric_calls=0, gpu_hours=0,
    summary_path_review='Original worker cache path is full-train-cache-owner/cache.json, resolved below collected-summary; unchanged.',
    next='Collect original full-cache audit when COMPLETE; require passing full-support report and fresh quota before immutable paired binding and first submissions.')
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
progress('RESULT v22/paired F0 launch controls: 6 crash-window checks PASS; both arms tracked separately; '
    'original scientific worker unchanged; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 prepare guarded original paired F0 launches', receipt['next'], [dest, state])
print(json.dumps(receipt), flush=True)
