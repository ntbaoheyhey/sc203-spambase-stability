"""Preserve a raw prepared source and repair only its Git publication copy."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint, progress, sha, utc

base = Path('outputs/v16_20261108T162135Z')
root = base/'v22/blend-execution-preparation-v2'
raw = root/'package/blend_execution_bootstrap_v22.py'
dest = base/'v22/blend-signed-publication-repair-v1'
backup = Path('.qa/v21/blend-signed-publication-repair-v1')
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
assert not (base/'v20b/bootstrap-blend-signed-v22/submission-intent.json').exists()
dest.mkdir(exist_ok=False); backup.mkdir(exist_ok=False)
progress('PRE-STEP v22/local signed-blend publication repair: authority=fix-1; duplicate check=preparer exited, no new job/metric intent; account=none/GPU=0. Original archived bootstrap source contains an EOF blank line. Preserve raw source and staged blobs, commit an equivalent separately named publication copy, and resume the already-prepared bundle.')
allowed = ('docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md',
    'docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md',
    'src/sonic_panel/blend_frontier','tests/v22/test_blend_frontier',
    str(base/'v21/state-checkpoints/'),str(root)+'/',str(base/'v20b/bootstrap-blend-signed-v22/'))
pins = []
with (base/'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock,fcntl.LOCK_EX)
    with (base/'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        paths = [x.decode() for x in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if x]
        assert paths and all(x.startswith(allowed) for x in paths)
        for name in paths:
            body = subprocess.check_output(['git','show',':'+name])
            path = backup/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(body)
            pins.append(dict(path=name,sha256=hashlib.sha256(body).hexdigest()))
        subprocess.run(['git','restore','--staged','--',*paths],check=True)
publication = raw.with_name('blend_execution_bootstrap_v22.publication.py')
with publication.open('x') as stream:
    stream.write(raw.read_text().rstrip()+'\n')
subprocess.run(['python3','-m','py_compile',str(publication)],check=True)
record = dict(utc=utc(),status='LOCAL_PUBLICATION_REPAIRED',
    original=dict(path=str(raw),sha256=sha(raw),preserved_locally=True),
    publication=dict(path=str(publication),sha256=sha(publication)),staged_blobs=pins,
    remedy='Exact raw source remains in unchanged run.py payload and local file; separate equivalent whitespace-clean source published.',
    new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v22/local publication repaired; evidence='+str(dest/'receipt.json')+'; no scientific or remote replay.')
checkpoint('v22 preserve signed metric compatibility and endpoint seals',
    'Submit bootstrap-blend-signed-v22 once, then prepare original metadata cache and first blend owner; monitor original Phase R.',
    [x for x in paths if x != str(raw)]+[publication,dest])
print(json.dumps(dict(status=record['status'])),flush=True)
