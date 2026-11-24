"""Prepare a separate 11-test report audit certificate on Kaggle only."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import sys
import zlib
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/pareto-resume-report-contracts-v1'
name = 'blend-plan-resume-audit-v23'
assert not dest.exists() and not (BASE / name).exists()
parent = BASE / 'blend-plan-resume-check-v23'
meta = read(parent / 'spec.json')
script = Path(meta['script']).read_text()
assert sha(meta['script']) == meta['script_sha256']
encoded, = [n.args[0].value for n in ast.walk(ast.parse(script)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
progress('PRE-STEP v23/resumed Pareto report audit certification: authority=V change2/5c/W.6; duplicate check=original report cert retained and new changed audit certificate absent; account=lquangnhtt/CPU/GPU=0 planned. Eleven synthetic tests cover original seals, complete support, resumed inventory and forbidden overlap; no real score or local tests.')
dest.mkdir(parents=True)
files = {}
for target, body in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[target] = str(path)
for target, source in [('sonic_panel/pareto_seal_report.py', 'src/sonic_panel/pareto_seal_report.py'),
                       ('test_pareto_seal_report.py', 'tests/v23/test_pareto_seal_report.py')]:
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[target] = str(path)
worker = dest / 'package/resume_report_check.py'
worker.write_text('''import hashlib,json,unittest
from pathlib import Path
def main(spec):
    assert not Path('STOP').exists()
    for path,digest in spec['all_source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,path
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    out=Path('resume-report-contracts');out.mkdir(exist_ok=False)
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_pareto_seal_report'))
    passed=result.wasSuccessful() and result.testsRun==11
    value=dict(status='PASS_RESUMED_PARETO_REPORT' if passed else 'FAIL_RESUMED_PARETO_REPORT',tests=result.testsRun,errors=len(result.errors),failures=len(result.failures),source_hashes=spec['all_source_hashes'],metric_calls=0,model_calls=0,gpu_hours=0)
    (out/'result.json').write_text(json.dumps(value,indent=2)+'\\n')
    print(json.dumps(dict(status=value['status'],tests=result.testsRun)),flush=True)
    assert passed
''')
files[worker.name] = str(worker)
spec = copy.deepcopy(payload['spec'])
spec['all_source_hashes'] = {target: sha(path) for target, path in files.items()}
folder = pack(name, meta['account'], files, 'from resume_report_check import main\nmain(bundle["spec"])',
              spec, timeout=1800, datasets=meta['datasets'], kernels=[])
metadata = read(folder / 'spec.json')
metadata.update(ref=meta['account'] + '/sc203-v23-resume-audit', title='SC203 v23 resume audit')
(folder / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
record = dict(utc=utc(), folder=str(folder), status='PREPARED_RESUMED_PARETO_REPORT_CHECK',
              expected_tests=11, source_hashes=spec['all_source_hashes'], metric_calls=0, local_tests=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/resumed report audit prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare resumed Pareto report audit',
           'Submit this distinct metadata-audit certificate once after private input verification; collect the original resume certificate and preserve F0 gates.',
           [dest / 'receipt.json', dest / Path(__file__).name, folder, 'src/sonic_panel/pareto_seal_report.py', 'tests/v23/test_pareto_seal_report.py'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
