"""Close original encoder contracts and package inherited cache tests; no local compute."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


documents = reenter()
progress('PRE-STEP v23/W.3 original certificate closure and W.2 cache consumer: authority=W.3/W.2/W.6 and 5b; duplicate check=original encoder collection, existing preparation hashes and absent unique cache-check identity; account=mnhcutephoomaique prospective CPU, quota=0 GPU. Mac verifies small receipts and serializes code only; all tests run on Kaggle.')
parent = BASE / 'encoder-x-check-v23'
collection = read(pin(parent / 'metadata-collection.json')['path'])
for item in collection['files']:
    assert sha(item['path']) == item['sha256']
certificate = pin(parent / 'collected/encoder-x-bootstrap/result.json')
result = read(certificate['path'])
inputs = read(pin(parent / 'inputs.json')['path'])
assert result['status'] == 'PASS_ENCODER_X_CONTRACTS' and result['tests'] == 13
assert result['failures'] == result['errors'] == 0
assert result['source_hashes'] == inputs['source_hashes']
assert result['proposed_trainable_parameters'] == 182099
for src, key in [('src/sonic_panel/fgd.py', 'sonic_panel/fgd.py'),
                 ('src/sonic_panel/fgd_encoder_x.py', 'sonic_panel/fgd_encoder_x.py'),
                 ('tests/v23/test_fgd_encoder_x.py', 'tests/v23/test_fgd_encoder_x.py')]:
    assert pin(src)['sha256'] == result['source_hashes'][key]
assert sha(parent / 'collected/encoder-x-bootstrap/tests.log') == result['tests_sha256']

dest = BASE.parent / 'v23/cache-consumer-preparation-v1'
assert not dest.exists() and not (BASE / 'f0-cache-check-v23').exists()
assert not any('f0-cache-check-v23' in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
package = dest / 'package'
package.mkdir(parents=True, exist_ok=False)
files = {}
original_package = BASE.parent / 'v23/encoder-x-preparation-v1/package'
for name in ('kaggle_runtime.py', 'offline_bootstrap_worker.py', 'wheels-expected.json', 'sonic_panel/__init__.py'):
    source = original_package / name
    assert pin(source)['sha256'] == inputs['source_hashes'][name]
    target = package / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    files[name] = str(target)
for name in ('f0_prepared_cache.py', 'paired_decoder_training.py', 'fgd_training.py', 'fgd_budget.py'):
    source = Path('src/sonic_panel') / name
    target = package / 'sonic_panel' / name
    shutil.copyfile(source, target)
    files['sonic_panel/' + name] = str(target)
source = Path('tests/v23/test_f0_prepared_cache.py')
target = package / source
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, target)
files[str(source)] = str(target)
worker = package / 'cache_consumer_bootstrap_v23.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for path,digest in spec['source_hashes'].items():
        assert sha(path)==digest
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account']==spec['account']
    output=Path('cache-consumer-bootstrap'); output.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.TestLoader().discover('tests/v23',pattern='test_f0_prepared_cache.py')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==spec['expected_tests']
    receipt=dict(status='PASS_PREPARED_CACHE_CONTRACTS' if passed else 'FAIL_PREPARED_CACHE_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['source_hashes'],runtime=runtime['runtime'],
        tests_sha256=sha(output/'tests.log'),target_account=spec['account'],
        real_audio_used=False,pretrained_models_loaded=False,scientific_metric_calls=0,
        training_gate_opened=False,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original failure; actual cache use stays gated'
''')
files[worker.name] = str(worker)
hashes = {k: sha(v) for k, v in files.items()}
spec = dict(account=inputs['account'], offline_bootstrap=inputs['offline_bootstrap'],
            source_hashes=hashes, expected_tests=10, original_runtime_certificate=certificate,
            purpose='Synthetic original-cache transport and exact-schedule contracts only',
            scientific_metric_calls=0, real_audio_used=False, gpu_hours=0)
meta = read(pin(parent / 'spec.json')['path'])
folder = pack('f0-cache-check-v23', spec['account'], files,
              'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom cache_consumer_bootstrap_v23 import main\nmain(bundle["spec"])',
              spec, timeout=1800, datasets=meta['datasets'])
record = dict(utc=utc(), status='ORIGINAL_ENCODER_CONTRACTS_VERIFIED_CACHE_CONSUMER_PREPARED',
              documents=documents, encoder_certificate=certificate,
              encoder_tests=13, encoder_trainable_parameters=182099,
              cache_folder=str(folder), cache_source_hashes=hashes,
              cache_tests_executed_locally=False, expected_remote_cache_tests=10,
              new_metrics=0, gpu_hours=0, scientific_gates_opened=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
for name in ('RECONCILE_v23.md', 'RESEARCH_v23.md'):
    with (Path('docs/v23') / name).open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original encoder contracts verified\n\n'
                     'W.3 software contracts DONE: original Kaggle CPU owner passed 13/13 tests, '
                     'including 182,099 active parameters, all 128 feature channels, gradient flow, '
                     'frozen modules, zero/off bit equality and feature-reuse hashes. Source bytes match '
                     'the committed module and immutable submission. This uses synthetic data/random '
                     'model weights; real pinned-weight cost/profile and F1 integration remain pending. '
                     'W.2 cache consumer IN PROGRESS: inherited code packaged for ten Kaggle-only '
                     'transport/sampler contracts. Original W.1/W.2/Pareto collectors and both CPU '
                     'pilots are preserved. F0 quality IN PROGRESS; F1/F2 NOT STARTED and gated. '
                     'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/W.3 original 13/13 contracts verified; W.2 cache consumer prepared for remote tests; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 verify encoder-X and prepare original-cache contracts',
           'First-submit unique f0-cache-check-v23 on mnhcutephoomaique; preserve original collectors and CPU pilots. Read W1 and W2 diagnostics when account lock releases; no F1 before quality gates.',
           [dest, folder, 'src/sonic_panel/f0_prepared_cache.py', 'tests/v23/test_f0_prepared_cache.py',
            'scripts/v21/state_checkpoint.py', 'docs/v23/RECONCILE_v23.md', 'docs/v23/RESEARCH_v23.md'])
print(json.dumps(record), flush=True)
