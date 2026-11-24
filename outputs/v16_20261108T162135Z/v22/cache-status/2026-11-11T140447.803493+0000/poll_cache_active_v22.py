"""One status-only checkpoint, serialized within each approved account."""
import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint,progress,reenter,read,utc

reenter()
base=Path('outputs/v16_20261108T162135Z/v20b')
dest=base.parent/'v22/cache-status'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
queues={}
before={}
for identity in sorted(base.glob('*/submission.json')):
    folder=identity.parent
    if not folder.name.startswith(('train-ec-','train-audio-','f0-cache-','blend-dev-')) or not read(identity).get('kernel_id'):
        continue
    status=read(folder/'latest-status.json').get('status') if (folder/'latest-status.json').exists() else None
    if status in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'):
        continue
    queues.setdefault(read(folder/'spec.json')['account'],[]).append(folder)
    before[str(folder)]=set((folder/'polls').iterdir()) if (folder/'polls').exists() else set()
progress('PRE-STEP v22/active cache status batch: authority=v22 section 5/5b/5e; duplicate check=original submitted identities, status-only, no metric or new job; accounts='+','.join(sorted(queues))+'; GPU=0. Serialized per account, preserving all running owners and collectors.')
helper='.qa/v21/scripts/bounded_observation_v22.py'
subprocess.run(['python3','-m','py_compile',helper],check=True)
env=dict(os.environ,KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
def observe(account,folders):
    rows=[]
    for folder in folders:
        if Path('STOP').exists():
            break
        result=subprocess.run(['.qa/v15-remote/bin/python',helper,'poll',str(folder),'--remote'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (dest/(folder.name+'.log')).write_text(result.stdout.replace(str(Path.home()),'<HOME>'))
        rows.append(dict(job=folder.name,account=account,returncode=result.returncode,observation=read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else None))
    return rows
rows=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,len(queues))) as pool:
    futures=[pool.submit(observe,a,fs) for a,fs in queues.items()]
    for future in concurrent.futures.as_completed(futures):
        rows.extend(future.result())
record=dict(utc=utc(),observations=rows,new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
paths=[dest]
for folders in queues.values():
    for folder in folders:
        paths.extend(sorted(set((folder/'polls').iterdir())-before[str(folder)]))
        if (folder/'latest-status.json').exists():
            paths.append(folder/'latest-status.json')
progress('RESULT v22/active cache status batch: '+json.dumps([(r['job'],r['observation']['status'] if r['observation'] else 'unknown') for r in rows])+'; evidence='+str(dest/'receipt.json'))
checkpoint('v22 observe active original cache owners','Finish original audio/EC collections and the diagnosed owner-bound I/O recovery; bind matched F0 only after full cache and budget verification.',paths)
print(json.dumps(record),flush=True)
