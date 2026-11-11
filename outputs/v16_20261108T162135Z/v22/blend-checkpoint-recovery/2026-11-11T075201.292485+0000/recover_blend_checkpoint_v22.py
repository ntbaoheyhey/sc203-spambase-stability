"""Reconcile a local whitespace rejection without rerunning completed work."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
stamp = utc().replace(':','')
dest = base/'v22/blend-checkpoint-recovery'/stamp
backup = Path('.qa/v21/blend-checkpoint-recovery')/stamp
raw = base/'v22/blend-execution-preparation-v1/package/blend_execution_bootstrap_v22.py'
operation = base/'v21/operations/bounded-observation-2026-11-11T075023.914501+0000'
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
assert read(operation/'result.json')['returncode'] == 0
assert not (base/'v20b/bootstrap-blend-execution-v22/submission-intent.json').exists()
for line in subprocess.check_output(['ps','-axo','pid,command'], text=True).splitlines():
    if ' -lc ' in line or 'recover_blend_checkpoint_v22.py' in line:
        continue
    assert not any(name in line for name in ('seal_blend_execution_v22.py','bounded_observation_v22.py','.qa/v20c_commit.py'))
dest.mkdir(parents=True,exist_ok=False); backup.mkdir(parents=True,exist_ok=False)
progress('PRE-STEP v22/recover local blend publication: authority=fix-1 local-tooling repair; duplicate check=finished preparer and observer, preserved stage index and original observation receipt; account=none/quota=0 GPU. An extra EOF blank line was rejected by diff-check. Preserve exact raw/packed source and staged blobs, publish a separately named whitespace-clean source copy, and include the already-completed poll without replay.')
allowed = ('docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md',
    'docs/v22/DFT_DESIGN.md','docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md',
    'src/sonic_panel/blend_frontier_execution.py','tests/v22/test_blend_frontier_execution.py',
    str(base/'v21/state-checkpoints/'),str(base/'v22/blend-execution-preparation-v1/'),
    str(base/'v20b/bootstrap-blend-execution-v22/'))
blobs = []
with (base/'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock,fcntl.LOCK_EX)
    with (base/'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if p]
        assert staged and all(p.startswith(allowed) for p in staged)
        for name in staged:
            data = subprocess.check_output(['git','show',':'+name])
            target = backup/name; target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(data)
            blobs.append(dict(path=name,staged_sha256=hashlib.sha256(data).hexdigest(),current_sha256=sha(name)))
        subprocess.run(['git','restore','--staged','--',*staged],check=True)
publication = raw.with_name('blend_execution_bootstrap_v22.publication.py')
with publication.open('x') as stream:
    stream.write(raw.read_text().rstrip()+'\n')
subprocess.run(['python3','-m','py_compile',str(publication)],check=True)
assert publication.read_text().rstrip() == raw.read_text().rstrip()
extras = [p for p in staged if p != str(raw)] + [str(publication)]
extras += [str(p) for p in operation.rglob('*') if p.is_file() and p.name != 'command.log']
folder = base/'v20b/extension-score-3-2'
extras += [str(folder/'latest-status.json'), str(folder/'polls/2026-11-11T075024.115887+0000'),
           str(base/'v21/state-checkpoints/2026-11-11T075046.900579+0000/evidence.json')]
record = dict(utc=utc(),status='LOCAL_BLEND_PUBLICATION_RECONCILED',
    diagnosis='Trailing empty line in a new bootstrap source triggered git diff --check. The following read-only poll completed but its commit inherited the staged index.',
    remedy='Preserve raw source and every staged blob; stage a separately named trailing-whitespace-normalized copy. Exact raw code remains encoded in the immutable unsubmitted run.py bundle. Reconcile the completed poll without repeating it.',
    original=dict(path=str(raw),sha256=sha(raw),preserved_locally=True),
    publication=dict(path=str(publication),sha256=sha(publication)),staged_files=blobs,
    completed_observation=dict(path=str(operation/'result.json'),sha256=sha(operation/'result.json')),
    new_jobs=0,scientific_metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/'recover_blend_checkpoint_v22.py')
progress('RESULT v22/local blend publication repaired: original code/index/observation preserved; evidence='+str(dest/'receipt.json')+'; no scientific work repeated.')
checkpoint('v22 checkpoint sealed blend execution and original poll',
    'Submit the original unsubmitted blend CPU bootstrap; monitor extension-score-3-1/2 and bind the original train-dev endpoint receipts.',
    list(dict.fromkeys(extras+[str(dest)])))
print(json.dumps(dict(status=record['status'],evidence=str(dest/'receipt.json'))),flush=True)
