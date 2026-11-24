"""First remote CPU submission after a proved local-only lock failure."""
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
assert folder == Path('outputs/v16_20261108T162135Z/v20b/fgd-f0-render-01-v23')
spec = read(folder / 'spec.json')
assert spec['account'] == 'lquangnhtt' and not spec['gpu']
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
for file in ('spec.json', 'inputs.json', 'run.py', 'submission-result.json'):
    p = folder / file
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
progress('PRE-STEP v23/F0 first remote submit after local mutex release: authority=W.6 and fix-1; '
         'duplicate check=original local BlockingIOError, no HTTP/identity/intent/kernel/registered ref; '
         'account=lquangnhtt, CPU/GPU=0. Preserve original failed dispatch receipt and use a new '
         'attempt receipt; immutable source, rows and scientific pins unchanged.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
import kaggle_job
original_put, original_registry = kaggle_job.put, kaggle_job.registry
def preserve_put(path, value):
    original_put(result_path if Path(path) == prior else path, value)
def separate_registry(value):
    value = dict(value, run_id=folder.name + '-after-local-lock',
                 evidence=dict(path=str(result_path), sha256=sha(result_path)))
    original_registry(value)
kaggle_job.put, kaggle_job.registry = preserve_put, separate_registry
try:
    kaggle_job.submit(folder, spec)
finally:
    kaggle_job.put, kaggle_job.registry = original_put, original_registry
assert read(prior) == failed
result = read(result_path)
dest = Path('outputs/v16_20261108T162135Z/v23/local-dispatch-recovery') / utc().replace(':', '')
dest.mkdir(parents=True)
receipt = dict(utc=utc(), documents=docs, original=dict(path=str(prior), sha256=sha(prior)),
               result=dict(path=str(result_path), sha256=sha(result_path)),
               status=result['status'], scientific_changes=False, remote_retry=False)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 first remote submit: ' + result['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 dispatch original FGD render after local lock',
           'Monitor both original first render partitions and distribute unique remaining partitions '
           'after private recipient verification; all F0 quality gates still pending.',
           [folder, dest, folder.parent / 'kaggle-runs.json', 'registry/v20-runs.jsonl'])
print(json.dumps(receipt), flush=True)
