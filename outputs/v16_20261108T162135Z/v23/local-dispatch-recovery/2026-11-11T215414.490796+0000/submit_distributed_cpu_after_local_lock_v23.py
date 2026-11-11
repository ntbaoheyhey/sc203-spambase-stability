"""First remote request after a proved local-only failure; preserve the failure."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
folder = Path(sys.argv[1])
base = Path('outputs/v16_20261108T162135Z')
plan = base / 'v23/f0-recipient-render-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(plan)]) == plan.read_bytes()
item, = [j for j in read(plan)['jobs'] if j['folder'] == str(folder)]
spec = read(folder / 'spec.json')
assert spec['account'] == item['account'] and not spec['gpu']
for name in ('bootstrap', 'recipient'):
    if name in item:
        assert sha(item[name]['path']) == item[name]['sha256']
prior = folder / 'submission-result.json'
failed = read(prior)
assert failed['error_type'] == 'BlockingIOError' and failed['http_status'] is None
assert not (folder / 'submission-intent.json').exists()
assert not (folder / 'submission.json').exists()
assert not list((folder / 'submission-transport').glob('http-*.json'))
assert not list((folder / 'submission-transport').glob('identity.json'))
assert not any(r['ref'] == spec['ref'] for r in read(folder.parent / 'kaggle-runs.json')['runs'])
result_path = folder / 'submission-result-after-local-lock.json'
assert not result_path.exists()
for name in ('spec.json', 'inputs.json', 'run.py', 'submission-result.json'):
    path = folder / name
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
progress('PRE-STEP v23/F0 distributed first request after local lock: authority=W.6/fix-1; '
         'duplicate check=no HTTP, identity, intent or registered job; original failed dispatch retained; '
         'account='+spec['account']+'/CPU/GPU=0; recipient pins match committed distribution. No remote retry.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
import kaggle_job
original_put, original_registry = kaggle_job.put, kaggle_job.registry
def preserve_put(path, value):
    original_put(result_path if Path(path) == prior else path, value)
def separate_registry(value):
    original_registry(dict(value, run_id=folder.name + '-after-local-lock',
                           evidence=dict(path=str(result_path), sha256=sha(result_path))))
kaggle_job.put, kaggle_job.registry = preserve_put, separate_registry
try:
    kaggle_job.submit(folder, spec)
finally:
    kaggle_job.put, kaggle_job.registry = original_put, original_registry
assert read(prior) == failed
result = read(result_path)
dest = base / 'v23/local-dispatch-recovery' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
receipt = dict(utc=utc(), documents=docs, folder=str(folder), original=dict(path=str(prior), sha256=sha(prior)),
               result=dict(path=str(result_path), sha256=sha(result_path)),
               status=result['status'], scientific_changes=False, remote_retry=False)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 distributed first request: '+result['status']+'; evidence='+str(dest/'receipt.json'))
checkpoint('v23 dispatch original distributed F0 after local lock',
           'Continue unique paired renders and original F0 scorers; no replay or gate change.',
           [folder, dest, folder.parent / 'kaggle-runs.json', 'registry/v20-runs.jsonl'])
print(json.dumps(receipt), flush=True)
