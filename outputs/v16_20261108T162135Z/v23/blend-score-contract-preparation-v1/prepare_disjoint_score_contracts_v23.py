"""Prepare one Kaggle contract check for unique request execution; no local tests."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

documents = reenter()
name = 'blend-score-contract-v23'
dest = BASE.parent / 'v23/blend-score-contract-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
parent = BASE / 'blend-parallel-check-v23'
meta, old = (read(parent / n) for n in ('spec.json', 'inputs.json'))
for p in [parent / 'spec.json', parent / 'inputs.json', Path(meta['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
assert sha(meta['script']) == meta['script_sha256']
progress('PRE-STEP v23/disjoint score execution contracts: authority=V change 2/W.6/5b/5e; duplicate check=no contract owner or registry identity, all original scores/renders preserved; account=lquangnhtt/CPU/GPU=0. Prepare fourteen synthetic Kaggle tests for exact assigned requests, existing seals, partial intents, aliases and tampering. No local tests, audio or metrics.')
dest.mkdir(parents=True)
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == old
files = {}
for key, body in payload['files'].items():
    path = dest / 'package' / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[key] = str(path)
orchestration = {}
for target, source in [('sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_request_plan.py'),
                       ('sonic_panel/blend_parallel_score.py', 'src/sonic_panel/blend_parallel_score.py'),
                       ('test_blend_request_plan.py', 'tests/v23/test_blend_request_plan.py'),
                       ('test_blend_parallel_score.py', 'tests/v23/test_blend_parallel_score.py')]:
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[target] = str(path)
    orchestration[target] = sha(path)
worker = dest / 'package' / 'disjoint_contracts.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p,h in {**spec['source_hashes'],**spec['orchestration_sources']}.items():
        assert sha(p)==h,p
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account']==spec['account']
    output=Path('blend-score-contracts');output.mkdir(exist_ok=False)
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in
        ['test_blend_request_plan','test_blend_parallel_score'])
    log=io.StringIO()
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==14
    receipt=dict(status='PASS_DISJOINT_BLEND_SCORING_CONTRACTS' if passed else 'FAIL_DISJOINT_BLEND_SCORING_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['orchestration_sources'],original_source_hashes=spec['source_hashes'],
        runtime=runtime['runtime'],target_account=spec['account'],metric_calls=0,model_calls=0,
        real_audio_used=False,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original contract failure'
''')
files[worker.name] = str(worker)
spec = dict(account='lquangnhtt', offline_bootstrap=copy.deepcopy(old['offline_bootstrap']),
            source_hashes=old['source_hashes'], orchestration_sources=orchestration)
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
         'from disjoint_contracts import main\nmain(bundle["spec"])')
folder = pack(name, spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'])
receipt = dict(utc=utc(), status='PREPARED_DISJOINT_SCORE_CONTRACTS', documents=documents,
               folder=str(folder), expected_tests=14, original_source_hashes=spec['source_hashes'],
               orchestration_sources=orchestration, local_tests=0, metric_calls=0, gpu_hours=0,
               original_numerical_code_unchanged=True)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — unique request execution contracts prepared\n\n'
                 'Prepare fourteen Kaggle-only contracts covering exact request identity, single ownership across waveform aliases, original-seal exclusion, partial-intent refusal, waveform/reference tampering and produced-seal verification. Original metric implementations and fixed alpha grid remain unchanged. This does not dispatch scientific scores; the full frozen request inventory remains required. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/disjoint score contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare unique blend request execution contracts',
           'Verify and submit the one synthetic Kaggle contract owner; continue original F0 collection and reserved renders. Freeze full existing-seal inventory and exact request ownership before scientific scoring.',
           [dest / 'receipt.json', dest / Path(__file__).name, folder, doc,
            'src/sonic_panel/blend_parallel_score.py', 'tests/v23/test_blend_parallel_score.py'])
print(json.dumps(dict(status=receipt['status'], folder=str(folder))), flush=True)
