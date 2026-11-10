"""Prepare one immutable CPU runtime check of the new unlaunched F0 modules."""
import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter,progress,checkpoint,read,sha,utc
from pack_job import pack,BASE

reenter()
root = BASE.parent/'v21'
dest = root/'fgd-integration-bootstrap-preparation-v1'
assert not dest.exists() and not (BASE/'bootstrap-f0-integration').exists()
account = 'mnhcutephoomaique'
original = BASE/'bootstrap-cache-v2-mnh'
proof = read(root/'combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256']
assert read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
for pin in read(original/'metadata-collection.json')['files']:
    assert sha(pin['path']) == pin['sha256']
progress('PRE-STEP 5e/F0 pinned synthetic integration bundle: authority=AUTHORIZATION.md fix-3; duplicate check=all prior bootstrap receipts inspected, this checks newly prepared render/scoring/binding modules, unique absent bundle; account='+account+', CPU/GPU=0. No scientific data, pretrained model, metric call or FGD training.')
dest.mkdir()
files = {'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
         'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
         'fgd_integration_bootstrap.py':'.qa/v21/scripts/fgd_integration_bootstrap.py',
         'wheels-expected.json':str(root/'offline-wheels-v1/expected.json'),
         'audit_metric_cache.py':'scripts/v20/audit_metric_cache.py',
         'sonic_panel/__init__.py':'src/sonic_panel/__init__.py'}
files.update({'sonic_panel/'+p.name:str(p) for p in sorted(Path('src/sonic_panel').glob('fgd*.py'))})
test_paths = sorted(Path('tests/v21').glob('test_fgd*.py'))
files.update({str(p):str(p) for p in test_paths})
expected = sum(sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test_')
                   for n in ast.walk(ast.parse(p.read_text()))) for p in test_paths)
subprocess.run(['python3','-m','py_compile',*[p for p in files.values() if p.endswith('.py')]],check=True)
with (dest/'local-tests.log').open('x') as log:
    tested = subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21','-p','test_fgd*.py','-v'],
        env=dict(os.environ,PYTHONPATH='src:scripts/v20'),stdout=log,stderr=subprocess.STDOUT)
assert tested.returncode == 0, 'Inspect preserved local integration log; repair local tooling without remote retry'
spec = dict(account=account,source_hashes={n:sha(p) for n,p in files.items()},expected_tests=expected,
            offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'],
            required_bootstrap=proof,training=False,metric_calls=0,model_downloads_allowed=False,
            purpose='New synthetic F0 render/scoring/preflight contracts only; no scientific gate opens')
folder = pack('bootstrap-f0-integration',account,files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom fgd_integration_bootstrap import main\nmain(bundle["spec"])',
    spec,timeout=1800,datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(),status='PREPARED_SYNTHETIC_F0_INTEGRATION_CPU',folder=str(folder),
    expected_tests=expected,source_hashes=spec['source_hashes'],prior_runtime=proof,
    local_test_log_sha256=sha(dest/'local-tests.log'),new_jobs=0,scientific_metric_calls=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
for path in [Path(__file__),Path('.qa/v21/scripts/fgd_integration_bootstrap.py')]:
    shutil.copyfile(path,dest/path.name)
progress('RESULT 5e/F0 integration preparation: local combined synthetic suite PASS; '+str(expected)+' tests, no real metrics/models/GPU; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare pinned synthetic F0 integration bootstrap',
    'Submit the unique CPU-only integration bootstrap once; collect original Phase R and baseline owners, with FGD training still gated.',[dest,folder])
print(json.dumps(dict(folder=str(folder),expected_tests=expected,status=record['status'])),flush=True)
