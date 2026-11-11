"""Interrupt only the identified local read-only transfer; retain every byte."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

reenter()
folder = Path('outputs/v16_20261108T162135Z/v20b/blend-dev-source-01-v22')
assert not (folder/'metadata-collection.json').exists()
matches = []
for line in subprocess.check_output(['ps','-axo','pid,ppid,etime,command'], text=True).splitlines():
    if ' -lc ' in line or ' -c ' in line:
        continue
    if 'bounded_observation_v22.py collect-json '+str(folder)+' --remote' in line:
        matches.append(line)
assert len(matches) == 1, 'Original local transfer identity changed; do not signal'
pid = int(matches[0].split()[0])
assert pid not in (13589, 68504, 87862)
files = [p for p in (folder/'collected').rglob('*') if p.is_file()]
dest = folder.parent.parent/'v22/collector-yield'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
record = dict(utc=utc(), action='SIGINT_IDENTIFIED_LOCAL_METADATA_READ_ONLY_CHILD',
    process=matches[0].replace(str(Path.home()), '<HOME>'), files=[dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size) for p in files],
    diagnosis='Original blend audit imports 10675 sealed requests and creates 189; sequential collection spends the account lock on re-emitted input evidence, blocking required original I/O log read and audio receipts.',
    remote_job_action=False, files_deleted=0, files_rewritten=0, new_collector_started=False,
    preservation='Parent collection wrapper is left alive to record KeyboardInterrupt and release account lock; all downloaded and partial files remain; original collector 13589 is already reconciled and untouched.')
(dest/'intent.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('PRE-STEP v22/local collector transport yield: authority=fix-1 local tooling repair and v22 section 5e; duplicate check=one exact local read-only child, no metadata receipt, original remote blend COMPLETE; account=lquangnhtt, GPU=0. Operational deviation: SIGINT only this local transfer to preserve received files and release the blocked account lock. No remote cancel, resubmit, metric, or signal to collector 13589/watcher/caffeinate.')
os.kill(pid, signal.SIGINT)
(dest/'signal.json').write_text(json.dumps(dict(utc=utc(), pid=pid, signal='SIGINT', sent=True))+'\n')
checkpoint('v22 preserve and yield duplicate input metadata transfer', 'Wait for the original local collector to record its interrupted transfer; read I/O log and resume only missing result metadata using original input seals.', [dest])
print(json.dumps(dict(evidence=str(dest), pid=pid, preserved_files=len(files))), flush=True)
