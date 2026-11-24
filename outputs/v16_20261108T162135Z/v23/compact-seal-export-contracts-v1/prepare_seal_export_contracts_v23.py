"""Prepare seven Kaggle-only original-seal transport tests, with exact inputs."""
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

docs = reenter()
dest = BASE.parent / 'v23/compact-seal-export-contracts-v1'
name = 'blend-plan-seal-export-check-v23'
assert not dest.exists() and not (BASE / name).exists()
parent = BASE / 'blend-plan-report-inputs-v23'
meta = read(parent / 'spec.json')
script = Path(meta['script']).read_text()
assert sha(meta['script']) == meta['script_sha256']
encoded, = [n.args[0].value for n in ast.walk(ast.parse(script)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == read(parent / 'inputs.json')
prior = BASE / 'blend-plan-resume-audit-v23/collected/resume-report-contracts/result.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(prior)]) == prior.read_bytes()
proof = read(prior)
assert proof['status'] == 'PASS_RESUMED_PARETO_REPORT' and proof['tests'] == 11
assert proof['failures'] == proof['errors'] == 0
progress('PRE-STEP v23/seal-export certificate binding: authority=V change2/W.6/5e; duplicate check=new unique seven-test transport owner absent, original 11-test seal reader retained, active F0 gates and all scorers preserved; account=mnhcutephoomaique/CPU/GPU=0. No local test, metric, audio or statistics; immutable prior numerical modules are reused.')
dest.mkdir(parents=True)
files = {}
for target in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json'):
    p = dest / 'package' / target
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(payload['files'][target])
    files[target] = str(p)
for module in ('pareto_seal_export', 'pareto_seal_report', 'pareto_report_inputs', 'blend_request_plan', 'blend_frontier'):
    target = 'sonic_panel/' + module + '.py'
    source = Path('src') / target
    p = dest / 'package' / target
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, p)
    files[target] = str(p)
    if module in ('pareto_seal_report', 'blend_frontier'):
        assert sha(p) == proof['source_hashes'][target]
test = dest / 'package/test_pareto_seal_export.py'
shutil.copyfile('tests/v23/test_pareto_seal_export.py', test)
files[test.name] = str(test)
worker = dest / 'package/seal_export_check.py'
worker.write_text('''import hashlib,json,time,unittest
from pathlib import Path

def main(spec):
    assert not Path('STOP').exists()
    started=time.monotonic()
    for name,wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==wanted,name
    print(json.dumps(dict(phase='SEAL_EXPORT_PREFLIGHT')),flush=True)
    import offline_bootstrap_worker as bootstrap
    original=bootstrap.Path
    wheel=Path('/kaggle/input/datasets')/spec['wheel_dataset']/'offline-wheels.bin'
    assert wheel.is_file() and not wheel.is_symlink()
    class Root:
        def rglob(self,pattern):
            assert pattern=='offline-wheels.bin'
            return iter([wheel])
    bootstrap.Path=lambda value:Root() if value=='/kaggle/input' else original(value)
    try:
        bootstrap.main(spec['offline_bootstrap'])
    finally:
        bootstrap.Path=original
    out=Path('seal-export-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_pareto_seal_export'))
    passed=result.wasSuccessful() and result.testsRun==7
    receipt=dict(status='PASS_COMPACT_SEAL_EXPORT' if passed else 'FAIL_COMPACT_SEAL_EXPORT',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['source_hashes'],prior_certificate=spec['prior_certificate'],
        metric_calls=0,statistical_calls=0,gate_calls=0,model_calls=0,gpu_hours=0,
        real_audio_used=False,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed
''')
files[worker.name] = str(worker)
spec = dict(account='mnhcutephoomaique', gpu=False,
    offline_bootstrap=dict(payload['spec']['offline_bootstrap'], account='mnhcutephoomaique'),
    wheel_dataset=payload['spec']['wheel_dataset'],
    source_hashes={target: sha(path) for target, path in files.items()},
    prior_certificate=dict(path=str(prior), sha256=sha(prior)),
    purpose='Original raw-seal transport only; no metric or F0 gate execution')
folder = pack(name, spec['account'], files,
              'from seal_export_check import main\nmain(bundle["spec"])', spec,
              timeout=1800, datasets=[spec['wheel_dataset']], kernels=[])
packed = read(folder / 'spec.json')
packed.update(ref=spec['account'] + '/sc203-v23-seal-export-check', title='SC203 v23 seal export check')
(folder / 'spec.json').write_text(json.dumps(packed, indent=2) + '\n')
assert Path(packed['script']).stat().st_size < 1_000_000
record = dict(utc=utc(), status='PREPARED_COMPACT_SEAL_EXPORT_CONTRACTS', documents=docs,
    folder=str(folder), source_hashes=spec['source_hashes'], expected_tests=7,
    prior_certificate=spec['prior_certificate'], metric_calls=0, statistical_calls=0,
    gate_calls=0, local_tests=0, gpu_hours=0, numerical_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/PARETO_REPORT_STATUS.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — compact original seals prepared\n\n'
        'Seven synthetic Kaggle-only checks cover exact owner paths, wrong report/checkpoint '
        'pins, unowned or duplicated requests, changed raw result bytes, incomplete unions '
        'and preservation of partial evidence. The eleven-test seal reader and all numerical '
        'functions remain byte-identical. This prepares transport of sealed metadata for '
        'the Pareto report; it does not repeat either running F0 gate or any score. '
        'Remote certification, complete metadata audit and exact original-owner bindings '
        'remain required. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/compact original-seal contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare compact original-seal transport contracts',
    'Verify and submit the unique seven-test Kaggle certificate. Monitor metadata recovery and original F0/Pareto jobs; submit the five owner-local prepared scorers only as verified sirvesta128 CPU capacity becomes free.',
    [dest / 'receipt.json', dest / Path(__file__).name, worker, folder, doc,
     'src/sonic_panel/pareto_seal_export.py', 'tests/v23/test_pareto_seal_export.py'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder))))
