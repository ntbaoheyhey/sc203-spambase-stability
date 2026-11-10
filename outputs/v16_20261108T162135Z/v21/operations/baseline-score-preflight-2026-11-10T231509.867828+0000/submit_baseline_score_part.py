"""One guarded submission for a ready, uniquely owned train-dev score part."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('name')
args=p.parse_args()
docs=reenter()
base=Path('outputs/v16_20261108T162135Z/v20b')
root=base.parent/'v21'
ownership=root/'baseline-score-parts-v1/ownership.json'
plan=ownership.parent/args.name/'distribution.json'
job,=read(plan)['jobs']
folder=Path(job['folder'])
spec,inputs=read(folder/'spec.json'),read(folder/'inputs.json')
for path in [ownership,plan,folder/'spec.json',folder/'inputs.json',Path(spec['script'])]:
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(),path
assert job['name'] == args.name == folder.name
assert job['spec_sha256'] == sha(folder/'spec.json')
assert job['ownership'] == dict(path=str(ownership),sha256=sha(ownership))
canonical,=[r for r in read(ownership)['jobs'] if r['name'] == args.name]
assert all(job[key] == value for key,value in canonical.items())
assert not spec['gpu'] and inputs['selection'] is inputs['training'] is inputs['fresh_test'] is False
assert inputs['descriptive_only'] is True
assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
assert not any(r['ref'] == spec['ref'] for r in read(base/'kaggle-runs.json')['runs'])
assert inputs['source_hashes'] == read(base/'baseline-score-dev-pilot/inputs.json')['source_hashes']
ids={r['id'] for r in inputs['rows']}
sources={r['source_id'] for r in inputs['rows']}
assert len(ids) == job['samples'] and sources == set(job['source_ids'])
assert all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in inputs['rows'])
for other in base.glob('baseline-score-*/submission-intent.json'):
    owned=read(other.parent/'inputs.json')['rows']
    assert not ids & {r['id'] for r in owned},'Existing original metric owner'
    assert not sources & {r['source_id'] for r in owned},'Existing original clean-source metric owner'
for pin in inputs['audio_results']+inputs['generated_results']:
    assert sha(pin['path']) == pin['sha256']
    receipt=Path(pin['path']).parents[2]/'metadata-collection.json'
    for row in read(receipt)['files']:
        assert sha(row['path']) == row['sha256']
pin=job['required_bootstrap']
assert sha(pin['path']) == pin['sha256']
assert read(pin['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
assert read(pin['path'])['target_account'] == job['account']
receipts=[read(path) for path in (root/'recipient-verification').glob('*/result.json')]
passed=[r for r in receipts if r.get('plan',{}).get('sha256') == sha(plan)
        and r.get('account') == job['account'] and r.get('status') == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED']
assert passed,'Original private input recipient verification required'
assert set(spec['kernels']) == {r['ref'] for r in passed[-1]['inputs']}
for row in passed[-1]['inputs']:
    assert sha(row['receipt']['path']) == row['receipt']['sha256']
assert job['conservative_wall_s'] < spec['timeout_s'] <= 43200
if job['account'] == 'sirvesta128':
    assert read(root/'metric-cache-v1/verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
    assert spec['datasets'] == read(base/'baseline-score-dev-pilot/spec.json')['datasets']
else:
    cache=root/'combined-cache-lq-v1'
    proof=read(cache/'runtime-verified.json')['accounts'][job['account']]
    assert proof == pin
    assert spec['datasets'] == [read(cache/'manifest.json')['dataset']]
progress('PRE-STEP 5e/baseline score launch preflight '+args.name+': authority=AUTHORIZATION.md fix-3; duplicate check=global submitted baseline ownership, committed nine-part source plan, pilot exclusion and original receipt hashes; account='+job['account']+', CPU/GPU=0. Passing pinned runtime/cache and private inputs, unchanged scientific bytes, complete-session bound verified.')
dest=root/'operations'/('baseline-score-preflight-'+utc().replace(':',''))
dest.mkdir(exist_ok=False)
record=dict(utc=utc(),status='READY_UNIQUE_FIXED_BASELINE_CPU_OWNER',name=args.name,account=job['account'],
    plan=dict(path=str(plan),sha256=sha(plan)),sources=len(sources),samples=len(ids),
    conservative_wall_s=job['conservative_wall_s'],timeout_s=spec['timeout_s'],
    runtime_bootstrap=pin,reentry_documents=docs,new_jobs=0,metric_calls=0,gpu_hours=0)
(dest/'result.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/'submit_baseline_score_part.py')
checkpoint('v21 verify unique baseline CPU launch '+args.name,
    'Submit this verified unique immutable CPU owner exactly once through the guarded original submit path.',[dest])
subprocess.run(['python3','-m','py_compile','.qa/v21/scripts/phase_r_operation.py'],check=True)
subprocess.run(['python3','.qa/v21/scripts/phase_r_operation.py','submit',str(folder),'--next',
    'Preserve original jobs; poll within nine minutes, collect terminal results once, and finish remaining disjoint baseline bindings without opening FGD gates.'],check=True)
