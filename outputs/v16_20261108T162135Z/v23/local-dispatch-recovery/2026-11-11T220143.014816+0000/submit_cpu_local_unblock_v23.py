"""Wait for the existing controller lock before one first remote CPU request."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = Path(sys.argv[1])
assert folder.parent == base/'v20b'
spec = read(folder/'spec.json')
assert spec['account'] in {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
assert not spec['gpu'] and not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
assert not list((folder/'submission-transport').glob('http-*.json'))
assert not list((folder/'submission-transport').glob('identity.json'))
assert not any(r['ref']==spec['ref'] for r in read(base/'v20b/kaggle-runs.json')['runs'])
priors = sorted(folder.glob('submission-result*.json'))
assert priors
for path in [folder/'spec.json',folder/'inputs.json',folder/'run.py',*priors]:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), path
for path in priors:
    value = read(path)
    assert value['error_type']=='BlockingIOError' and value['http_status'] is None
if spec['kernels'] or spec['datasets']:
    plan = base/'v23/f0-recipient-render-binding-v1/receipt.json'
    assert subprocess.check_output(['git','show','HEAD:'+str(plan)]) == plan.read_bytes()
    item, = [r for r in read(plan)['jobs'] if r['folder']==str(folder)]
    assert item['account']==spec['account']
    for name in ('bootstrap','recipient'):
        if name in item:
            assert sha(item[name]['path'])==item[name]['sha256']
else:
    assert folder.name=='f0-score-audit-check-v23'
dest=base/'v23/local-dispatch-recovery'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
result_path=folder/('submission-result-local-unblock-'+str(len(priors))+'.json')
assert not result_path.exists()
progress('PRE-STEP v23/first CPU request after local lock: authority=fix-1/W.6; duplicate check=all original failures are local-only with no HTTP/intent/identity; account='+spec['account']+'/GPU=0; wait for existing global controller mutex, then one remote call only.')
os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
import kaggle_job,remote,common
original_put,original_registry,original_mutex=kaggle_job.put,kaggle_job.registry,remote.mutex
def put(path,value):
    original_put(result_path if Path(path)==folder/'submission-result.json' else path,value)
def registry(value):
    original_registry(dict(value,run_id=folder.name+'-local-unblock-'+str(len(priors)),
                           evidence=dict(path=str(result_path),sha256=sha(result_path))))
def mutex(kind='cpu-worker'):
    if kind!='remote-controller':
        return original_mutex(kind)
    stream=(common.OUT/('.'+kind+'.lock')).open('a')
    started=time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
            return stream
        except BlockingIOError:
            if time.monotonic()-started>=45:
                stream.close()
                raise
            time.sleep(0.25)
kaggle_job.put,kaggle_job.registry,remote.mutex=put,registry,mutex
try:
    kaggle_job.submit(folder,spec)
finally:
    kaggle_job.put,kaggle_job.registry,remote.mutex=original_put,original_registry,original_mutex
record=dict(utc=utc(),documents=docs,folder=str(folder),priors=[dict(path=str(p),sha256=sha(p)) for p in priors],
            result=dict(path=str(result_path),sha256=sha(result_path)),status=read(result_path)['status'],
            remote_retry=False,scientific_changes=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/first CPU request after local lock: '+record['status']+'; evidence='+str(dest/'receipt.json'))
checkpoint('v23 dispatch '+folder.name+' after serialized local lock',
           'Observe original jobs and collect terminal reports only; no repeated score or training and no F1/F2 before gates.',
           [folder,dest,base/'v20b/kaggle-runs.json','registry/v20-runs.jsonl'])
print(json.dumps(record),flush=True)
