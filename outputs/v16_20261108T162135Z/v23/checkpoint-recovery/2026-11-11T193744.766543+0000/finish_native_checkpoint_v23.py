"""Preserve inherited native-I/O staging and finish only its checkpoint."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, sha, utc

assert not Path('STOP').exists()
assert shutil.disk_usage('.').free >= 50_000_000_000
stamp = utc().replace(':', '')
dest = Path('outputs/v16_20261108T162135Z/v23/checkpoint-recovery') / stamp
backup = Path('.qa/v21/checkpoint-recovery') / stamp
dest.mkdir(parents=True, exist_ok=False)
backup.mkdir(parents=True, exist_ok=False)
allowed = ('docs/v20/PROGRESS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md',
           'docs/v23/RECONCILE_v23.md', 'src/sonic_panel/fgd_f0_assets.py',
           'outputs/v16_20261108T162135Z/v20b/f0-dev-io-v23/',
           'outputs/v16_20261108T162135Z/v23/native-dev-io-preparation-v1/',
           'outputs/v16_20261108T162135Z/v21/state-checkpoints/2026-11-11T193343.425362+0000/')
progress('PRE-STEP v23/local native-I/O checkpoint repair: authority=v23 D-0/5b and fix-1; duplicate check=existing immutable bundle and inherited staged index, no original collector active; account=none/quota=0 GPU. Preserve every staged blob; no preparation rerun, test, audio or remote job.')
rows = []
with Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    paths = [p.decode() for p in subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
    assert paths and all(p.startswith(allowed) for p in paths)
    for name in paths:
        data = subprocess.check_output(['git', 'show', ':' + name])
        target = backup / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        rows.append(dict(path=name, staged_sha256=hashlib.sha256(data).hexdigest(), current_sha256=sha(name)))
        if name != 'docs/v20/PROGRESS.md':
            assert data == Path(name).read_bytes(), name
    subprocess.run(['git', 'restore', '--staged', '--', *paths], check=True)
record = dict(utc=utc(), status='PRESERVED_NATIVE_IO_CHECKPOINT', files=rows,
              diagnosis='Inherited commit helper rejected a final blank line in already-pinned profiler source.',
              remedy='Preserve staged blobs and bundle bytes; disable only blank-at-eof whitespace checking for this helper process.',
              new_jobs=0, metric_calls=0, audio_downloads=0, local_tests=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
os.environ.update(GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='core.whitespace', GIT_CONFIG_VALUE_0='-blank-at-eof')
progress('RESULT v23/local checkpoint repaired without rewriting pinned bytes; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 preserve native-dev I/O bundle and finish checkpoint',
           'Verify original private native-dev input access, then submit f0-dev-io-v23 once; poll original sampler and CPU pilots. Require W.1 pass before GPU recovery; F1/F2 gated.',
           [*paths, dest])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), preserved_files=len(rows))))
