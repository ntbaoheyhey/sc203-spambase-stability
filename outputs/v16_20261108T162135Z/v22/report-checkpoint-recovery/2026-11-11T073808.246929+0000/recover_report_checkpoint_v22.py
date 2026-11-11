"""Preserve a rejected local checkpoint; redact its separate publication copy."""
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
stamp = utc().replace(':', '')
raw = base/'v22/combined-report-preparation-v1/receipt.json'
dest = base/'v22/report-checkpoint-recovery'/stamp
backup = Path('.qa/v21/report-checkpoint-recovery')/stamp
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
processes = subprocess.check_output(['ps','-axo','pid,ppid,etime,command'],text=True).splitlines()
for line in processes:
    if ' -lc ' in line or 'recover_report_checkpoint_v22.py' in line:
        continue
    assert not any(term in line for term in ('bounded_observation_v22.py','report_combined_phase_r_v22.py','v20c_commit.py')), 'Wait for the original operation to finish'
dest.mkdir(parents=True,exist_ok=False)
backup.mkdir(parents=True,exist_ok=False)
progress('PRE-STEP v22/recover report publication: authority=fix-1 local-tooling repair and v22 5b; duplicate check=original checkpoint/observer processes finished, staged task paths retained; account=none/quota=0 GPU. Original report-preparation receipt contains an absolute local helper path. Preserve raw bytes, stage a separate redacted copy, and reconcile the completed original poll without replay.')
rows = []
allowed = ('docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md',
           str(base/'v21/state-checkpoints/'),str(base/'v22/combined-report-preparation-v1/'))
with (base/'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock,fcntl.LOCK_EX)
    with (base/'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if p]
        assert staged and all(p.startswith(allowed) for p in staged)
        for name in staged:
            data = subprocess.check_output(['git','show',':'+name])
            target = backup/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
            rows.append(dict(path=name,staged_sha256=hashlib.sha256(data).hexdigest(),current_sha256=sha(name)))
        subprocess.run(['git','restore','--staged','--',*staged],check=True)
redacted = raw.with_name('receipt.redacted.json')
with redacted.open('x') as stream:
    stream.write(raw.read_text().replace(str(Path.home()),'<HOME>'))
extras = [p for p in staged if p != str(raw)] + [str(redacted)]
operations = []
for folder in (base/'v21/operations').glob('bounded-observation-2026-11-11T073*'):
    if (folder/'result.json').exists():
        record = read(folder/'result.json')
        if record['action'] == 'poll' and record['folder'].endswith('extension-score-3-1'):
            operations.append(dict(path=str(folder/'result.json'),sha256=sha(folder/'result.json')))
            extras.extend(str(p) for p in folder.iterdir() if p.is_file() and p.name != 'command.log')
            owner = Path(record['folder'])
            extras.append(str(owner/'latest-status.json'))
            extras.extend(str(p) for d in (owner/'polls').glob('2026-11-11T073*') for p in d.iterdir() if p.is_file())
for folder in (base/'v21/state-checkpoints').glob('2026-11-11T073*'):
    extras.extend(str(p) for p in folder.iterdir() if p.is_file())
receipt = dict(utc=utc(),status='LOCAL_PUBLICATION_RECONCILED_NO_SCIENTIFIC_REPLAY',
    diagnosis='Python resolves __file__ to an absolute path. The exact-path publication guard correctly rejected the preparation receipt. The following original read-only poll completed but its checkpoint encountered the inherited index.',
    remedy='All staged blobs and the raw receipt remain unchanged locally. A separately named redacted publication copy is hashed here. New v2 report preparation uses repository-relative implementation paths.',
    original=dict(path=str(raw),sha256=sha(raw),preserved_locally=True),
    redacted=dict(path=str(redacted),sha256=sha(redacted)),staged_files=rows,completed_observations=operations,
    new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copyfile(__file__,dest/'recover_report_checkpoint_v22.py')
progress('RESULT v22/local report checkpoint repaired: original evidence preserved, separate redacted copy and observed original poll reconciled; evidence='+str(dest/'receipt.json')+'. No remote resubmission, analysis or metric repeated.')
checkpoint('v22 reconcile report preparation publication',
    'Prepare the v2 report renderer with relative evidence paths; poll original extension-score-3-2 and collect only terminal owners. Continue fixed blend-comparison preparation.',
    list(dict.fromkeys(extras+[str(dest)])))
print(json.dumps(dict(status=receipt['status'],evidence=str(dest/'receipt.json'))),flush=True)
