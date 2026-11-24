"""Reconcile inherited live operations without restarting or duplicating them."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
progress('PRE-STEP 5e/re-entry reconciliation: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=exact-once entries, original collector receipt and current process inventory; account=none/GPU=0. Preserve inherited extension dispatcher and watcher; no metric, job, download or restart.')
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v21/resume-checks'/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
for label in ['v21c fix-1', 'v21c fix-3 / section 5e']:
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## '+label+'\n') == 1
    assert Path('docs/v21/STATE.md').read_text().count(label) == 1
collector = read(base/'v21/fix-1/collector-reconciled.json')
assert sha(collector['receipt']['path']) == collector['receipt']['sha256']
assert all(sha(pin['path']) == pin['sha256'] for pin in read(collector['receipt']['path'])['files'])
processes = subprocess.check_output(['ps','-axo','pid,ppid,etime,command'],text=True).splitlines()
processes = [line.replace(str(Path.home()), '<HOME>') for line in processes
             if any(name in line for name in ['advance_extension_ready.py','bounded_observation.py','tools/v16_watch.py','extension_gpu_operation.py']) and ' -lc ' not in line]
jobs = []
for path in sorted((base/'v20b').glob('*/submission.json')):
    if not path.parent.name.startswith(('baseline-score-','extension-')):
        continue
    folder = path.parent
    spec, sub = read(folder/'spec.json'), read(path)
    stat = read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
    jobs.append(dict(name=folder.name,account=spec['account'],gpu=spec['gpu'],
        kernel_id=sub.get('kernel_id'),ref=sub.get('ref'),saved_status=stat.get('status'),
        status_utc=stat.get('utc'),collected=(folder/'metadata-collection.json').exists(),
        rejected_no_job=(folder/'rejected-no-job.json').exists()))
record = dict(utc=utc(),documents=docs,authorizations_exact_once=True,
    original_collector_receipt_verified=True,watcher_restart=False,new_jobs=0,metric_calls=0,
    processes=processes,jobs=jobs,free_bytes=shutil.disk_usage('.').free,
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT 5e/re-entry reconciliation: both requested amendments already exact-once, original collector bytes verified, inherited dispatcher and watcher preserved; evidence='+str(dest/'receipt.json'))
checkpoint('v21 reconcile inherited overnight operations',
    'Preserve active extension dispatcher; collect complete original baseline owners once, then diagnose parked extension owners and close complete-support reports.',[dest])
print(json.dumps(dict(receipt=str(dest/'receipt.json'),processes=processes,jobs=jobs)),flush=True)
