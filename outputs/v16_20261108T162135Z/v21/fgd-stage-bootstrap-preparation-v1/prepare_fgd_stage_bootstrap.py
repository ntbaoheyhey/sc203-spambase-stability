"""Bind a metadata-only original mount check without FGD model or score calls."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from pack_job import BASE,pack

docs = reenter()
root = BASE.parent/'v21'
dest = root/'fgd-stage-bootstrap-preparation-v1'
owner = BASE/'baseline-score-dev-pilot'
receipt_path = owner/'metadata-collection.json'
receipt = read(receipt_path)
prior = root/'fgd-evidence-stage-preparation-v1/receipt.json'
assert not dest.exists() and not (BASE/'bootstrap-fgd-stage').exists()
assert receipt['status'] == 'COMPLETE'
for pin in receipt['files']:
    assert sha(pin['path']) == pin['sha256']
assert subprocess.check_output(['git','show','HEAD:'+str(receipt_path)]) == receipt_path.read_bytes()
assert read(prior)['source_sha256'] == sha('src/sonic_panel/fgd_evidence_stage.py')
assert read(prior)['test_sha256'] == sha('tests/v21/test_fgd_evidence_stage.py')
original_runtime = owner/'collected/offline-bootstrap/result.json'
assert read(original_runtime)['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
assert read(original_runtime)['target_account'] == read(owner/'spec.json')['account'] == 'sirvesta128'
marker = owner/'collected/fgd-baseline-scored/result.json'
assert any(p['path']==str(marker) and p['sha256']==sha(marker) for p in receipt['files'])
progress('PRE-STEP 5e/F0 original metadata staging bootstrap: authority=AUTHORIZATION.md fix-3 preparation queue; duplicate check=unique new staging module not covered by prior 98-test bootstrap, original complete train-dev pilot receipt only; account=sirvesta128, verified original offline runtime/private owned assets, CPU/GPU=0. Test eight synthetic cases and byte-identical staging/reuse of existing metadata; no audio access, model, inference or metric call.')
dest.mkdir()
collection_pin = dict(path=str(receipt_path),sha256=sha(receipt_path))
plan = dict(schema='sc203-fgd-evidence-stage-v1',metric_calls=0,model_calls=0,
    embedded=[dict(collection_pin,payload_path='stage-payload/collection.json')],
    owners=[dict(collection=collection_pin,logical_root=str(owner/'collected'),
        marker_relative='fgd-baseline-scored/result.json',marker_sha256=sha(marker))])
plan_path = dest/'stage-plan.json'
plan_path.write_text(json.dumps(plan,indent=2)+'\n')
files = {'fgd_stage_bootstrap.py':'.qa/v21/scripts/fgd_stage_bootstrap.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'wheels-expected.json':str(root/'offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
    'sonic_panel/fgd_evidence_stage.py':'src/sonic_panel/fgd_evidence_stage.py',
    'tests/v21/test_fgd_evidence_stage.py':'tests/v21/test_fgd_evidence_stage.py',
    'stage-plan.json':str(plan_path),'stage-payload/collection.json':str(receipt_path)}
subprocess.run(['python3','-m','py_compile',*[p for p in files.values() if p.endswith('.py')]],check=True)
spec = dict(purpose='ORIGINAL_TRAIN_METADATA_STAGING_ONLY',account='sirvesta128',
    source_hashes={name:sha(path) for name,path in files.items()},
    offline_bootstrap=read(owner/'inputs.json')['offline_bootstrap'],
    original_collection=collection_pin,expected_staged_files=len(receipt['files'])+1,
    metric_calls=0,model_calls=0,audio_files=0,gpu_hours=0,training_gate_opened=False)
source_ref = read(owner/'submission.json')['ref'].removeprefix('/code/')
folder = pack('bootstrap-fgd-stage','sirvesta128',files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom fgd_stage_bootstrap import main\nmain(bundle["spec"])',spec,
    timeout=1800,datasets=[x for x in read(owner/'spec.json')['datasets'] if 'offline-wheels' in x],kernels=[source_ref])
record = dict(utc=utc(),status='PREPARED_ORIGINAL_METADATA_STAGING_CPU',documents=docs,folder=str(folder),
    prior_synthetic_tests=dict(path=str(prior),sha256=sha(prior)),
    prior_runtime=dict(path=str(original_runtime),sha256=sha(original_runtime)),
    original_collection=collection_pin,expected_staged_files=spec['expected_staged_files'],
    source_hashes=spec['source_hashes'],metric_calls=0,model_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
for path in [Path(__file__),Path('.qa/v21/scripts/fgd_stage_bootstrap.py')]:
    shutil.copyfile(path,dest/path.name)
progress('RESULT 5e/F0 staging bootstrap prepared: source hashes and original '+str(len(receipt['files']))+' metadata file hashes PASS; no scientific call; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare original metadata mount verification in pinned runtime',
    'Submit bootstrap-fgd-stage once; preserve active Phase R and baseline owners, collect the original metadata export recovery when terminal.',[dest,folder])
print(json.dumps(dict(folder=str(folder),expected_staged_files=spec['expected_staged_files'])),flush=True)
