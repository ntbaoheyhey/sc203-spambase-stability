"""Bind one CPU runtime check for the new train-cache modules."""
import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack, BASE

docs = reenter()
root = BASE.parent/'v21'
dest = root/'fgd-train-cache-bootstrap-preparation-v1'
assert not dest.exists() and not (BASE/'bootstrap-fgd-train-cache').exists()
account = 'mnhcutephoomaique'
original = BASE/'bootstrap-cache-v2-mnh'
proof = read(root/'combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256']
assert read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
assert all(sha(pin['path']) == pin['sha256'] for pin in read(original/'metadata-collection.json')['files'])
progress('PRE-STEP 5e/train-cache synthetic runtime verification: authority=AUTHORIZATION.md fix-3 independent F0 preparation; duplicate check=three new modules postdate prior integration bootstrap, unique absent bundle, previous original jobs retained; account='+account+', CPU/GPU=0, prior pinned private bootstrap PASS. Only synthetic fixtures; no model, actual audio, metric or training.')
dest.mkdir()
tests = ['test_fgd_train_shards', 'test_fgd_train_audio', 'test_fgd_clean_cache']
files = {'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'fgd_train_cache_bootstrap.py':'.qa/v21/scripts/fgd_train_cache_bootstrap.py',
    'wheels-expected.json':str(root/'offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py'}
files.update({'sonic_panel/'+name+'.py':'src/sonic_panel/'+name+'.py'
    for name in ['fgd_contracts', 'fgd_train_shards', 'fgd_train_audio', 'fgd_clean_cache']})
files.update({'tests/v21/'+name+'.py':'tests/v21/'+name+'.py' for name in tests})
expected = sum(sum(isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
    for node in ast.walk(ast.parse(Path('tests/v21',name+'.py').read_text()))) for name in tests)
for path in files.values():
    if path.startswith(('src/', 'tests/', 'scripts/')):
        assert subprocess.check_output(['git','show','HEAD:'+path]) == Path(path).read_bytes(), path
subprocess.run(['python3','-m','py_compile',*[path for path in files.values() if path.endswith('.py')]],check=True)
with (dest/'local-tests.log').open('x') as log:
    tested = subprocess.run(['.qa/v14-device/bin/python','-m','unittest',*tests,'-v'],
        env=dict(os.environ,PYTHONPATH='src:tests/v21'),stdout=log,stderr=subprocess.STDOUT)
assert tested.returncode == 0, 'Inspect local evidence; do not submit a failing bundle'
spec = dict(account=account,source_hashes={name:sha(path) for name,path in files.items()},
    test_modules=tests,expected_tests=expected,required_bootstrap=proof,
    offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'],training=False,
    scientific_metric_calls=0,model_downloads_allowed=False,
    purpose='New synthetic train-shard/audio/clean-latent contracts only')
folder = pack('bootstrap-fgd-train-cache',account,files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom fgd_train_cache_bootstrap import main\nmain(bundle["spec"])',
    spec,timeout=1800,datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(),status='PREPARED_SYNTHETIC_TRAIN_CACHE_CPU',folder=str(folder),
    expected_tests=expected,source_hashes=spec['source_hashes'],prior_runtime=proof,
    documents=docs,local_test_log_sha256=sha(dest/'local-tests.log'),
    metric_calls=0,gpu_hours=0,new_jobs=0,training_gate_opened=False)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
for path in [Path(__file__),Path('.qa/v21/scripts/fgd_train_cache_bootstrap.py')]:
    shutil.copyfile(path,dest/path.name)
progress('RESULT 5e/train-cache runtime preparation: '+str(expected)+' local synthetic tests PASS; exact new immutable CPU bundle prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare pinned train-cache runtime verification',
    'Submit the unique synthetic CPU bootstrap once; render Phase R reports from its sole audited analysis and continue original baseline owners.',[dest,folder])
print(json.dumps(dict(folder=str(folder),tests=expected,status=record['status'])),flush=True)
