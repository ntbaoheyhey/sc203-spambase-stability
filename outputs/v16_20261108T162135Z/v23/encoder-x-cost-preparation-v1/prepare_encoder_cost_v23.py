"""Bind one synthetic Kaggle cost profile; no local tensor execution."""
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
name='encoder-x-cost-v23'
dest=BASE.parent/'v23/encoder-x-cost-preparation-v1'
assert not dest.exists() and not (BASE/name).exists()
assert not any(name in r['ref'] for r in read(BASE/'kaggle-runs.json')['runs'])
original=BASE/'f0-eval-cpu-v22'
meta=read(pin(original/'spec.json')['path'])
assert pin(meta['script'])['sha256']==meta['script_sha256']
tree=ast.parse(Path(meta['script']).read_text())
encoded,=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='b64decode']
payload=json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec']==read(pin(original/'inputs.json')['path'])
certificate=pin(BASE/'encoder-x-check-v23/collected/encoder-x-bootstrap/result.json')
assert read(certificate['path'])['status']=='PASS_ENCODER_X_CONTRACTS'
progress('PRE-STEP v23/W.3 pinned encoder-X cost binding: authority=W.3/W.6/5e; duplicate check=absent cost owner/registry and original 13-test certificate; account=cementtttt/CPU/GPU=0. Prepare synthetic pinned-weight window/backward and full-length forward cost on Kaggle; no real audio, optimization, metric or local model call.')
dest.mkdir(parents=True)
files={}
for relative,body in payload['files'].items():
    path=dest/'package'/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(body)
    files[relative]=str(path)
module=pin('src/sonic_panel/fgd_encoder_x.py')
assert module['sha256']==read(certificate['path'])['source_hashes']['sonic_panel/fgd_encoder_x.py']
files['sonic_panel/fgd_encoder_x.py']=module['path']
worker=dest/'encoder_x_cost_worker_v23.py'
shutil.copyfile('.qa/v21/scripts/encoder_x_cost_worker_v23.py',worker)
files[worker.name]=str(worker)
files[certificate['path']]=certificate['path']
spec=copy.deepcopy(payload['spec'])
spec['account']='cementtttt'
spec['offline_bootstrap']['account']='cementtttt'
spec['source_hashes']={relative:sha(path) for relative,path in files.items()}
spec['encoder_certificate']=certificate
spec['worker_deadline_seconds']=6600
entry='import time\nstarted=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom encoder_x_cost_worker_v23 import main\nmain(bundle["spec"],started)'
folder=pack(name,spec['account'],files,entry,spec,timeout=7200,datasets=meta['datasets'])
record=dict(utc=utc(),documents=docs,status='PREPARED_ENCODER_X_CPU_COST',folder=str(folder),original_profile=pin(original/'collected/f0-eval-cpu-profile/result.json'),encoder_certificate=certificate,source_hashes=spec['source_hashes'],metric_calls=0,gpu_hours=0,local_tensor_calls=0,real_audio=False,private_input_verification_required=True)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/W.3 cost binding prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare pinned encoder-X cost profile','Verify cementtttt private dataset access and an available CPU slot, then submit this unique cost profile once. Prioritize F0 rendering/scoring; F1/F2 remain gated.',[dest/'receipt.json',dest/Path(__file__).name,worker,folder])
print(json.dumps(dict(status=record['status'],folder=str(folder))),flush=True)
