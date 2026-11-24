"""Submit one verified CPU scorer, preserving any proved local-only failures."""
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = Path(sys.argv[1])
assert folder.parent == base / 'v20b' and folder.name.startswith(('blend-score-', 'blend-plan-'))
docs = reenter()
spec = read(folder / 'spec.json')
allowed = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique',
           'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
assert spec['account'] in allowed and not spec['gpu']
assert not (folder / 'submission-intent.json').exists()
assert not (folder / 'submission.json').exists()
assert not any(r['ref'] == spec['ref'] for r in read(base / 'v20b/kaggle-runs.json')['runs'])
assert not list((folder / 'submission-transport').glob('http-*.json'))
assert not list((folder / 'submission-transport').glob('identity.json'))
priors = sorted(folder.glob('submission-result*.json'))
for p in [folder / 'spec.json', folder / 'inputs.json', Path(spec['script']), *priors]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes(), p
for p in priors:
    failure = read(p)
    assert failure['error_type'] == 'BlockingIOError' and failure['http_status'] is None
verification = []
for p in (base / 'v23/parallel-input-access').glob('*/receipt.json'):
    receipt = read(p)
    if receipt.get('status') == 'PRIVATE_PARALLEL_INPUTS_VERIFIED' and receipt.get('spec') == dict(path=str(folder / 'spec.json'), sha256=sha(folder / 'spec.json')):
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
        verification.append(dict(path=str(p), sha256=sha(p)))
assert verification, 'Existing private input verification is required'
active = []
for row in read(base / 'v20b/kaggle-runs.json')['runs']:
    peer = Path(row['folder'])
    if row['account'] != spec['account'] or row.get('gpu') or not (peer / 'submission.json').exists() or (peer / 'rejected-no-job.json').exists():
        continue
    status_path = peer / 'latest-status.json'
    status = read(status_path) if status_path.exists() else dict(
        utc=read(peer / 'submission-intent.json')['utc'], status='NOT_YET_POLLED')
    if status['status'] not in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}:
        assert (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(status['utc'])).total_seconds() < 540
        active.append(peer.name)
assert len(active) < 5, 'No verified free CPU slot'
dest = base / 'v23/serialized-first-submission' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
result_path = folder / ('submission-result-serialized-' + str(len(priors)) + '.json') if priors else folder / 'submission-result.json'
assert not result_path.exists()
progress('PRE-STEP v23/serialized first Pareto request: authority=V change 2/W.6/fix-1; duplicate check=no intent, identity, HTTP or registered ref; all previous receipts prove local mutex failure; account=' + spec['account'] + '/CPU/GPU=0, active CPU owners=' + str(active) + '. Preserve every prior receipt, wait inside the actual submit process, call SaveKernel once only.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
import common
import kaggle_job
import remote
original_put, original_registry, original_mutex = kaggle_job.put, kaggle_job.registry, remote.mutex

def preserve_put(path, value):
    original_put(result_path if Path(path) == folder / 'submission-result.json' else path, value)

def preserve_registry(value):
    if priors:
        value = dict(value, run_id=folder.name + '-serialized-' + str(len(priors)),
                     evidence=dict(path=str(result_path), sha256=sha(result_path)))
    original_registry(value)

def wait_mutex(kind='cpu-worker'):
    if kind != 'remote-controller':
        return original_mutex(kind)
    stream = (common.OUT / ('.' + kind + '.lock')).open('a')
    started = time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return stream
        except BlockingIOError:
            if time.monotonic() - started >= 45:
                stream.close()
                raise
            time.sleep(0.25)

kaggle_job.put, kaggle_job.registry, remote.mutex = preserve_put, preserve_registry, wait_mutex
try:
    kaggle_job.submit(folder, spec)
finally:
    kaggle_job.put, kaggle_job.registry, remote.mutex = original_put, original_registry, original_mutex
record = dict(utc=utc(), documents=docs, folder=str(folder), private_verification=verification,
              prior_failures=[dict(path=str(p), sha256=sha(p)) for p in priors],
              result=dict(path=str(result_path), sha256=sha(result_path)),
              status=read(result_path)['status'], remote_retry=False, scientific_changes=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/serialized first Pareto request: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 submit unique Pareto contract or plan',
           'Collect original F0 gates and Pareto contracts; freeze complete request ownership on Kaggle before new PQ or blend scoring. F1/F2 remain gated.',
           [folder, dest, base / 'v20b/kaggle-runs.json', 'registry/v20-runs.jsonl'])
print(json.dumps(dict(status=record['status'], folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
if record['status'] != 'SUBMITTED_VERIFIED_PRIVATE_CPU':
    raise SystemExit(2)
