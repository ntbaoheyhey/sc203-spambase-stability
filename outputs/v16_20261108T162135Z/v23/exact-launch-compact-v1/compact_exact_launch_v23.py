"""Reconcile rejected submission and prepare a small code-only certificate."""
import ast
import base64
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint,progress,read,reenter,sha,utc
from pack_job import BASE,pack

docs=reenter()
parent=BASE/'blend-plan-exact-launch-v23'
name='blend-plan-exact-small-v23'
dest=BASE.parent/'v23/exact-launch-compact-v1'
assert not dest.exists() and not (BASE/name).exists()
meta,original=read(parent/'spec.json'),read(parent/'inputs.json')
assert read(parent/'submission-result.json')['http_status']==400
assert not (parent/'submission.json').exists()
for path in [parent/'spec.json',parent/'inputs.json',Path(meta['script']),parent/'submission-result.json']:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes()
progress('PRE-STEP v23/exact-launch rejected request reconciliation: authority=W.6/5e/fix-1; duplicate check=original HTTP400, no returned identity, complete account inventory required before new preparation; account=lquangnhtt/read-only/GPU=0. Preserve failed request and two local preflight refusals; no resend. The 1 MB script limit is a hypothesis until server evidence; shrink unused historical payload only after proving absence.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
from remote_v20c import Session
session=Session(meta['account'],dest/'transport',{'ListKernels'},read_only_account_lock=True)
seen=[]
try:
    for page in range(1,101):
        items=session.api.kernels_list(mine=True,page=page,page_size=100)
        seen.extend(dict(ref=x.ref,title=x.title) for x in items)
        if len(items)<100:break
    else:raise RuntimeError('Incomplete owner inventory')
finally:session.close()
assert not any(r['ref'].removeprefix('/code/')==meta['ref'] for r in seen),'Created job found: preserve original'
assert any(r['ref'].removeprefix('/code/')==read(BASE/'blend-plan-mount-direct-r1-v23/spec.json')['ref'] for r in seen)
record=dict(utc=utc(),status='REJECTED_REQUEST_NO_CREATED_KERNEL_IN_COMPLETE_OWNER_LIST',documents=docs,
            original_folder=str(parent),original_ref=meta['ref'],pages=page,owner_count=len(seen),
            original_script_bytes=Path(meta['script']).stat().st_size,
            diagnosis='HTTP400 has no response body. Complete owner listing finds no created kernel. Script is over 1 MB; size is a likely cause, not a proven server explanation.',
            sc203_kernels=[r for r in seen if '/sc203-' in r['ref']],metric_calls=0,new_jobs=0,gpu_hours=0)
(parent/'rejected-no-job.json').write_text(json.dumps(record,indent=2)+'\n')
(parent/'latest-status.json').write_text(json.dumps(dict(utc=utc(),ref=meta['ref'],status='REJECTED_NO_JOB',evidence=str(parent/'rejected-no-job.json')))+'\n')
tree=ast.parse(Path(meta['script']).read_text())
encoded,=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='b64decode']
payload=json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec']==original
files={}
removed=[]
for target,body in payload['files'].items():
    if not target.endswith('.py') and target!='wheels-expected.json':
        removed.append(dict(path=target,bytes=len(body.encode())))
        continue
    path=dest/'package'/target;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
    files[target]=str(path)
spec=copy.deepcopy(original)
spec['all_source_hashes']={p:sha(source) for p,source in files.items()}
for field in ('source_hashes','orchestration_sources','pq_source_hashes','pq_execution_sources'):
    assert all(p in files and sha(files[p])==h for p,h in spec[field].items())
entry=Path(meta['script']).read_text().split('sys.path.insert(0,str(Path.cwd()))\n',1)[1]
folder=pack(name,meta['account'],files,entry,spec,timeout=meta['timeout_s'],datasets=meta['datasets'],kernels=meta['kernels'])
assert Path(read(folder/'spec.json')['script']).stat().st_size<1_000_000
record.update(prepared_folder=str(folder),removed_noncode=removed,retained_files=len(files),
              corrected_script_bytes=Path(read(folder/'spec.json')['script']).stat().st_size,
              test_and_runtime_code_unchanged=True)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
for log in ['submit-exact-launch-current-v23.log','submit-exact-launch-serialized-v23.log']:
    p=Path('.qa/v21/scripts')/log
    (dest/(log+'.redacted')).write_text(p.read_text().replace(str(Path.home()),'<HOME>'))
with Path('docs/v21/BLOCKED.md').open('a') as f:
    f.write('\n## '+record['utc']+' — exact-launch submission transport\n\nOriginal HTTP400 created no kernel in the complete owner listing. Its request remains unchanged. A separate code-only certificate removes unused historical JSON from its payload; every test and runtime source is unchanged. Two local preflights refused before submission (uncommitted verification receipt; then existing intent), with zero remote calls. Evidence: `'+str(dest/'receipt.json')+'`. No scientific or gate change; no user decision needed.\n')
progress('RESULT v23/rejected exact-launch reconciled; new small certificate prepared, not submitted; evidence='+str(dest/'receipt.json'))
checkpoint('v23 reconcile rejected exact launcher and compact payload',
           'Verify private inputs and first-submit the compact exact-launch certificate sequentially; preserve the active original direct probe and F0 gates.',
           [dest/'receipt.json',dest/Path(__file__).name,*dest.glob('*.redacted'),parent/'rejected-no-job.json',parent/'latest-status.json',folder,'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'],folder=str(folder),bytes=record['corrected_script_bytes'])),flush=True)
