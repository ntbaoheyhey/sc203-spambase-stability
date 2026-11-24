"""Finish the interrupted checkpoint without replaying any remote work."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import _checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
prepared = base / 'v22/blend-second-owner-binding-v1'
job = base / 'v20b/blend-dev-source-02-v22'
observed = base / 'v22/full-cache-live-observations/2026-11-11T151154.449879+0000'
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
assert not (job / 'submission-intent.json').exists()
assert read(prepared / 'receipt.json')['tests'] == 19
observation = read(observed / 'receipt.json')
assert observation['returncode'] == 0
docs = ['docs/v20/PROGRESS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md']
allowed = docs + [str(prepared) + '/', str(job) + '/', str(base / 'v21/state-checkpoints') + '/']
stamp = utc().replace(':', '')
dest = base / 'v22/second-owner-checkpoint-reconciliation' / stamp
backup = Path('.qa/v21/second-owner-index-backup') / stamp
dest.mkdir(parents=True, exist_ok=False)
backup.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/second-owner checkpoint reconciliation: authority=fix-1 and v22 5b/5e; '
         'duplicate check=original preparation and completed log observation receipts, no submission intent; '
         'account=none/GPU=0. Preserve staged blobs and pinned source bytes; finish local whitespace-rejected '
         'checkpoint without repeating preparation, tests, logs, metrics or remote jobs.')
records = []
guards = base / 'local-only/watch'
with (guards / 'v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (guards / 'git-publication.lock').open('a') as publication_lock:
        fcntl.flock(publication_lock, fcntl.LOCK_EX)
        staged = [p.decode() for p in subprocess.check_output(
            ['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
        assert staged and all(any(p == a or a.endswith('/') and p.startswith(a) for a in allowed)
                              for p in staged)
        for name in staged:
            data = subprocess.check_output(['git', 'show', ':' + name])
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            digest = hashlib.sha256(data).hexdigest()
            assert name in docs or digest == sha(name)
            records.append(dict(path=name, staged_sha256=digest, current_sha256=sha(name)))
        exempt = [prepared / 'package' / name for name in
                  ('blend_execution_bootstrap_v22.py', 'evaluate_control_multiple_degs_mass.py',
                   'extract_kl_ssim_mass.py')]
        # These exact files are already embedded, unchanged, in the immutable bundle.
        import ast
        import base64
        import zlib
        bundle = read(job / 'spec.json')
        assert sha(bundle['script']) == bundle['script_sha256']
        tree = ast.parse(Path(bundle['script']).read_text())
        encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
        payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
        for path in exempt:
            assert path.read_text() == payload['files'][path.name]
        attributes = prepared / 'package/.gitattributes'
        with attributes.open('x') as stream:
            stream.write('# Preserve three exact certified source snapshots, including upstream whitespace.\n')
            stream.write(''.join(p.name + ' -whitespace\n' for p in exempt))
        subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
    result = dict(utc=utc(), status='INTERRUPTED_LOCAL_CHECKPOINT_RECONCILED',
                  diagnosis='Three exact certified source copies retain upstream whitespace, rejected by diff-check. '
                            'A later read-only original-log observation also completed but could not checkpoint over that index.',
                  remedy='Preserve all staged blobs and source bytes; scope whitespace exemption to exactly three '
                         'snapshot files and checkpoint both existing operations without replay.',
                  original_preparation=dict(path=str(prepared / 'receipt.json'), sha256=sha(prepared / 'receipt.json')),
                  original_observation=dict(path=str(observed / 'receipt.json'), sha256=sha(observed / 'receipt.json')),
                  staged_blobs=records, whitespace_paths=[str(p) for p in exempt],
                  new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/local checkpoint reconciled: all 19-test preparation evidence, original live log '
             'and pinned bundle bytes retained; evidence=' + str(dest / 'receipt.json'))
    extra = [p for p in observed.iterdir() if p.is_file() and p.name != 'command.log']
    _checkpoint('v22 reconcile second Pareto owner checkpoint',
                'Poll original full-cache-r1-v22; verify second Pareto owner private access and submit it once; '
                'bind paired F0 only after the original full-cache audit passes and fresh quota is verified.',
                [*staged, attributes, dest, *extra, *observation['observations'],
                 base / 'v21/state-checkpoints/2026-11-11T151154.494038+0000/evidence.json'])
print(json.dumps(dict(status=result['status'], receipt=str(dest / 'receipt.json'))), flush=True)
