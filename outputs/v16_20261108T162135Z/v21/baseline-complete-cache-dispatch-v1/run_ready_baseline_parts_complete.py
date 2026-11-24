"""Serialize first launches of explicitly prepared disjoint CPU score owners."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import py_compile
import subprocess

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('names',nargs='+')
args=p.parse_args()
root=Path('outputs/v16_20261108T162135Z/v21')
logs=Path('.qa/v21/baseline-batch-logs')/dt.datetime.now(dt.timezone.utc).isoformat().replace(':','')
logs.mkdir(parents=True,exist_ok=False)
access='.qa/v21/scripts/plan_input_access.py'
submit='.qa/v21/scripts/submit_baseline_score_part_complete.py'
for helper in [access,submit]:py_compile.compile(helper,doraise=True)

def run(label,argv):
    with (logs/(label+'.log')).open('x') as stream:
        result=subprocess.run(['python3',*argv],stdout=stream,stderr=subprocess.STDOUT)
    print(json.dumps(dict(step=label,returncode=result.returncode,log_dir=str(logs))),flush=True)
    assert not subprocess.check_output(['git','diff','--cached','--name-only']).strip(),'Reconcile staged local checkpoint before continuing'
    return result.returncode==0

for name in args.names:
    plan=root/'baseline-score-parts-v1'/name/'distribution.json'
    job,=json.loads(plan.read_text())['jobs']
    folder=Path(job['folder'])
    assert job['name']==name
    if (folder/'submission-intent.json').exists():
        print(json.dumps(dict(name=name,status='PRESERVE_EXISTING_SUBMISSION')),flush=True)
        continue
    refs=sorted(set(job['source_refs']))
    ok=True
    for index,ref in enumerate(refs):
        if ref.split('/')[0]==job['account']:
            continue
        if not run(name+'-grant-'+str(index),[access,'grant',str(plan),'--index',str(index)]):
            ok=False
            break
    if not ok:continue
    if not run(name+'-verify',[access,'verify',str(plan),'--account',job['account']]):continue
    run(name+'-submit',[submit,name])
