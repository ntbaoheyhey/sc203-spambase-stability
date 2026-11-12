"""One serialized metadata-only observation of active original F0 owners."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint,progress,read,reenter,sha,utc

documents=reenter()
base=Path('outputs/v16_20261108T162135Z')
dest=base/'v23/final-f0-polls'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
progress('PRE-STEP v23/F0 wave observation: authority=5b/5e/W.6; duplicate check=original registered identities and terminal status receipts; accounts=explicit approved SC203 owners, read-only/GPU=0. Serialize account reads and preserve all running/completed jobs; no submit, download or scientific call.')
env=dict(os.environ,KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
paths=[dest]
rows=[]
for registered in read(base/'v20b/kaggle-runs.json')['runs']:
    folder=Path(registered['folder'])
    if not (('-f0-render-' in folder.name or '-f0-score-' in folder.name) and folder.name.endswith('v23') or folder.name.startswith(('blend-dev-source-', 'blend-render-')) or '-f0-gate-' in folder.name):
        continue
    if not (folder/'submission.json').exists():
        continue
    old=read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
    if old.get('status') in {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'}:
        continue
    assert registered['account'] in {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
    assert not Path('STOP').exists()
    before=set((folder/'polls').iterdir()) if (folder/'polls').exists() else set()
    log=dest/(folder.name+'.redacted.log')
    r=subprocess.run(['.qa/v15-remote/bin/python','.qa/v21/scripts/bounded_observation_v22.py','poll',str(folder),'--remote'],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    log.write_text(r.stdout.replace(str(Path.home()),'<HOME>'))
    now=read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
    rows.append(dict(folder=str(folder),account=registered['account'],returncode=r.returncode,observation=now))
    paths+=sorted(set((folder/'polls').iterdir())-before) if (folder/'polls').exists() else []
    if (folder/'latest-status.json').exists():
        paths.append(folder/'latest-status.json')
    print(json.dumps(dict(job=folder.name,status=now.get('status'),returncode=r.returncode)),flush=True)
record=dict(utc=utc(),documents=documents,observations=rows,metric_calls=0,submissions=0,downloads=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/F0 wave observation: '+str(len(rows))+' original owners observed; evidence='+str(dest/'receipt.json'))
checkpoint('v23 observe active final F0 and Pareto owners','Collect only terminal original reports, repair local-only dispatch failures without resubmitting remote jobs, continue unique F0 scorers and paired rendering; F1/F2 stay gated.',paths)
print(json.dumps(dict(status='ORIGINAL_WAVE_OBSERVED',receipt=str(dest/'receipt.json'))),flush=True)
