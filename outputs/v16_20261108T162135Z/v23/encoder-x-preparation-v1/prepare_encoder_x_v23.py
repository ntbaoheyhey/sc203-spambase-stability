"""Serialize W.3 source/metadata on Mac; all executable tests run on Kaggle."""
import ast
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    name = 'encoder-x-check-v23'
    dest = BASE.parent / 'v23/encoder-x-preparation-v1'
    assert not dest.exists() and not (BASE / name).exists()
    assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
    parent = BASE / 'bootstrap-dft-v22'
    meta = read(pin(parent / 'spec.json')['path'])
    original = read(pin(parent / 'inputs.json')['path'])
    certificate = pin(parent / 'collected/dft-bootstrap/result.json')
    assert read(certificate['path'])['status'] == 'PASS_SYNTHETIC_DFT_CONTRACTS'
    assert meta['account'] == 'mnhcutephoomaique'
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    prior = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert prior['spec'] == original
    package = dest / 'package'
    package.mkdir(parents=True, exist_ok=False)
    files = {}
    for relative in ['kaggle_runtime.py', 'offline_bootstrap_worker.py', 'wheels-expected.json',
                     'sonic_panel/__init__.py', 'sonic_panel/fgd.py']:
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(prior['files'][relative])
        assert sha(path) == original['source_hashes'][relative]
        files[relative] = str(path)
    for relative, source in [('sonic_panel/fgd_encoder_x.py', 'src/sonic_panel/fgd_encoder_x.py'),
                             ('tests/v23/test_fgd_encoder_x.py', 'tests/v23/test_fgd_encoder_x.py')]:
        path = package / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        files[relative] = str(path)
    worker = package / 'encoder_x_bootstrap_v23.py'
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
    output=Path('encoder-x-bootstrap'); output.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.TestLoader().discover('tests/v23',pattern='test_fgd_encoder_x.py')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==spec['expected_tests']
    receipt=dict(status='PASS_ENCODER_X_CONTRACTS' if passed else 'FAIL_ENCODER_X_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['source_hashes'],runtime=runtime['runtime'],
        runtime_receipt_sha256=sha('offline-bootstrap/result.json'),
        tests_sha256=sha(output/'tests.log'),target_account=spec['account'],
        real_audio_used=False,pretrained_models_loaded=False,scientific_metric_calls=0,
        training_gate_opened=False,gpu_hours=0,synthetic_forward_and_backward=True,
        proposed_trainable_parameters=182099,wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original contract failure; F1 remains gated'
''')
    files[worker.name] = str(worker)
    hashes = {k: sha(v) for k, v in files.items()}
    spec = dict(account=meta['account'], offline_bootstrap=original['offline_bootstrap'],
                source_hashes=hashes, expected_tests=13, original_runtime_certificate=certificate,
                purpose='W.3 synthetic encoder-X software contracts only', scientific_metric_calls=0,
                real_audio_used=False, pretrained_models_loaded=False, gpu_hours=0,
                feature_tap='oobleck.encoder.conv1.output', feature_channels=128,
                feature_projection='128-to-32 grouped-by-8 pointwise, then dense 32-to-32 temporal; no biases',
                feature_context='first-convolution-on-padded-window-with-zero-outside-window',
                target_trainable_parameters=182099, full_model_runtime_profile_pending=True)
    entry = ('from offline_bootstrap_worker import main as bootstrap\n'
             'bootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'from encoder_x_bootstrap_v23 import main\nmain(bundle["spec"])')
    folder = pack(name, spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'])
    receipt = dict(utc=utc(), status='PREPARED_ENCODER_X_CONTRACTS_NOT_EXECUTED', documents=documents,
                   folder=str(folder), source_hashes=hashes, expected_remote_tests=13,
                   original_runtime_certificate=certificate, local_tests_executed=False,
                   scientific_gates_opened=False, training_calls=0, metric_calls=0, gpu_hours=0,
                   original_fgd_module_sha256=sha('src/sonic_panel/fgd.py'))
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v23/RESEARCH_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + receipt['utc'] + ' — encoder-X implementation prepared\n\n'
                     'The new separate module taps all 128 channels after the frozen Oobleck encoder first convolution. '
                     'At each original decoder attachment, a grouped 128-to-32 pointwise projection (eight groups) and '
                     'a dense 32-to-32 kernel-three convolution replace the two waveform convolutions. Both omit bias: '
                     '512 + 3072 = 3584 active weights per conditioner, matching (448 + 32) + (3072 + 32). '
                     'All other residual/gate modules remain unchanged. The proposed full count is 182,099; '
                     'actual architecture, every input channel, active gradients and frozen-weight invariance are '
                     'checked by the new Kaggle-only contract suite, not claimed as passed here.\n\n'
                     'This differs from the original waveform kernel-seven input mapping and from DisCoder: disclose '
                     'grouped mixing and missing biases instead of claiming identical function classes. Features '
                     'use the exact padded input window with zero outside the window. Cropping a full-clip encoder '
                     'feature is not interchangeable at the three convolution boundary samples. Receipts bind this '
                     'context policy, X and encoder identities, dtype/shape, coordinates and feature hash. '
                     'No clean target enters the conditioning interface. Feature-cache integration, pinned-weight '
                     'cost/profile and F1 binding remain pending. No F0/F1 gate is opened. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    reconcile = Path('docs/v23/RECONCILE_v23.md')
    with reconcile.open('a') as stream:
        stream.write('\n## ' + receipt['utc'] + ' — W.3 encoder-X software prepared\n\n'
                     'Implementation is IN PROGRESS: separate 128-channel frozen-encoder tap, matched-capacity '
                     'projection and thirteen new Kaggle-only contracts prepared. No tests or model execution on Mac. '
                     'F1 training remains NOT STARTED and gated. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    progress('RESULT v23/W.3 encoder-X prepared, not tested; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 prepare matched encoder-X contracts',
               'Submit the unique encoder-x-check-v23 CPU certification on mnhcutephoomaique after re-entry. '
               'Preserve original W1/W2/Pareto collectors and CPU pair; native-dev I/O is running; F1/F2 gated.',
               [dest, folder, doc, reconcile, 'src/sonic_panel/fgd_encoder_x.py', 'tests/v23/test_fgd_encoder_x.py'])
    print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
