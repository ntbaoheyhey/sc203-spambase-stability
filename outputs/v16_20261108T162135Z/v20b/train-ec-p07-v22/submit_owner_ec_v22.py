"""Bind owner-local EC inputs from their completed private collection evidence."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

def pin(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(),str(path)
    return dict(path=str(path),sha256=sha(path))

parser=argparse.ArgumentParser()
parser.add_argument('folder',type=Path)
args=parser.parse_args()
reenter()
base=Path('outputs/v16_20261108T162135Z/v20b')
folder=args.folder
assert folder.parent==base and folder.name=='train-ec-p07-v22'
spec=read(pin(folder/'spec.json')['path'])
inputs=read(pin(folder/'inputs.json')['path'])
assert not spec['gpu'] and spec['account']=='lquangnhtt'
assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
collection=inputs['original_collection']
pin(collection['path'])
assert sha(collection['path'])==collection['sha256']
audio=Path(collection['path']).parent
owner=read(pin(audio/'spec.json')['path'])
identity=pin(audio/'submission.json')
private=pin(audio/'submission-result.json')
assert owner['account']==spec['account']
assert read(private['path'])['status']=='SUBMITTED_VERIFIED_PRIVATE_CPU'
assert [read(identity['path'])['ref'].removeprefix('/code/')]==spec['kernels']
assert read(collection['path'])['status']=='COMPLETE'
assert all(sha(p['path'])==p['sha256'] for p in read(collection['path'])['files'])
boot=pin(audio/'collected/offline-bootstrap/result.json')
assert read(boot['path'])['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
prior=base/'train-ec-p21-r1-v22'
prior_inputs=read(pin(prior/'inputs.json')['path'])
assert spec['datasets']==read(pin(prior/'spec.json')['path'])['datasets']
for key in ('model_files','offline_bootstrap','gate_archive','gate_members'):
    assert inputs[key]==prior_inputs[key],key
assert not any(row['ref']==spec['ref'] for row in read(base/'kaggle-runs.json')['runs'])
progress('PRE-STEP v22/owner-local EC binding: authority=v22 F0, amendment-2 and original private-input reuse; duplicate check=absent p07 intent/ref, committed COMPLETE original audio collection/private submission and pinned bootstrap; account=lquangnhtt CPU/GPU=0. Reuse owner-private readback and identical successfully mounted model/evidence datasets; no new permission or repeated collection.')
binding=folder/'owner-access-binding.json'
with binding.open('x') as stream:
    json.dump(dict(utc=utc(),status='VERIFIED_ORIGINAL_OWNER_PRIVATE_INPUTS',original_collection=collection,
        identity=identity,private_readback=private,bootstrap=boot,datasets=spec['datasets'],
        model_files=inputs['model_files'],new_permission_writes=0,metric_calls=0),stream,indent=2)
    stream.write('\n')
shutil.copyfile(__file__,folder/Path(__file__).name)
checkpoint('v22 bind original owner-private EC p07 inputs',
    'Submit the original p07 EC owner once; preserve original blend collector and defer other collections until the lquangnhtt read lock is free.',
    [binding,folder/Path(__file__).name])
helper='.qa/v21/scripts/phase_r_operation.py'
subprocess.run(['python3','-m','py_compile',helper],check=True)
subprocess.run(['python3',helper,'submit',str(folder),'--next',
    'Finish unique EC owners and full-cache preparation; preserve blend collector and read-lock serialization. Collect original native-mono/I/O results when available.'],check=True)
