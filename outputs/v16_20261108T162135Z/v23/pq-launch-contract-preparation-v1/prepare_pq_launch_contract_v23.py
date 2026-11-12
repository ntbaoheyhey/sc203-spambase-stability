"""Bind the inherited PQ launcher to one Kaggle-only contract job."""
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
name = 'blend-score-pq-launch-check-v23'
dest = BASE.parent / 'v23/pq-launch-contract-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
parent = BASE / 'blend-score-f0-pq-contract-v23'
meta, original = (read(parent / n) for n in ('spec.json', 'inputs.json'))
for path in [parent / 'spec.json', parent / 'inputs.json', Path(meta['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
certificate = parent / 'collected-summary/f0-pq-contracts/result.json'
assert read(certificate)['status'] == 'PASS_F0_PQ_OWNERSHIP_CONTRACTS'
progress('PRE-STEP v23/PQ launcher certification: authority=V change 2/W.6/5b; duplicate check=existing seven-test ownership certificate and no launch-check identity or scientific PQ submission; account=aajayagh/CPU/GPU=0. Preserve inherited launcher and test edits; bind five additional Kaggle-only execution contracts. No local tests or scoring.')
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == original
dest.mkdir(parents=True)
files = {}
for target, text in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    files[target] = str(path)
sources = {}
for target, source in [('sonic_panel/f0_pq_execution.py', 'src/sonic_panel/f0_pq_execution.py'),
                       ('test_f0_pq_execution.py', 'tests/v23/test_f0_pq_execution.py')]:
    path = dest / 'package' / target
    shutil.copyfile(source, path)
    files[target] = str(path)
    sources[target] = sha(path)
worker = dest / 'package/pq_launch_contracts.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    for path,wanted in {**spec['source_hashes'],**spec['orchestration_sources'],**spec['pq_source_hashes'],**spec['pq_execution_sources']}.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==wanted,path
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account']==spec['account']
    out=Path('f0-pq-launch-contracts');out.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromName('test_f0_pq_execution')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==5
    receipt=dict(status='PASS_F0_PQ_LAUNCH_CONTRACTS' if passed else 'FAIL_F0_PQ_LAUNCH_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['pq_execution_sources'],original_source_hashes=spec['source_hashes'],
        ownership_source_hashes=spec['pq_source_hashes'],runtime=runtime['runtime'],
        account=spec['account'],metric_calls=0,model_calls=0,gpu_hours=0,real_audio_used=False,
        wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original synthetic contract failure'
''')
files[worker.name] = str(worker)
spec = copy.deepcopy(original)
spec['pq_execution_sources'] = sources
entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom pq_launch_contracts import main\nmain(bundle["spec"])'
folder = pack(name, spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'])
record = dict(utc=utc(), status='PREPARED_F0_PQ_LAUNCH_CONTRACTS', documents=docs,
    folder=str(folder), source_hashes=sources, tests_expected=5,
    original_ownership_certificate=dict(path=str(certificate), sha256=sha(certificate)),
    local_test_calls=0, scientific_metric_calls=0, gpu_hours=0, gate_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — supplemental PQ launcher prepared\n\n'
        'The inherited launcher requests only PQ keys assigned by the frozen joint plan. Existing Mel-SSIM, KL and ViSQOL seals remain unchanged. Five new Kaggle contracts check both original render schemas, reused-key exclusion, arm/runtime/source identity, waveform and request tampering, and refusal of existing outputs or GPU scoring. No local test or scientific score ran. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — continuation after inherited summary\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R, W.1 replay, W.2 cache, W.3 research/contracts/profile | DONE | Original evidence retained; no rerun. |\n'
        '| Matched F0 training and 38 score collections | DONE | Original 77-step CPU pair and 19 partitions per arm. |\n'
        '| F0 independent gate analysis | IN PROGRESS | Original sirvesta128 jobs retained; read-only observation at 07:30Z. |\n'
        '| Six serial blend owners, 17 renders, three JSON fragments | DONE | Prior collections and hashes retained. |\n'
        '| Joint request ownership | IN PROGRESS | Original r2 owner observed RUNNING at 07:31Z; no resubmit. |\n'
        '| Supplemental PQ execution certificate | IN PROGRESS | Five-test bundle prepared; existing seven-test ownership certificate reused. |\n'
        '| Remaining blend/PQ scoring and Pareto | NOT STARTED | Requires joint freeze and passing execution certificate. |\n'
        '| F1/G-F1, V.6 switch, F2 | NOT STARTED | Independent unchanged F0 gates still apply. |\n\n'
        'No authorization entry repeated. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/PQ launcher certification prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare original F0 PQ launch contracts',
    'Verify private inputs and submit the unique five-test PQ launcher certificate. Collect original F0 gates and joint-plan r2 when terminal; freeze ownership before new PQ/blend requests. F1/F2 remain gated.',
    [dest / 'receipt.json', dest / Path(__file__).name, folder, doc, reconcile,
     'src/sonic_panel/f0_pq_execution.py', 'tests/v23/test_f0_pq_execution.py'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
