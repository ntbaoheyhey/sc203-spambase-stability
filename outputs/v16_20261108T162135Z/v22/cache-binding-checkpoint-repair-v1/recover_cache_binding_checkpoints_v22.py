"""Repair only local publication of two unsubmitted immutable bindings."""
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
dest = base / 'v22/cache-binding-checkpoint-repair-v1'
prepared = base / 'v22/blend-sparse-bootstrap-binding-v1'
full = base / 'v22/full-cache-launch-binding-v1'
folders = [base / 'v20b' / n for n in ('blend-sparse-check-v22', 'full-train-cache-v22')]
assert not dest.exists() and all(not (p / 'submission-intent.json').exists() for p in folders)
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
attributes = Path('.gitattributes')
assert subprocess.check_output(['git', 'show', 'HEAD:.gitattributes']) == attributes.read_bytes()
docs = ['docs/v20/PROGRESS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md']
allowed = [*docs, str(base / 'v21/state-checkpoints') + '/', str(prepared) + '/', str(folders[0]) + '/']
dest.mkdir(exist_ok=False)
backup = Path('.qa/v21/cache-binding-index-backup-v1')
backup.mkdir(exist_ok=False)
blobs = []
with (base / 'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (base / 'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
        assert staged and all(any(p == a or (a.endswith('/') and p.startswith(a)) for a in allowed) for p in staged)
        for name in staged:
            data = subprocess.check_output(['git', 'show', ':' + name])
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            assert name in docs or digest == sha(name)
            blobs.append(dict(path=name, staged_sha256=digest, current_sha256=sha(name)))
        subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
exempt = [prepared / 'package' / n for n in ('blend_execution_bootstrap_v22.py',
    'evaluate_control_multiple_degs_mass.py', 'extract_kl_ssim_mass.py')]
with attributes.open('a') as stream:
    stream.write('\n# Preserve exact certified source bytes in sparse blend transport snapshot.\n')
    for path in exempt:
        stream.write(str(path) + ' -whitespace\n')
progress('PRE-STEP v22/local cache binding checkpoint repair: authority=fix-1; duplicate check=only two prepared unsubmitted jobs and captured staged blob hashes; account=none/GPU=0. Original pinned upstream whitespace triggered diff-check, then blocked the next local checkpoint. Preserve both bundles and staged bytes; allow original whitespace only for three exact immutable source snapshots. No remote recovery or scientific change.')
record = dict(utc=utc(), status='PRESERVED_IMMUTABLE_BINDINGS_LOCAL_CHECKPOINT_REPAIRED',
    staged_blobs=blobs, exact_whitespace_snapshot_paths=list(map(str, exempt)),
    prepared_receipts=[dict(path=str(p / 'receipt.json'), sha256=sha(p / 'receipt.json')) for p in (prepared, full)],
    source_modified=False, new_jobs=0, metric_calls=0, gpu_hours=0,
    next='Verify original full-cache recipient inputs, first-submit the CPU cache audit and sparse certification once, then derive matched F0 feasibility from complete-cache timing.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v22/cache binding local checkpoint repaired with both original bundles intact; evidence=' + str(dest / 'receipt.json'))
state_evidence = base / 'v21/state-checkpoints/2026-11-11T142802.111509+0000/evidence.json'
assert state_evidence.exists()
checkpoint('v22 preserve and commit original cache audit bindings', record['next'],
    [*staged, attributes, full, folders[1], state_evidence, dest])
print(json.dumps(dict(status=record['status'], folders=list(map(str, folders)))), flush=True)
