"""Seal inherited DFT integration and prepare one new synthetic CPU owner."""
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
dest = BASE.parent/'v22/dft-execution-preparation-v2'
name, account = 'bootstrap-dft-execution-v22', 'mnhcutephoomaique'
assert not dest.exists() and not (BASE/name).exists()
local = BASE.parent/'v22/dft-execution-local-checks/2026-11-11T072956.940978+0000/receipt.json'
tested = read(local)
assert tested['status'] == 'PASS' and tested['tests'] == 64
for path, digest in tested['sources'].items():
    assert sha(path) == digest
paired = tested['paired_runtime']
assert sha(paired['path']) == paired['sha256']
progress('PRE-STEP v22/seal DFT mount/render/score integration: authority=single v22 entry and section 5e; duplicate check=original paired CPU receipt verified, unique new bootstrap identity absent, all scientific jobs remain gated; account='+account+', CPU only/quota=0 GPU. Package current new code and verify dependency layout; never repeat scientific scores or original bootstrap.')
original = BASE/'bootstrap-cache-v2-mnh'
proof = read(BASE.parent/'v21/combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256']
assert read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
files = {
    'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
    'dft_execution_bootstrap_v22.py':'.qa/v21/scripts/dft_execution_bootstrap_v22.py',
    'paired_oracle_worker_v22.py':'.qa/v21/scripts/paired_oracle_worker_v22.py',
    'audit_metric_cache.py':'scripts/v20/audit_metric_cache.py',
    'wheels-expected.json':str(BASE.parent/'v21/offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py':'src/sonic_panel/__init__.py',
}
for module in ('fgd','fgd_contracts','fgd_budget','fgd_training','fgd_f0_bindings','fgd_f0_assets','fgd_f0_evaluation',
               'fgd_f0_gates','fgd_f0_render','fgd_f0_scoring','dft','dft_f0','dft_f0_execution','paired_decoder_training'):
    files['sonic_panel/'+module+'.py'] = 'src/sonic_panel/'+module+'.py'
test_modules = ['test_dft_f0_execution','test_fgd_f0_assets','test_fgd_f0_render',
                'test_fgd_f0_scoring','test_dft_f0']
for version, modules in [('v21',['test_fgd_f0_assets','test_fgd_f0_render','test_fgd_f0_scoring','test_fgd_f0_bindings']),
                         ('v22',['test_dft_f0_execution','test_dft_f0','test_paired_decoder_training'])]:
    for module in modules:
        path = 'tests/'+version+'/'+module+'.py'
        files[path] = path
subprocess.run(['python3','-m','py_compile',*[p for p in files.values() if p.endswith('.py')]], check=True)
dest.mkdir(parents=True, exist_ok=False)
for target, source in files.items():
    path = dest/'package'/target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
command = [str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', *test_modules, '-v']
tested = subprocess.run(command, cwd=dest/'package',
    env=dict(os.environ,PYTHONPATH='.:tests/v22:tests/v21'), stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,text=True)
log = tested.stdout.replace(str(Path.home()), '<HOME>')
(dest/'package-tests.redacted.log').write_text(log)
assert tested.returncode == 0 and 'Ran 64 tests' in log and log.rstrip().endswith('OK'), 'Inspect preserved local package failure'
spec = dict(account=account,source_hashes={n:sha(p) for n,p in files.items()},expected_tests=64,
    test_modules=test_modules,offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'],
    required_bootstrap=proof,training=False,metric_calls=0,model_downloads_allowed=False,
    purpose='New DFT original-mount, no-X render, sealed-Cv reuse and single-arm scoring software contracts')
folder = pack(name,account,files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom dft_execution_bootstrap_v22 import main\nmain(bundle["spec"])',
    spec,timeout=1800,datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(),status='PREPARED_DFT_RENDER_SCORE_SYNTHETIC_CPU',folder=str(folder),
    local_tests=64,local_receipt=dict(path=str(local),sha256=sha(local)),paired_runtime=paired,
    source_hashes=spec['source_hashes'],prior_runtime=proof,
    test_log_sha256=sha(dest/'package-tests.redacted.log'),new_jobs=0,scientific_metric_calls=0,
    real_audio_used=False,gpu_hours=0,
    local_deviation='First package omitted a test fixture dependency (test_paired_decoder_training). Original v1 package/log preserved; v2 adds the exact fixture and paired-worker dependencies. No remote job, scientific result or retry occurred.',
    remaining=['pinned DFT execution runtime','complete registered Phase R','real cache and sigma calibration',
               'profiled training/evaluation sessions and quota','F0 quality and all later gates'])
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/check_dft_execution_resume_v22.py',dest/'check_dft_execution_resume_v22.py')
for doc in ('docs/v22/DFT_DESIGN.md','docs/v22/RECONCILE_v22.md'):
    with Path(doc).open('a') as stream:
        stream.write('\n## '+record['utc']+' — original-mount DFT execution prepared\n\n'
            'The original paired CPU bootstrap completed all 29 tests with no failures/errors; receipt `'+paired['path']+'`, SHA256 `'+paired['sha256']+'`. This is original collected evidence, not a repeated bootstrap.\n\n'
            'DFT now has independent guarded CPU render and scoring entry points. They verify original whole-source metadata, mounted audio/latent hashes, final checkpoint, measured session envelope and matching metric runtime before use. DFT decodes EC/C only and receives no X or prompt. Existing Cv metric seals are imported and reused; only the new DFT waveform is scored. Existing output directories refuse replay, and interrupted work retains per-sample intents/results.\n\n'
            'All 64 synthetic integration/regression tests pass locally and in the packaged dependency layout. A unique CPU-only runtime owner is prepared; no scientific metric, real audio or GPU was used. Evidence `'+str(dest/'receipt.json')+'`. The changed shared asset preflight remains covered by the original FGD regression tests; previously archived bundles are untouched. Pinned runtime certification of this new code is still pending, and neither scientific training gate is open.\n')
progress('RESULT v22/DFT original-mount execution prepared: 64 local/package tests PASS, prior paired 29-test remote receipt verified; evidence='+str(dest/'receipt.json')+'; no scientific execution or GPU.')
checkpoint('v22 prepare guarded DFT render and scoring',
    'Submit bootstrap-dft-execution-v22 once; monitor original extension-score-3-1/2. Finish blend-frontier preparation while complete registered Phase R gates training.',
    [dest,BASE.parent/'v22/dft-execution-preparation-v1',folder,local.parent,'src/sonic_panel/dft_f0_execution.py','src/sonic_panel/fgd_f0_assets.py',
     'tests/v22/test_dft_f0_execution.py','docs/v22/DFT_DESIGN.md','docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'],folder=str(folder),tests=64)),flush=True)
