"""Prepare seven Kaggle-only supplemental PQ ownership contracts."""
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
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from pack_job import BASE, pack

docs = reenter()
name = 'blend-score-f0-pq-contract-v23'
dest = BASE.parent / 'v23/f0-pq-contract-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
parent = BASE / 'blend-score-contract-v23'
meta, original = (read(parent / n) for n in ('spec.json', 'inputs.json'))
assert subprocess.check_output(['git', 'show', 'HEAD:' + meta['script']]) == Path(meta['script']).read_bytes()
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == original
progress('PRE-STEP v23/F0 supplemental PQ contract binding: authority=V change 2/W.6/5b; duplicate check=unique new contract name, no submission/registry identity; account=aajayagh/CPU/GPU=0. Seven synthetic tests only; no local test execution, no scientific score or gate change.')
dest.mkdir(parents=True)
files = {}
for target, text in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    files[target] = str(path)
new_sources = {}
for target, source in [('sonic_panel/f0_pq_ownership.py', 'src/sonic_panel/f0_pq_ownership.py'),
                       ('test_f0_pq_ownership.py', 'tests/v23/test_f0_pq_ownership.py')]:
    path = dest / 'package' / target
    shutil.copyfile(source, path)
    files[target] = str(path)
    new_sources[target] = sha(path)
worker = dest / 'package/f0_pq_contracts.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    for path,wanted in {**spec['source_hashes'],**spec['orchestration_sources'],**spec['pq_source_hashes']}.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==wanted,path
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account']==spec['account']
    out=Path('f0-pq-contracts');out.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromName('test_f0_pq_ownership')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==7
    receipt=dict(status='PASS_F0_PQ_OWNERSHIP_CONTRACTS' if passed else 'FAIL_F0_PQ_OWNERSHIP_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['pq_source_hashes'],original_source_hashes=spec['source_hashes'],
        orchestration_sources=spec['orchestration_sources'],runtime=runtime['runtime'],
        account=spec['account'],metric_calls=0,model_calls=0,gpu_hours=0,real_audio_used=False,
        wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original synthetic contract failure'
''')
files[worker.name] = str(worker)
spec = copy.deepcopy(original)
spec['account'] = 'aajayagh'
spec['offline_bootstrap']['account'] = spec['account']
spec['pq_source_hashes'] = new_sources
entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom f0_pq_contracts import main\nmain(bundle["spec"])'
folder = pack(name, spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'])
record = dict(utc=utc(), status='PREPARED_F0_PQ_OWNERSHIP_CONTRACTS', documents=docs,
    folder=str(folder), source_hashes=new_sources, tests_expected=7,
    local_test_calls=0, scientific_metric_calls=0, gpu_hours=0, gate_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — supplemental F0 PQ ownership prepared\n\n'
        'The fixed F0 cheap/ViSQOL scores are retained. Supplemental PQ uses only the original final FGD oracle and DFT waveform bytes. Its shared plan reuses existing seals and planned blend PQ keys; repeated F0 waveforms receive a single new owner. Seven Kaggle-only contracts cover these collisions, complete train-dev support, immutable runtime/waveforms, incomplete-intent refusal and produced seals. No scientific score or gate changes occur here. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/F0 supplemental PQ contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare supplemental F0 PQ ownership contracts',
    'Verify and submit the unique seven-test CPU contract. Continue original F0 gates and original blend collections; freeze a joint unique request plan before any new PQ or blend scoring.',
    [dest / 'receipt.json', dest / Path(__file__).name, folder, doc,
     'src/sonic_panel/f0_pq_ownership.py', 'tests/v23/test_f0_pq_ownership.py'])
print(json.dumps(record), flush=True)
