"""Seal resumed DFT evaluator and prepare its one pinned CPU runtime check."""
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
name, account = 'bootstrap-paired-f0-v22', 'mnhcutephoomaique'
dest = BASE.parent/'v22/dft-evaluation-preparation-v1'
assert not dest.exists() and not (BASE/name).exists()
progress('PRE-STEP v22/seal DFT evaluator and paired runtime package: authority=single v22 entry and section 5e; duplicate check=unique absent bootstrap identity, inherited source preparation and completed six-test DFT receipt; account='+account+', CPU only/GPU=0. Local prior 16-test run passed after PYTHONPATH repair; this check validates the packaged dependency layout, not scientific data.')
original = BASE/'bootstrap-cache-v2-mnh'
proof = read(BASE.parent/'v21/combined-cache-lq-v1/runtime-ready-v1.json')['accounts'][account]
assert sha(proof['path']) == proof['sha256']
assert read(proof['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
for pin in read(original/'metadata-collection.json')['files']:
    assert sha(pin['path']) == pin['sha256']
files = {
    'kaggle_runtime.py': 'scripts/v20/kaggle_runtime.py',
    'offline_bootstrap_worker.py': '.qa/v21/scripts/offline_bootstrap_worker.py',
    'paired_f0_bootstrap_v22.py': '.qa/v21/scripts/paired_f0_bootstrap_v22.py',
    'paired_oracle_worker_v22.py': '.qa/v21/scripts/paired_oracle_worker_v22.py',
    'audit_metric_cache.py': 'scripts/v20/audit_metric_cache.py',
    'wheels-expected.json': str(BASE.parent/'v21/offline-wheels-v1/expected.json'),
    'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py',
    'tests/v21/test_fgd_f0_bindings.py': 'tests/v21/test_fgd_f0_bindings.py',
    'tests/v22/test_paired_decoder_training.py': 'tests/v22/test_paired_decoder_training.py',
    'tests/v22/test_dft_f0.py': 'tests/v22/test_dft_f0.py',
}
for module in ('fgd', 'fgd_contracts', 'fgd_budget', 'fgd_training', 'fgd_f0_bindings',
               'fgd_f0_evaluation', 'fgd_f0_gates', 'fgd_f0_assets', 'fgd_f0_scoring',
               'dft', 'dft_f0', 'paired_decoder_training'):
    files['sonic_panel/'+module+'.py'] = 'src/sonic_panel/'+module+'.py'
subprocess.run(['python3', '-m', 'py_compile', *[p for p in files.values() if p.endswith('.py')]], check=True)
dest.mkdir(parents=True)
for name_in_bundle, source in files.items():
    target = dest/'package'/name_in_bundle
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
command = [str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest',
           'test_paired_decoder_training', 'test_dft_f0', '-v']
with (dest/'package-tests.log').open('x') as stream:
    result = subprocess.run(command, cwd=dest/'package',
        env=dict(os.environ, PYTHONPATH='.:tests/v22:tests/v21'), stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Preserve local package failure'
log = (dest/'package-tests.log').read_text()
assert 'Ran 29 tests' in log and log.rstrip().endswith('OK')
spec = dict(account=account, source_hashes={n:sha(p) for n,p in files.items()}, expected_tests=29,
    offline_bootstrap=read(original/'inputs.json')['offline_bootstrap'], required_bootstrap=proof,
    training=False, metric_calls=0, model_downloads_allowed=False,
    purpose='Paired RNG/budget and independent no-X F0 evaluation contracts with synthetic receipts only')
folder = pack(name, account, files,
    'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom paired_f0_bootstrap_v22 import main\nmain(bundle["spec"])',
    spec, timeout=1800, datasets=read(original/'spec.json')['datasets'])
record = dict(utc=utc(), status='PREPARED_DFT_EVALUATOR_AND_PAIRED_CPU_CONTRACTS', folder=str(folder),
    local_package_tests=29, source_hashes=spec['source_hashes'], prior_runtime=proof,
    test_log_sha256=sha(dest/'package-tests.log'), new_jobs=0, scientific_metric_calls=0,
    gpu_hours=0, local_deviation='Initial local standalone command omitted scripts/v20 from PYTHONPATH; fixed before packaged check, no remote or scientific failure.',
    remaining=['remote runtime receipt', 'DFT mounted render/scoring integration',
               'complete registered Phase R', 'real caches/calibration', 'profiled GPU feasibility and current quota'])
with (dest/'receipt.json').open('x') as stream:
    json.dump(record, stream, indent=2, allow_nan=False)
shutil.copyfile(__file__, dest/Path(__file__).name)
for doc in ('docs/v22/DFT_DESIGN.md', 'docs/v22/RECONCILE_v22.md'):
    with Path(doc).open('a') as stream:
        stream.write('\n## '+record['utc']+' — independent DFT evaluation preparation\n\n'
            'DFT uses the same sample-addressed latent perturbation and source-bootstrap F0.1 thresholds, while its decoder receives only z. A DFT pass cannot open FGD or switch the main method. Final checkpoint, matched plan, complete 64-source support, unchanged original Cv seals and runtime bindings are required. Failed exact-off observations remain explicit; no X-replacement F0.2 result is invented for DFT.\n\n'
            'The packaged local check passed 29 paired/evaluator tests after an initial local import-path repair. A unique pinned CPU bootstrap is prepared, not yet submitted; no model, real audio, scientific score or GPU was used. Evidence: `'+str(dest/'receipt.json')+'`. Mounted DFT rendering/scoring and actual launch prerequisites remain unfinished.\n')
progress('RESULT v22/DFT evaluation package: 29 synthetic contracts PASS, unique CPU bootstrap prepared; evidence='+str(dest/'receipt.json')+'; both training arms remain gated.')
checkpoint('v22 prepare independent DFT gate and paired runtime',
    'Submit the unique paired CPU bootstrap once; monitor original extension part-3 owners and prepare DFT mounted rendering/scoring while training remains gated.',
    [dest, folder, 'src/sonic_panel/dft_f0.py', 'tests/v22/test_dft_f0.py',
     'docs/v22/DFT_DESIGN.md', 'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=record['status'], folder=str(folder), tests=29)), flush=True)
