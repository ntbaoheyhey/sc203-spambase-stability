"""Preserve pinned upstream bytes across a local whitespace publication check."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import progress, checkpoint, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
dest = base/'v22/blend-binding-checkpoint-repair-v1'
prepared = base/'v22/blend-first-binding-v2'
folder = base/'v20b/blend-dev-source-01-v22'
assert (not dest.exists() or not list(dest.iterdir())) and not (folder/'submission-intent.json').exists()
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
attributes = Path('.gitattributes')
assert subprocess.check_output(['git','show','HEAD:.gitattributes']) == attributes.read_bytes()
allowed = ['docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md',
    str(base/'v21/state-checkpoints')+'/', str(prepared)+'/', str(folder)+'/']
dest.mkdir(exist_ok=True)
backup = Path('.qa/v21/blend-binding-index-backup-v1')
backup.mkdir(exist_ok=True)
blobs = []
with (base/'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock,fcntl.LOCK_EX)
    with (base/'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(['git','diff','--cached','--name-only','-z']).split(b'\0') if p]
        assert staged and all(any(p == a or (a.endswith('/') and p.startswith(a)) for a in allowed) for p in staged)
        for name in staged:
            data = subprocess.check_output(['git','show',':'+name])
            target = backup/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
            assert hashlib.sha256(data).hexdigest() == sha(name)
            blobs.append(dict(path=name,sha256=sha(name)))
        subprocess.run(['git','restore','--staged','--',*staged],check=True)
exempt = [prepared/'package'/n for n in ('blend_execution_bootstrap_v22.py',
    'evaluate_control_multiple_degs_mass.py','extract_kl_ssim_mass.py')]
with attributes.open('a') as stream:
    stream.write('\n# Preserve original runtime-certified sources and upstream metric bytes.\n')
    for path in exempt:
        stream.write(str(path)+' -whitespace\n')
progress('PRE-STEP v22/local blend binding checkpoint repair: authority=fix-1; duplicate check=only the just-prepared unsubmitted bundle and its exact staged paths; account=none/GPU=0. Pinned upstream metric/bootstrap whitespace triggered diff-check. Preserve every original source byte and staged blob; scope whitespace attributes to three exact immutable snapshot paths, without changing numerical code or its hash.')
record = dict(utc=utc(),status='PRESERVED_PINNED_SOURCE_BYTES',
    original_staged=blobs,exact_whitespace_snapshot_paths=list(map(str,exempt)),
    source_modified=False,new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v22/blend binding local publication repaired; all original source hashes unchanged; evidence='+str(dest/'receipt.json'))
checkpoint('v22 bind first train-dev blend with certified binary metadata',
    'Verify the first blend owner private inputs then submit once; poll the original partition-21 train audio owner and prepare frozen EC/profile prerequisites.',
    [*staged,attributes,dest])
print(json.dumps(dict(status=record['status'],folder=str(folder))),flush=True)
