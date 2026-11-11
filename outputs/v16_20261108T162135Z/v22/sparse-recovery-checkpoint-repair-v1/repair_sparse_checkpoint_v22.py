"""Preserve exact certified upstream bytes while repairing local publication."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, sha, utc

root = Path('outputs/v16_20261108T162135Z')
dest = root / 'v22/sparse-recovery-checkpoint-repair-v1'
prepared = root / 'v22/blend-sparse-bootstrap-recovery-v2'
job = root / 'v20b/blend-sparse-r1-v22'
assert not dest.exists() and not (job / 'submission-intent.json').exists()
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
docs = ['docs/v20/PROGRESS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', 'docs/v21/BLOCKED.md']
allowed = [*docs, str(root / 'v21/state-checkpoints') + '/', str(prepared) + '/', str(job) + '/']
backup = Path('.qa/v21/sparse-recovery-index-backup-v1')
assert not backup.exists()
backup.mkdir(parents=True)
dest.mkdir(parents=True)
rows = []
with (root / 'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (root / 'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
        assert staged and all(any(p == a or a.endswith('/') and p.startswith(a) for a in allowed) for p in staged)
        for name in staged:
            data = subprocess.check_output(['git', 'show', ':' + name])
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            assert name in docs or digest == sha(name)
            rows.append(dict(path=name, staged_sha256=digest, current_sha256=sha(name)))
        subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
attributes = Path('.gitattributes')
exempt = [prepared / 'package' / name for name in ('blend_execution_bootstrap_v22.py', 'evaluate_control_multiple_degs_mass.py', 'extract_kl_ssim_mass.py')]
with attributes.open('a') as stream:
    stream.write('\n# Preserve certified upstream bytes in the diagnosed sparse bootstrap recovery.\n')
    for path in exempt:
        stream.write(str(path) + ' -whitespace\n')
progress('PRE-STEP v22/local sparse recovery checkpoint repair: authority=fix-1; duplicate check=only prepared unsubmitted recovery and captured staged blob hashes; account=none/GPU=0. Exact upstream snapshots contain pre-existing whitespace. Preserve bytes and allow whitespace only for three exact snapshot paths; no remote recovery or metric.')
(dest / 'receipt.json').write_text(json.dumps(dict(utc=utc(), status='PRESERVED_CERTIFIED_BYTES_LOCAL_CHECKPOINT_REPAIRED', staged_blobs=rows, exact_whitespace_paths=list(map(str, exempt)), new_jobs=0, metric_calls=0, gpu_hours=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
paths = [*staged, attributes, dest]
diagnosis = root / 'v22/full-cache-submit-diagnosis-v1'
if (diagnosis / 'receipt.json').exists():
    paths.append(diagnosis)
progress('RESULT v22/local checkpoint repaired preserving all pinned source and staged bytes; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 preserve sparse recovery source checkpoint', 'Submit unique sparse runtime recovery; inspect full-cache rejection evidence and prepare a smaller original-owner transport only after proven absence.', paths)
print(json.dumps(dict(status='CHECKPOINT_REPAIRED', receipt=str(dest / 'receipt.json'))), flush=True)
