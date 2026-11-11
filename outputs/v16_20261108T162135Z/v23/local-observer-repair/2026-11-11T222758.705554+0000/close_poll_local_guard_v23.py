"""Retain a completed observation wave after a local missing-directory guard."""
import json
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
original = base/'v23/final-f0-polls/2026-11-11T222612.886058+0000'
assert original.is_dir() and not (original/'receipt.json').exists()
dest = base/'v23/local-observer-repair'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/local observer repair: authority=5b/fix-1/W.6; duplicate check=original poll logs and exited local observers; account=none/GPU=0. Preserve all completed polls. The account mutex refused an overlapping read, then the observer assumed a polls directory existed. No kernel or scientific job failed. Future account operations are sequential.')
source = Path('.qa/v21/scripts/poll_final_f0_wave_v23.py')
shutil.copyfile(source, dest/'original-poll-helper.py')
old = 'paths+=sorted(set((folder/\'polls\').iterdir())-before)'
new = 'paths+=sorted(set((folder/\'polls\').iterdir())-before) if (folder/\'polls\').exists() else []'
body = source.read_text()
assert body.count(old) == 1
source.write_text(body.replace(old, new))
compile(source.read_text(), str(source), 'exec')
shutil.copyfile(source, dest/'repaired-poll-helper.py')
rows, paths = [], [dest, original]
for log in sorted(original.glob('*.redacted.log')):
    folder = base/'v20b'/log.name.removesuffix('.redacted.log')
    latest = folder/'latest-status.json'
    observations = sorted((folder/'polls').glob('*')) if (folder/'polls').exists() else []
    rows.append(dict(folder=str(folder), log=dict(path=str(log),sha256=sha(log)),
                     last_saved_status=read(latest) if latest.exists() else None,
                     observations_present=bool(observations)))
    if latest.exists(): paths.append(latest)
    paths.extend(observations)
record = dict(utc=utc(), documents=documents, original_wave=str(original), rows=rows,
              remedy='Guard absent local polls directory and serialize account reads; preserve failed local observations.',
              remote_jobs=0, metric_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/local observer repaired without remote replay; evidence='+str(dest/'receipt.json'))
checkpoint('v23 preserve original F0 observations after local lock',
           'Verify the original FGD score inputs serially, then first-submit its unique CPU scorer if access passes. Continue original render collections; F1/F2 remain gated.', paths)
print(json.dumps(dict(status='LOCAL_OBSERVER_RECONCILED', receipt=str(dest/'receipt.json'))),flush=True)
