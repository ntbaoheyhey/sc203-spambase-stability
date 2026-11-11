"""Move an unsubmitted scorer to a free authorized account, preserving its bundle."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0]=['scripts/v21','scripts/v20']
from phase_r_step import checkpoint,progress,read,reenter,sha,utc
from pack_job import BASE,pack

def pin(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(),path
    return dict(path=str(path),sha256=sha(path))

docs=reenter()
original=BASE/'fgd-f0-score-01-v23'
assert not (original/'submission-intent.json').exists() and not (original/'submission.json').exists()
meta=read(pin(original/'spec.json')['path'])
assert not any(r['ref']==meta['ref'] for r in read(BASE/'kaggle-runs.json')['runs'])
assert pin(meta['script'])['sha256']==meta['script_sha256']
tree=ast.parse(Path(meta['script']).read_text())
encoded,=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='b64decode']
payload=json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec']==read(pin(original/'inputs.json')['path'])
name='fgd-f0-score-01-dist-v23'
dest=BASE.parent/'v23/fgd-score01-distribution-v1'
assert not dest.exists() and not (BASE/name).exists()
progress('PRE-STEP v23/F0 unsubmitted scorer distribution: authority=W.6/5e; duplicate check=original never submitted, no intent or registry identity, same unique render/score requests; account=vientaifjs/CPU/GPU=0. Preserve original bundle and change only execution account to avoid the occupied lquangnhtt slots. Verify all private inputs before a sole new submission.')
dest.mkdir(parents=True)
files={}
for relative,body in payload['files'].items():
    target=dest/'package'/relative
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(body)
    files[relative]=str(target)
spec=copy.deepcopy(payload['spec'])
spec['account']='vientaifjs'
spec['offline_bootstrap']['account']='vientaifjs'
check=copy.deepcopy(spec)
check['account']=payload['spec']['account']
check['offline_bootstrap']['account']=payload['spec']['offline_bootstrap']['account']
assert check==payload['spec']
entry='import time\nsession_started=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom f0_final_score_worker_v23 import main\nmain(bundle["spec"],session_started)'
folder=pack(name,spec['account'],files,entry,spec,timeout=meta['timeout_s'],datasets=meta['datasets'],kernels=meta['kernels'])
record=dict(utc=utc(),documents=docs,status='PREPARED_UNIQUE_SCORE_OWNER_ACCOUNT_ONLY',arm='FGD',partition_index=1,folder=str(folder),supersedes_unsubmitted=dict(spec=pin(original/'spec.json'),inputs=pin(original/'inputs.json')),changed_fields=['account','offline_bootstrap.account'],scientific_changes=0,source_hashes=spec['source_hashes'],metric_source_hashes=spec['metric_source_hashes'],new_jobs=0,metric_calls=0,gpu_hours=0,private_access_pending=True)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/F0 scorer account-only distribution; preserve original unused owner, do not submit it; evidence='+str(dest/'receipt.json'))
checkpoint('v23 distribute unique first FGD scorer','Verify all original private inputs from vientaifjs, then submit fgd-f0-score-01-dist-v23 once if a CPU slot is available. Never submit the superseded unused scorer; retain full-support gate and all seals.',[dest/'receipt.json',dest/Path(__file__).name,folder])
print(json.dumps(dict(status=record['status'],folder=str(folder))),flush=True)
