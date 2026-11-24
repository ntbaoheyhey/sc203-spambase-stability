"""Package new seal-union/report contracts for Kaggle; no local execution."""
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

docs = reenter()
dest = BASE.parent / 'v23/pareto-report-contract-preparation-v1'
name = 'blend-plan-report-check-v23'
assert not dest.exists() and not (BASE / name).exists()
parent = BASE / 'blend-score-pq-launch-check-v23'
meta, original = (read(parent / n) for n in ('spec.json', 'inputs.json'))
for path in [parent / 'spec.json', parent / 'inputs.json', Path(meta['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
progress('PRE-STEP v23/Pareto seal-report contract binding: authority=V change 2/W.6/5b; duplicate check=no report-check folder or registry identity and immutable original 14/7/5 certificates retained; account=mnhcutephoomaique/CPU/GPU=0. Package nine synthetic integrity contracts only; no local test or scientific analysis.')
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
new_sources = {}
for target, source in [('sonic_panel/pareto_seal_report.py', 'src/sonic_panel/pareto_seal_report.py'),
                       ('test_pareto_seal_report.py', 'tests/v23/test_pareto_seal_report.py')]:
    path = dest / 'package' / target
    shutil.copyfile(source, path)
    files[target] = str(path)
    new_sources[target] = sha(path)
for target, source in [('sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_request_plan.py'),
                       ('sonic_panel/blend_frontier.py', 'src/sonic_panel/blend_frontier.py')]:
    assert target in files and sha(files[target]) == sha(source), 'Preserve existing numerical source'
worker = dest / 'package/pareto_report_contracts.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    for path,wanted in {**spec['source_hashes'],**spec['orchestration_sources'],**spec['pq_source_hashes'],**spec['pq_execution_sources'],**spec['report_sources']}.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==wanted,path
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account']==spec['account']
    out=Path('pareto-report-contracts');out.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.defaultTestLoader.loadTestsFromName('test_pareto_seal_report')
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==9
    receipt=dict(status='PASS_PARETO_REPORT_CONTRACTS' if passed else 'FAIL_PARETO_REPORT_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['report_sources'],original_source_hashes=spec['source_hashes'],
        runtime=runtime['runtime'],account=spec['account'],metric_calls=0,model_calls=0,
        statistical_calls=0,gpu_hours=0,real_audio_used=False,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original report contract failure'
''')
files[worker.name] = str(worker)
spec = copy.deepcopy(original)
spec['account'] = 'mnhcutephoomaique'
spec['offline_bootstrap']['target_account'] = spec['account']
spec['report_sources'] = new_sources
entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom pareto_report_contracts import main\nmain(bundle["spec"])'
folder = pack(name, spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'])
record = dict(utc=utc(), status='PREPARED_PARETO_REPORT_CONTRACTS', documents=docs,
              folder=str(folder), report_sources=new_sources, tests_expected=9,
              local_test_calls=0, metric_calls=0, statistical_calls=0, gpu_hours=0,
              scientific_recipe_changes=0, endpoint_rescoring=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
for helper in ('dispatch_frozen_pareto_wave_v23.py', 'submit_unique_pareto_v23.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / helper, dest / helper)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — final seal/report integration prepared\n\n'
        'Nine Kaggle-only contracts cover raw seal bytes, reused aliases, missing or unknown requests, '
        'partial/unsafe inputs, complete source clusters, refusal before statistics on incomplete support, '
        'duplicate cells, changed waveform/runtime/metadata, and exact new-owner audits. '
        'The existing bootstrap and adjacent-alpha comparison remain unchanged. No local test, statistic, '
        'audio or score ran. Actual full-report input binding and the Kaggle certificate remain required. '
        'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/Pareto report contracts prepared; evidence=' + str(dest / 'receipt.json') +
         '. Local dispatcher repair: accepted new identities are conservatively counted active before their first poll; '
         'missing latest-status and a corrected local indentation error occurred before any PQ submit. '
         'All original identities, intents and scientific recipes preserved.')
checkpoint('v23 prepare sealed Pareto report contracts',
           'Continue only frozen unsubmitted PQ/blend owners in free CPU slots. Verify private inputs and submit the unique report contract job; collect original F0 gates when terminal. Bind full Pareto report only after complete seal audits.',
           [dest / 'receipt.json', dest / Path(__file__).name, dest / 'dispatch_frozen_pareto_wave_v23.py',
            dest / 'submit_unique_pareto_v23.py', folder, doc,
            'src/sonic_panel/pareto_seal_report.py', 'tests/v23/test_pareto_seal_report.py'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
