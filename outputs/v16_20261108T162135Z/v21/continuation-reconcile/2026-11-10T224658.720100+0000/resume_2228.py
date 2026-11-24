"""Reconcile continuation receipts without launching or duplicating work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

docs = reenter()
progress('PRE-STEP 5e/continuation reconciliation: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=exact-once amendment entries, original collector13589 receipt and existing job intents/processes; account=none/GPU=0. Reuse all original jobs and sealed data; no restart, download or metric request.')
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v21/continuation-reconcile'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
auth = Path('docs/v20/AUTHORIZATION.md').read_text()
state = Path('docs/v21/STATE.md').read_text()
counts = {label: {'authorization': auth.count('## '+label+'\n'), 'state': state.count(label+' —')}
          for label in ['v21c fix-1', 'v21c fix-3 / section 5e']}
assert all(value == {'authorization':1,'state':1} for value in counts.values())
original = read(base/'v21/fix-1/collector-reconciled.json')
pin = original['receipt']
assert sha(pin['path']) == pin['sha256']
for item in read(pin['path'])['files']:
    assert sha(item['path']) == item['sha256']
processes = subprocess.check_output(['ps','-axo','pid,ppid,etime,command'],text=True)
selected = [line.strip().replace(str(Path.home()),'<HOME>') for line in processes.splitlines()
            if any(value in line for value in ['scripts/v20/kaggle_job.py collect-json', 'tools/v16_watch.py', 'caffeinate -i -s', '.qa/v21/scripts/']) and ' -lc ' not in line]
jobs = []
for folder in sorted((base/'v20b').iterdir()):
    if not (folder/'spec.json').exists() or not folder.name.startswith(('codec-score-', 'ablation-score-', 'baseline-', 'bootstrap-cache-v2-','codec-comparison-')):
        continue
    spec = read(folder/'spec.json')
    saved = read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
    receipt = folder/'metadata-collection.json'
    jobs.append(dict(name=folder.name,account=spec['account'],submitted=(folder/'submission.json').exists(),
        intent=(folder/'submission-intent.json').exists(),status=saved.get('status'),utc=saved.get('utc'),
        collection=dict(path=str(receipt),sha256=sha(receipt),files=len(read(receipt)['files'])) if receipt.exists() else None))
evidence = dict(utc=utc(),status='CONTINUATION_RECONCILED',reentry_documents=docs,authorization_counts=counts,
    original_collector=pin,original_collector_files_verified=len(read(pin['path'])['files']),
    original_collector_alive=subprocess.run(['ps','-p','13589'],stdout=subprocess.DEVNULL).returncode==0,
    processes=selected,jobs=jobs,disk_free_bytes=shutil.disk_usage('.').free,
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
(dest/'git-continuation-log.txt').write_text(subprocess.check_output(['git','log','--oneline','684033b8..HEAD'],text=True))
shutil.copyfile(__file__,dest/'resume_2228.py')
with Path('docs/v21/RECONCILE_v21c.md').open('a') as stream:
    stream.write('\n## '+evidence['utc']+' — overnight continuation reconciliation\n\n'
        'Both amendment entries remain exactly once in AUTHORIZATION and STATE. The original collector13589 result and all '+str(evidence['original_collector_files_verified'])+' recorded file hashes pass; no second collector or watcher restart was launched. Current original job identities and saved statuses, live collectors, disk and HEAD are recorded in `'+str(dest/'evidence.json')+'`. No partial group statistics, inference or metric request occurred.\n')
progress('RESULT 5e/continuation reconciliation: amendment counts and collector13589 receipt hashes PASS; original jobs/processes retained. Evidence='+str(dest/'evidence.json'))
checkpoint('v21 reconcile overnight continuation and original owners',
    'Finish verified cache runtime receipts and uniquely owned baseline score partitions; poll original Phase R and collect terminal results only after excluding existing collectors.',
    [dest,'docs/v21/RECONCILE_v21c.md'])
print(json.dumps(dict(evidence=str(dest/'evidence.json'),processes=selected,jobs=jobs),indent=2))
