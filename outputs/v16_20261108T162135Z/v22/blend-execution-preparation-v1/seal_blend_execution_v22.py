"""Seal original-endpoint integration and prepare its sole synthetic CPU job."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import pack, BASE

reenter()
dest = BASE.parent/'v22/blend-execution-preparation-v1'
name, account = 'bootstrap-blend-execution-v22', 'mnhcutephoomaique'
assert not dest.exists() and not (BASE/name).exists()
progress('PRE-STEP v22/seal blend original-endpoint integration: authority=v22 V change 2 and section 5e; duplicate check=original 64-source baselines already sealed, new runtime identity absent, no scientific blend owner; account='+account+', CPU only/quota=0 GPU. Local 28 synthetic tests PASS. Prepare pinned CPU certification, original endpoint seal bindings and serial predecessor inheritance; no scientific metric or real audio.')
proof = read(BASE.parent/'v21/combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256'] and read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
dft = BASE/'bootstrap-dft-execution-v22/collected/dft-execution-bootstrap/result.json'
assert read(dft)['status'] == 'PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS' and read(dft)['tests'] == 64
files = {
    'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'blend_execution_bootstrap_v22.py':'.qa/v21/scripts/blend_execution_bootstrap_v22.py',
    'audit_metric_cache.py':'scripts/v20/audit_metric_cache.py',
    'wheels-expected.json':str(BASE.parent/'v21/offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
}
for module in ('fgd_contracts','fgd_f0_bindings','fgd_f0_assets','fgd_f0_evaluation','fgd_f0_gates',
               'fgd_f0_scoring','blend_frontier','blend_frontier_execution'):
    files['sonic_panel/'+module+'.py'] = 'src/sonic_panel/'+module+'.py'
for module in ('test_blend_frontier','test_blend_frontier_execution'):
    path = 'tests/v22/'+module+'.py'
    files[path] = path
subprocess.run(['python3','-m','py_compile',*[p for p in files.values() if p.endswith('.py')]], check=True)
dest.mkdir(parents=True, exist_ok=False)
for target, source in files.items():
    path = dest/'package'/target; path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
tests = ['test_blend_frontier','test_blend_frontier_execution']
checked = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()),'-m','unittest',*tests,'-v'],
    cwd=dest/'package', env=dict(os.environ,PYTHONPATH='.:tests/v22'),
    stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
log = checked.stdout.replace(str(Path.home()),'<HOME>')
(dest/'package-tests.redacted.log').write_text(log)
assert checked.returncode == 0 and 'Ran 28 tests' in log and log.rstrip().endswith('OK'), 'Inspect preserved package failure'
original = BASE/'bootstrap-cache-v2-mnh'
spec = dict(account=account,source_hashes={n:sha(p) for n,p in files.items()},expected_tests=28,test_modules=tests,
    offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'], required_bootstrap=proof,
    training=False,metric_calls=0,model_downloads_allowed=False,
    purpose='Fixed X/S grid, nonmonotone frontier and original endpoint seal/ownership software contracts')
folder = pack(name,account,files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom blend_execution_bootstrap_v22 import main\nmain(bundle["spec"])',
    spec,timeout=1800,datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(),status='PREPARED_ORIGINAL_ENDPOINT_BLEND_CPU',folder=str(folder),
    local_tests=28,source_hashes=spec['source_hashes'],test_log_sha256=sha(dest/'package-tests.redacted.log'),
    dft_runtime=dict(path=str(dft),sha256=sha(dft)), new_jobs=0,scientific_metric_calls=0,real_audio_used=False,gpu_hours=0,
    remaining=['pinned blend runtime','committed serial full-dev ownership plan',
               'real metadata/mounted endpoint binding','measured complete-session CPU envelope','interior-alpha scores'])
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/blend_frontier_execution_v22.py',dest/'blend_frontier_execution_v22.py')
for doc in ('docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md'):
    with Path(doc).open('a') as stream:
        stream.write('\n## '+record['utc']+' — original endpoint integration prepared\n\n'
            'The worker verifies original collection hashes, seals and exact request identities, and requires aggregate X/S/M1/B1-0 values to equal those seals. It mounts the original baseline-scored PCM16 waveforms and their clean reference; no new generation or raw-audio download is required. Alpha 0/1 cannot enter the renderer or scoring callback. Only cheap/PQ/ViSQOL requests are used for interior points.\n\n'
            'A committed complete-dev ownership plan requires serial execution after every predecessor has completed and been collected. Every predecessor cache is inherited before new requests, preserving reuse even if distinct blends quantize to identical bytes. No missing predecessor can be skipped. Partial output/metric intents are retained and refuse automatic replay. This conservative schedule avoids simultaneous duplicate request ownership; session partitions still require measured bounds.\n\n'
            'All 28 synthetic contracts pass locally and in the packaged layout. A single CPU runtime certification owner is prepared, not yet submitted. Evidence `'+str(dest/'receipt.json')+'`. Actual scoring remains unbound; fgd-select requires its own future original baseline receipts and implementation extension.\n')
with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — pinned execution certification collected\n\n'
        'The original CPU owner passed all 64 DFT/FGD regression contracts in the pinned Kaggle runtime; receipt `'+str(dft)+'`, SHA256 `'+sha(dft)+'`. No real audio, pretrained model, scientific metric or GPU was used. This closes software certification only; Phase R, cache/sigma, measured session envelopes and the actual F0 quality gates remain required.\n')
progress('RESULT v22/blend execution preparation: 28 synthetic/package tests PASS; evidence='+str(dest/'receipt.json')+'; original DFT 64-test runtime collected and verified; no scientific request.')
checkpoint('v22 prepare sealed endpoint blend execution',
    'Submit the sole blend CPU bootstrap; monitor original extension-score-3-1/2, then bind train-dev blend ownership and runtime without endpoint rescoring.',
    [dest,folder,'src/sonic_panel/blend_frontier_execution.py','tests/v22/test_blend_frontier_execution.py',
     'docs/v22/PARETO_PROTOCOL.md','docs/v22/RECONCILE_v22.md','docs/v22/DFT_DESIGN.md'])
print(json.dumps(dict(status=record['status'],folder=str(folder),tests=28)),flush=True)
