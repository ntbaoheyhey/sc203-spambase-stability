"""Preserve immutable source snapshots and finish a whitespace-rejected checkpoint."""
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import _checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
prepared = base / 'v22/blend-dev-source-03-v22-binding-v1'
job = base / 'v20b/blend-dev-source-03-v22'
observed = base / 'v21/operations/2026-11-11T173334.048127+0000'
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
assert not (job / 'submission-intent.json').exists()
assert read(prepared / 'receipt.json')['tests'] == 20
assert read(observed / 'result.json')['returncode'] == 0
docs = ['docs/v20/PROGRESS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md']
allowed = docs + [str(prepared) + '/', str(job) + '/', str(base / 'v21/state-checkpoints') + '/']
dest = base / 'v22/third-owner-checkpoint-reconciliation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/local checkpoint repair: authority=fix-1 and 5b/5e; duplicate check=completed third-owner '
         '20-test preparation and original CPU poll receipts, no third-owner submit; account=none/GPU=0. '
         'Three byte-identical upstream snapshots retain whitespace. Preserve every staged blob and original '
         'bundle; apply the established path-specific snapshot whitespace attributes, without replaying work.')
guards = base / 'local-only/watch'
with (guards / 'v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (guards / 'git-publication.lock').open('a') as pub:
        fcntl.flock(pub, fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(
            ['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
        assert staged and all(any(p == a or a.endswith('/') and p.startswith(a) for a in allowed) for p in staged)
        backup = Path('.qa/v21/third-owner-staged-' + utc().replace(':', '') + '.patch')
        backup.write_bytes(subprocess.check_output(['git', 'diff', '--cached', '--binary']))
        attrs = prepared / 'package/.gitattributes'
        names = ['blend_execution_bootstrap_v22.py', 'evaluate_control_multiple_degs_mass.py', 'extract_kl_ssim_mass.py']
        original = base / 'v22/blend-second-owner-binding-v1/package'
        for name in names:
            assert (prepared / 'package' / name).read_bytes() == (original / name).read_bytes()
        with attrs.open('x') as stream:
            stream.write('# Preserve exact certified upstream snapshots without changing their bytes.\n')
            stream.write(''.join(name + ' -whitespace\n' for name in names))
        subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
    record = dict(utc=utc(), status='RECONCILED_LOCAL_CHECKPOINT_WITHOUT_REPLAY',
        original_preparation=dict(path=str(prepared / 'receipt.json'), sha256=sha(prepared / 'receipt.json')),
        original_poll=dict(path=str(observed / 'result.json'), sha256=sha(observed / 'result.json')),
        staged_paths=staged, staged_backup_sha256=sha(backup),
        unchanged_upstream={name: sha(prepared / 'package' / name) for name in names},
        new_jobs=0, metric_calls=0, gpu_hours=0, remote_failures=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/checkpoint repair: original preparation, CPU poll, source hashes and staged patch retained; '
             'evidence=' + str(dest / 'receipt.json'))
    poll_folder = base / 'v20b/f0-eval-check-v22'
    _checkpoint('v22 retain exact third Pareto owner and CPU poll evidence',
        'Verify third Pareto owner private access and submit once; collect original F0 transport certificate '
        'if complete, and continue matched pilots plus native-owner evaluation bindings.',
        [*staged, attrs, dest, observed, poll_folder / 'polls', poll_folder / 'latest-status.json'])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
