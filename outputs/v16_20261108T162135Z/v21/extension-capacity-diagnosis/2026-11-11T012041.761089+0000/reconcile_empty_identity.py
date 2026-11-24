"""Diagnose an explicit session-limit rejection with no created kernel."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint,progress,read,reenter,sha,utc
from remote_v20c import Session
from common import artifact

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('folder',type=Path)
args = p.parse_args()
reenter()
folder = args.folder
base = Path('outputs/v16_20261108T162135Z/v20b')
assert folder.parent == base and folder.name.startswith('extension-')
assert not (folder/'rejected-no-job.json').exists()
spec,identity = read(folder/'spec.json'),read(folder/'submission.json')
assert identity['ref'] == '' and identity['kernel_id'] == identity['version'] == 0
assert identity['error'] in ['Maximum batch CPU session count of 5 reached.','Maximum batch GPU session count of 2 reached.']
progress('PRE-STEP R/rejected extension identity '+folder.name+': authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=explicit session-limit rejection and zero kernel identity, complete owner listing required before an alternative; account='+spec['account']+', read-only/GPU=0. Preserve original request and all evidence.')
dest = base.parent/'v21/extension-capacity-diagnosis'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
session = Session(spec['account'],dest/'transport',{'ListKernels'},read_only_account_lock=True)
try:
    seen = []
    for page in range(1,101):
        session.operation = 'v21_reconcile_rejected_extension_no_job'
        items = session.api.kernels_list(mine=True,page=page,page_size=100)
        seen.extend(dict(ref=x.ref,title=x.title) for x in items if 'sc203' in x.ref.lower())
        if len(items)<100: break
    else: raise AssertionError('Incomplete owner listing')
    assert not any(x['ref'].removeprefix('/code/') == spec['ref'] or x['title'] == spec['title'] for x in seen)
finally:
    session.close()
calls = [read(p) for p in (folder/'submission-transport').glob('http-*.json')]
calls = [r for r in calls if r['endpoint'].endswith('SaveKernel')]
assert len(calls) == 1
record = dict(utc=utc(),status='REJECTED_NO_JOB',account=spec['account'],ref=spec['ref'],
    original_submission=artifact(folder/'submission.json'),original_result=artifact(folder/'submission-result.json'),
    diagnosis=identity['error'],complete_listing_pages=page,sc203_kernels=seen,original_save_calls=1,
    new_jobs=0,metric_calls=0,gpu_hours=0,
    next='Preserve refused owner; a separately committed equivalent bundle may run on another allowed account after bootstrap/private input and session checks. Never resubmit a created job.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
(folder/'rejected-no-job.json').write_text(json.dumps(record,indent=2)+'\n')
(folder/'latest-status.json').write_text(json.dumps(dict(utc=utc(),ref=spec['ref'],status='REJECTED_NO_JOB',evidence=str(dest/'receipt.json')))+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — rejected extension owner reconciled\n\n'
        '- Item: '+folder.name+'; '+identity['error']+'\n- Evidence: `'+str(dest/'receipt.json')+'`; zero ID/version and complete owner listing confirm no job.\n'
        '- Attempts: one original SaveKernel, no retry or metric.\n'
        '- Next alternative: equivalent immutable bundle on another verified allowed account; retain original request and all reservations.\n'
        '- User decision: none for approved alternatives; no scientific gate or integrity waiver.\n')
progress('RESULT R/rejected extension identity '+folder.name+': REJECTED_NO_JOB, original bytes retained; evidence='+str(dest/'receipt.json'))
checkpoint('v21 reconcile refused '+folder.name,record['next'],[dest,folder/'rejected-no-job.json',folder/'latest-status.json','docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'],receipt=str(dest/'receipt.json'))),flush=True)
