"""Preserve raw synthetic test evidence and commit a separate redacted copy."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint,progress,sha,utc

root=Path('outputs/v16_20261108T162135Z/v21')
dest=root/'fgd-integration-bootstrap-publication-repair-v1'
dest.mkdir(exist_ok=False)
raw=root/'fgd-integration-bootstrap-preparation-v1/local-tests.log'
redacted=raw.with_name('local-tests.redacted.log')
assert not redacted.exists()
redacted.write_text(raw.read_text().replace(str(Path.home()),'<HOME>'))
saved=Path('.qa/v21/integration-publication-snapshot-v1')
saved.mkdir(exist_ok=False)
with Path('outputs/v16_20261108T162135Z/local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock,fcntl.LOCK_EX)
    with Path('outputs/v16_20261108T162135Z/local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        staged=subprocess.check_output(['git','diff','--cached','--name-only','-z']).decode().split('\0')
        staged=[p for p in staged if p]
        allowed=['docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md',
                 str(root/'fgd-integration-bootstrap-preparation-v1')+'/',str(root/'state-checkpoints')+'/',
                 'outputs/v16_20261108T162135Z/v20b/bootstrap-f0-integration/']
        assert staged and all(any(p==a or p.startswith(a) for a in allowed) for p in staged)
        snapshots=[]
        for path in staged:
            data=subprocess.check_output(['git','show',':'+path])
            target=saved/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
            snapshots.append(dict(path=path,staged_sha256=hashlib.sha256(data).hexdigest()))
        subprocess.run(['git','restore','--staged','--',*staged],check=True)
record=dict(utc=utc(),status='LOCAL_PUBLICATION_REPAIRED_NO_REMOTE_REPLAY',
    diagnosis='Passing synthetic suite emitted an absolute local package path in a warning. Commit helper correctly refused raw test log; original bytes and staged snapshots retained locally.',
    raw_log_sha256=sha(raw),redacted_log_sha256=sha(redacted),snapshots=snapshots,
    synthetic_tests=98,remote_jobs_started=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT fix-1/local bootstrap publication repair: 98 synthetic tests PASS; absolute-path warning kept in original local log, distinct redacted copy committed; staged snapshots preserved, zero remote replay. Evidence='+str(dest/'receipt.json'))
paths=[p for p in staged if p not in [str(raw),'docs/v20/PROGRESS.md','docs/v21/STATE.md','docs/v21/HANDOFF_v21.md']]
checkpoint('v21 preserve synthetic test evidence and repair local publication',
    'Submit the single prepared F0 integration CPU bootstrap; resume remaining original status polls and collect baseline dev4 before other aajayagh operations.',paths+[redacted,dest])
