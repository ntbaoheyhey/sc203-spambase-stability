"""Local observer repair: preserve rejected receipts and never poll an empty ref."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint,progress,reenter,sha,utc

reenter()
progress('PRE-STEP 5e/local observer repair: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=diagnosed rejected-no-job receipt and original submission preserved; account=none/GPU=0. Skip only proven nonexistent identities during status/collection; retain all running jobs and sealed bytes.')
dest=Path('outputs/v16_20261108T162135Z/v21/rejected-owner-observer-repair')/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
target=Path('scripts/v20/kaggle_job.py')
original=target.read_text()
shutil.copyfile(target,dest/'kaggle_job.before.py')
needle="    saved=json.loads((folder/'submission.json').read_text())\n    spec=dict(spec,ref=saved['ref'].removeprefix('/code/'))"
replacement="""    saved=json.loads((folder/'submission.json').read_text())
    rejected_path=folder/'rejected-no-job.json'
    if rejected_path.exists():
        rejection=json.loads(rejected_path.read_text())
        assert rejection['status']=='REJECTED_NO_JOB'
        assert not saved['ref'] and saved['kernel_id']==0 and saved['version']==0
        assert artifact(folder/'submission.json')==rejection['original_submission']
        assert rejection['ref']==spec['ref']
        print(json.dumps(dict(utc=now(),ref=spec['ref'],status='REJECTED_NO_JOB',remote_calls=0)),flush=True)
        return
    spec=dict(spec,ref=saved['ref'].removeprefix('/code/'))"""
assert original.count(needle)==1
updated=original.replace(needle,replacement)
needle="                identity = json.loads((peer/'submission.json').read_text())['ref'].removeprefix('/code/')"
replacement="""                if (peer/'rejected-no-job.json').exists():
                    rejection=json.loads((peer/'rejected-no-job.json').read_text())
                    assert rejection['status']=='REJECTED_NO_JOB'
                    assert artifact(peer/'submission.json')==rejection['original_submission']
                    continue
                identity = json.loads((peer/'submission.json').read_text())['ref'].removeprefix('/code/')"""
assert updated.count(needle)==1
target.write_text(updated.replace(needle,replacement))
state=Path('scripts/v21/state_checkpoint.py')
original=state.read_text()
shutil.copyfile(state,dest/'state_checkpoint.before.py')
needle="        receipt = folder / 'metadata-collection.json'"
replacement="""        if (folder/'rejected-no-job.json').exists():
            rejected=read(folder/'rejected-no-job.json')
            assert rejected['status']=='REJECTED_NO_JOB'
            assert sha(files['submission.json'])==rejected['original_submission']['sha256']
            assert not saved['ref'] and not saved['kernel_id']
            saved=dict(ref=spec['ref'],kernel_id='UNASSIGNED')
            status=dict(status='REJECTED_NO_JOB',utc=rejected['utc'])
        receipt = folder / 'metadata-collection.json'"""
assert original.count(needle)==1
updated=original.replace(needle,replacement)
needle="    pending = [j for j in jobs if j['collection'] is None or j['status'] not in ('COMPLETE','ERROR','CANCELLED','REJECTED_NO_JOB')]"
replacement="    pending = [j for j in jobs if j['status'] != 'REJECTED_NO_JOB' and (j['collection'] is None or j['status'] not in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'))]"
assert updated.count(needle)==1
state.write_text(updated.replace(needle,replacement))
subprocess.run(['python3','-m','py_compile',str(target),str(state)],check=True)
run=subprocess.run(['.qa/v15-remote/bin/python','scripts/v20/kaggle_job.py','poll','outputs/v16_20261108T162135Z/v20b/extension-render-1'],capture_output=True,text=True)
assert run.returncode==0 and json.loads(run.stdout)['remote_calls']==0
record=dict(utc=utc(),status='PASS_NO_REMOTE_REQUEST_FOR_REJECTED_OWNER',source={str(p):sha(p) for p in [target,state]},new_jobs=0,metric_calls=0,gpu_hours=0,probe=json.loads(run.stdout))
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT 5e/local observer repair: proven rejected identity omitted from remote polling and collection-peer refresh; receipt-backed state labels UNASSIGNED. Zero remote calls verified; evidence='+str(dest/'receipt.json'))
checkpoint('v21 skip proven rejected identities in read-only observers','Continue unique extension owners and original baseline collection; never duplicate or resubmit an existing remote job.',[dest,target,state])
print(json.dumps(record),flush=True)
