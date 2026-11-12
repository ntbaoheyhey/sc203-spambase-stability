"""Prepare the one new input-adapter certificate; all tests run on Kaggle."""
import ast
import base64
import json
from pathlib import Path
import shutil
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

documents = reenter()
dest = BASE.parent / 'v23/pareto-report-inputs-v1'
name = 'blend-plan-report-inputs-v23'
assert not dest.exists() and not (BASE / name).exists()
parent = BASE / 'blend-plan-resume-audit-v23'
meta = read(parent / 'spec.json')
script = Path(meta['script']).read_text()
assert sha(meta['script']) == meta['script_sha256']
encoded, = [node.args[0].value for node in ast.walk(ast.parse(script))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
progress('PRE-STEP v23/Pareto report-input certificate: authority=V change2/W.6/5e; duplicate check=new eight-test adapter certificate absent, existing 11-test seal verifier reused unchanged; account=lquangnhtt/CPU/GPU=0 planned. Prepare only pinned code and synthetic tests, with direct wheel lookup; no local test, metric or scientific calculation.')
dest.mkdir(parents=True)
package = dest / 'package'
files = {}
for target in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']:
    path = package / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload['files'][target])
    files[target] = str(path)
for target, source in [
    ('sonic_panel/pareto_report_inputs.py', 'src/sonic_panel/pareto_report_inputs.py'),
    ('sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_request_plan.py'),
    ('test_pareto_report_inputs.py', 'tests/v23/test_pareto_report_inputs.py'),
]:
    path = package / target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[target] = str(path)
worker = package / 'report_inputs_check.py'
worker.write_text('''import hashlib,json,time,unittest
from pathlib import Path
def main(spec):
    assert not Path('STOP').exists()
    started=time.monotonic()
    print(json.dumps(dict(phase='REPORT_INPUT_PREFLIGHT')),flush=True)
    for path,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
    import offline_bootstrap_worker as bootstrap
    original=bootstrap.Path
    wheel=Path('/kaggle/input/datasets')/spec['wheel_dataset']/'offline-wheels.bin'
    assert wheel.is_file() and not wheel.is_symlink()
    class Root:
        def rglob(self,pattern):
            assert pattern=='offline-wheels.bin'
            return iter([wheel])
    bootstrap.Path=lambda value: Root() if value=='/kaggle/input' else original(value)
    try:
        bootstrap.main(spec['offline_bootstrap'])
    finally:
        bootstrap.Path=original
    out=Path('report-input-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_pareto_report_inputs'))
    passed=result.wasSuccessful() and result.testsRun==8
    value=dict(status='PASS_PARETO_REPORT_INPUTS' if passed else 'FAIL_PARETO_REPORT_INPUTS',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),source_hashes=spec['source_hashes'],metric_calls=0,model_calls=0,statistical_calls=0,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(value,indent=2)+'\\n')
    print(json.dumps(dict(status=value['status'],tests=result.testsRun)),flush=True)
    assert passed
''')
files[worker.name] = str(worker)
offline = dict(payload['spec']['offline_bootstrap'], account=meta['account'])
spec = dict(account=meta['account'], gpu=False, offline_bootstrap=offline,
            wheel_dataset='lquangnhtt/sc203-v21-pinned-metric-wheels-20261110',
            source_hashes={target: sha(path) for target, path in files.items()},
            purpose='Eight synthetic metadata-input contracts; zero scoring or analysis')
folder = pack(name, meta['account'], files,
              'from report_inputs_check import main\nmain(bundle["spec"])', spec,
              timeout=1800, datasets=[spec['wheel_dataset']], kernels=[])
packed = read(folder / 'spec.json')
packed.update(ref=meta['account'] + '/sc203-v23-report-input-check', title='SC203 v23 report input check')
(folder / 'spec.json').write_text(json.dumps(packed, indent=2) + '\n')
assert Path(packed['script']).stat().st_size < 1_000_000
receipt = dict(utc=utc(), status='PREPARED_PARETO_REPORT_INPUT_CERTIFICATE', documents=documents,
               folder=str(folder), source_hashes=spec['source_hashes'], expected_tests=8,
               metric_calls=0, local_tests=0, statistical_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/PARETO_REPORT_STATUS.md')
assert not report.exists()
report.write_text('# Full-support Pareto report preparation\n\n'
    'The original fixed-grid bootstrap and eleven-test seal-union implementation remain unchanged. '
    'The new input adapter binds original baseline endpoints/M1/B1-0, six retained serial blend owners, '
    'the frozen parallel request plan and both F0 oracle outputs to exact waveform/reference/runtime request identities. '
    'Its eight synthetic tests are prepared for Kaggle; no test, score or bootstrap runs on the Mac. '
    'All original score receipts and active F0 gates are retained.\n\n'
    'Final analysis requires every unique metric owner and complete 64-source, seven-variant support, '
    'raw result/intent/complete seal verification on Kaggle, and matching runtime/source hashes. '
    'The report does not open F1, replace either original F0 gate, select on dev or authorize a method switch. '
    'No Pareto result is claimed.\n\nEvidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/report-input adapter and eight Kaggle contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare exact full-report input contracts',
    'Verify private wheel input and submit the one new report-input certificate; keep collecting terminal original Pareto owners and preserve both F0 gates.',
    [dest / 'receipt.json', dest / Path(__file__).name, folder, report,
     'src/sonic_panel/pareto_report_inputs.py', 'tests/v23/test_pareto_report_inputs.py'])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
