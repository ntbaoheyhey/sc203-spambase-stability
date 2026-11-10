"""Preserve pending local index evidence and reconcile without remote replay."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

root = Path('outputs/v16_20261108T162135Z/v21')
dest = root/'resume-2215-reconciliation'
assert not dest.exists()
progress('PRE-STEP 5e/resume local checkpoint reconciliation: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=existing exact-once entries, original collector receipt, pending cache creation receipt and live process inventory; account=none/GPU=0. No watcher restart, collector duplication, remote mutation or metric call.')
staged = [p.decode() for p in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if p]
assert staged and all(p.startswith(('docs/v20/PROGRESS.md', 'docs/v21/', str(root),
    'outputs/v16_20261108T162135Z/v20b/visqol-setup-2-localefix/')) for p in staged)
dest.mkdir()
backup = Path('.qa/v21/resume-2215-index-backup')
backup.mkdir(exist_ok=False)
snapshots=[]
for path in staged:
    data=subprocess.check_output(['git','show',':'+path])
    saved=backup/path
    saved.parent.mkdir(parents=True,exist_ok=True)
    saved.write_bytes(data)
    snapshots.append(dict(path=path,index_sha256=hashlib.sha256(data).hexdigest(),working_sha256=sha(path)))
for name in ['STATE.md','HANDOFF_v21.md']:
    shutil.copyfile(Path('docs/v21')/name,backup/('working-'+name))
model=Path('outputs/v16_20261108T162135Z/v20b/visqol-setup-2-localefix/collected/visqol-build/libsvm_nu_svr_model.txt')
receipt=model.parents[2]/'summary-collection.json'
assert any(row['path']==str(model) and row['sha256']==sha(model) for row in read(receipt)['files'])
check=subprocess.run(['git','diff','--cached','--check'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(backup/'whitespace-check.txt').write_text(check.stdout)
issues=[line for line in check.stdout.splitlines() if ': trailing whitespace.' in line or ': new blank line at EOF.' in line]
assert check.returncode and issues and all(line.startswith(str(model)+':') for line in issues)
auth=Path('docs/v20/AUTHORIZATION.md').read_text()
state=Path('docs/v21/STATE.md').read_text()
for label in ['v21c fix-1','v21c fix-3 / section 5e']:
    assert auth.count('## '+label+'\n')==1 and state.count(label)==1
original=read(root/'fix-1/collector-reconciled.json')
assert subprocess.run(['ps','-p',str(original['original_collector_pid'])],stdout=subprocess.DEVNULL).returncode!=0
assert sha(original['receipt']['path'])==original['receipt']['sha256']
for pin in read(original['receipt']['path'])['files']:
    assert sha(pin['path'])==pin['sha256']
cache=root/'combined-cache-lq-v1'
assert read(cache/'created.json')['status']=='CREATED_PENDING_VERIFICATION'
result=dict(utc=utc(),status='RECONCILED_LOCAL_WHITESPACE_CHECKPOINT_NO_REMOTE_REPLAY',
    head_before=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),snapshots=snapshots,
    diagnosis='The exact upstream ViSQOL model has trailing spaces. Original model and receipts remain byte-identical; retain the model locally and commit its existing hash receipt, not a whitespace-normalized replacement.',
    original_model=dict(path=str(model),sha256=sha(model),bytes=model.stat().st_size),
    original_collector_verified=True,authorizations_exactly_once=True,watcher_restart_repeated=False,
    cache_created_receipt=dict(path=str(cache/'created.json'),sha256=sha(cache/'created.json')),
    downloads=0,new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
shutil.copyfile(__file__,dest/'reconcile_resume_2215.py')
subprocess.run(['git','restore','--staged','--',*staged],check=True)
paths=[p for p in staged if p not in [str(model),'docs/v21/STATE.md','docs/v21/HANDOFF_v21.md','docs/v20/PROGRESS.md']]
paths.extend(p for p in cache.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix in ['.json','.py','.jsonl'])
paths.extend([dest,root/'state-checkpoints/2026-11-10T221414.017032+0000/evidence.json'])
progress('RESULT 5e/resume reconciliation: exact-once authorizations and original collector hashes PASS; preserve upstream ViSQOL model locally unchanged and commit its hash receipt. Alternate cache creation succeeded and must not repeat. Evidence='+str(dest/'result.json'))
checkpoint('v21 reconcile pending local checkpoint and cache creation',
    'Verify the newly created private lquangnhtt cache, then bootstrap recipients; bind original disjoint sirvesta128 baseline owners and continue Phase R polling/collection.',paths)
print(json.dumps(dict(status=result['status'],staged_paths=len(staged),original_model_hash=sha(model))))
