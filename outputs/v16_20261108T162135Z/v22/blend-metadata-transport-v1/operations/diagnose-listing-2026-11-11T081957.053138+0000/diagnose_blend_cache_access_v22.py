"""Diagnose a new private dataset readback via independent read-only listings."""
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

ROOT = Path('outputs/v16_20261108T162135Z/v22/blend-metadata-transport-v1')
reenter()
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
from remote_v20c import Session
from common import redact
manifest = read(ROOT/'manifest.json')
ref,account = manifest['dataset'],manifest['owner']
prior = ROOT/'operations/verify-2026-11-11T081826.123813+0000/result.json'
assert read(prior)['status']=='PARKED_DIAGNOSE_NO_RETRY' and read(prior)['message']=='403'
assert (ROOT/'created.json').is_file() and not (ROOT/'verified.json').exists()
progress('PRE-STEP v22/private metadata GetDataset diagnosis: authority=v22 5e private asset alternatives; duplicate check=one successful original CreateDataset and one owner GetDataset 403, preserved intents, no repeated upload or scoring; account='+account+'/GPU=0. Inspect own ListDatasets and ListDatasetFiles only; no permission write or new resource.')
dest=ROOT/'operations'/('diagnose-listing-'+utc().replace(':',''));dest.mkdir(parents=True)
record=dict(utc=utc(),dataset=ref,account=account,prior=dict(path=str(prior),sha256=sha(prior)),metric_calls=0,new_jobs=0,gpu_hours=0)
session=None
try:
    session=Session(account,dest/'transport',{'ListDatasets','ListDatasetFiles'},read_only_account_lock=True)
    found=[]
    for page in range(1,101):
        rows=session.api.dataset_list(mine=True,search='sc203-v22-original-dev-metadata',page=page)
        for row in rows:
            identity=row.ref.removeprefix('/datasets/')
            if identity==ref:
                found.append(dict(ref=identity,id=getattr(row,'id',None),private=row.is_private,version=row.current_version_number,title=getattr(row,'title',None)))
        if not rows:break
    else:raise ValueError('Incomplete own-dataset inventory')
    record['matches']=found
    assert len(found)==1 and found[0]['private'] and found[0]['version']==1
    listing=session.api.dataset_list_files(ref,page_size=100)
    record['listed_files']={f.name:f.total_bytes for f in listing.dataset_files}
    record['more_files']=bool(listing.next_page_token)
    assert not listing.next_page_token and record['listed_files']=={p['name']:p['bytes'] for p in manifest['files']}
    record['status']='OWNER_PRIVATE_EXACT_FILES_LISTED_GETDATASET_UNAVAILABLE'
except Exception as exc:
    record.update(status='PARKED_READBACK_DIAGNOSED',error_type=type(exc).__name__,message=redact(str(exc)))
finally:
    if session:session.close()
(dest/'result.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — new private metadata readback diagnosis\n\n- Item: '+record['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`; original CreateDataset returned success, original owner GetDataset returned 403.\n- Attempts: one creation, one direct readback, one independent own-dataset/list-files diagnosis; no duplicate upload, metric or permission write.\n- Next alternative: use verified listing identity for owner IAM readback if available; otherwise keep the original private resource parked and use a proven owner-local transport.\n- User decision: none for currently authorized read-only/private alternatives.\n')
progress('RESULT v22/private metadata diagnosis: '+record['status']+'; evidence='+str(dest/'result.json'))
checkpoint('v22 diagnose original private metadata readback',
    'Use diagnosed original dataset identity and exact file listing before any grant; keep original Phase R running and prepare the unique blend owner.',[dest,'docs/v21/BLOCKED.md'])
print(json.dumps(record),flush=True)
