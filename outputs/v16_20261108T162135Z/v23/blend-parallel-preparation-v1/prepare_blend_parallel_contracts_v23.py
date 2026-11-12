"""Prepare Kaggle-only contracts and reserve the never-submitted serial suffix."""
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


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


documents = reenter()
dest = BASE.parent / 'v23/blend-parallel-preparation-v1'
name = 'blend-parallel-check-v23'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
parent = BASE / 'blend-dev-source-06-v22'
meta = read(pin(parent / 'spec.json')['path'])
spec = read(pin(parent / 'inputs.json')['path'])
assert meta['account'] == spec['account'] == 'lquangnhtt'
plan = read(pin(spec['ownership_plan']['path'])['path'])
manifest = read(pin(spec['manifest']['path'])['path'])
retained, untouched, identities = [], [], []
for job in plan['jobs']:
    folder = BASE / job['name']
    identity = folder / 'submission.json'
    if identity.exists():
        assert not untouched, 'Submitted serial owner after an unsubmitted gap'
        retained.append(job['name'])
        identities.append(pin(identity))
    else:
        assert not folder.exists(), 'Preserve any prepared or pending serial owner'
        untouched.append(job)
assert retained and untouched
progress('PRE-STEP v23/parallel Pareto transport: authority=V change 2/W.6/5b/5e; duplicate check=complete original serial prefix identities and untouched suffix folders/registry; account=lquangnhtt/CPU/GPU=0. Reserve only never-submitted sources, prepare ten synthetic contracts, preserve original numerical code. No local tests, rendering, metrics or statistics.')
dest.mkdir(parents=True)
groups = []
for job in untouched:
    if groups and groups[-1]['source_kernel_ref'] == job['source_kernel_ref'] and len(groups[-1]['sample_ids']) < 28:
        groups[-1]['sample_ids'].extend(job['sample_ids'])
    else:
        groups.append(dict(name='blend-render-' + format(len(groups)+1, '02d') + '-v23',
                           source_kernel_ref=job['source_kernel_ref'], sample_ids=list(job['sample_ids'])))
assert sum(len(j['sample_ids']) for j in groups) == len(untouched) * 7
reservation = dict(status='RESERVED_UNSUBMITTED_BLEND_SUFFIX', original_plan=spec['ownership_plan'],
                   manifest=spec['manifest'], retained_owners=retained, retained_submissions=identities,
                   render_jobs=groups, sources=len(untouched), samples=len(untouched)*7,
                   metric_calls=0, excludes_all_submitted_sources=True,
                   dispatch='RENDER_ONLY_THEN_FREEZE_GLOBAL_REQUEST_OWNERSHIP_BEFORE_SCORING')
(dest / 'reservation.json').write_text(json.dumps(reservation, indent=2) + '\n')
assert pin(meta['script'])['sha256'] == meta['script_sha256']
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == spec
package = dest / 'package'
files = {}
for key, body in payload['files'].items():
    path = package / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[key] = str(path)
parallel = {}
for target, source in [('sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_request_plan.py'),
                       ('sonic_panel/blend_parallel_render.py', 'src/sonic_panel/blend_parallel_render.py'),
                       ('test_blend_request_plan.py', 'tests/v23/test_blend_request_plan.py'),
                       ('test_blend_parallel_render.py', 'tests/v23/test_blend_parallel_render.py')]:
    path = package / target
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[target] = str(path)
    parallel[target] = sha(path)
worker = package / 'parallel_contracts.py'
worker.write_text('''import hashlib,io,json,time,unittest
from pathlib import Path

def main(spec):
    started=time.monotonic()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    for p,h in {**spec['source_hashes'],**spec['parallel_source_hashes']}.items():
        assert sha(p)==h,p
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account']==spec['account']
    output=Path('blend-parallel-contracts');output.mkdir(exist_ok=False)
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in
        ['test_blend_request_plan','test_blend_parallel_render'])
    log=io.StringIO()
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed=result.wasSuccessful() and result.testsRun==10
    receipt=dict(status='PASS_BLEND_PARALLEL_CONTRACTS' if passed else 'FAIL_BLEND_PARALLEL_CONTRACTS',
        tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        parallel_source_hashes=spec['parallel_source_hashes'],original_source_hashes=spec['source_hashes'],
        runtime=runtime['runtime'],target_account=spec['account'],metric_calls=0,model_calls=0,
        real_audio_used=False,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(receipt,indent=2)+'\\n')
    print(json.dumps(dict(status=receipt['status'],tests=result.testsRun)),flush=True)
    assert passed,'Preserve original contract failure'
''')
files[worker.name] = str(worker)
bound = dict(account=spec['account'], offline_bootstrap=spec['offline_bootstrap'],
             source_hashes=spec['source_hashes'], parallel_source_hashes=parallel)
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
         'from parallel_contracts import main\nmain(bundle["spec"])')
folder = pack(name, spec['account'], files, entry, bound, timeout=1800, datasets=meta['datasets'])
access = dict(jobs=[dict(account=spec['account'], folder=str(folder), source_refs=[], datasets=meta['datasets'])])
(dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
receipt = dict(utc=utc(), status='PREPARED_PARALLEL_CONTRACTS_AND_RESERVED_SUFFIX', documents=documents,
               folder=str(folder), retained_owners=retained, render_jobs=len(groups), sources=len(untouched),
               reservation=dict(path=str(dest / 'reservation.json'), sha256=sha(dest / 'reservation.json')),
               parallel_source_hashes=parallel, local_tests=0, local_audio_processing=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — suffix reserved; contracts pending\n\n'
        'Retain submitted serial owners ' + ', '.join(retained) + '. The remaining ' + str(len(untouched)) +
        ' sources are reserved for ' + str(len(groups)) + ' render-only jobs, each at most four sources and below 2 GB output. '
        'Do not dispatch another serial owner in this suffix. Rendering reuses the unchanged original waveform/export functions '
        'and baseline seal checks. No parallel scoring is authorized by this preparation until full request identity ownership '
        'and existing-seal reuse are verified and committed. Ten synthetic contracts will run only on Kaggle. Evidence: `' +
        str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/parallel transport prepared: retained=' + str(len(retained)) + ', reserved sources=' + str(len(untouched)) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reserve untouched Pareto suffix and prepare collision contracts',
    'Submit the unique Kaggle parallel contract check after private-input verification. Preserve six submitted blend owners and all F0 collectors. Only render the reserved suffix after contracts pass; freeze exact request ownership before parallel scoring.',
    [dest / 'receipt.json', dest / 'reservation.json', dest / 'access-plan.json', dest / Path(__file__).name,
     folder, doc, 'src/sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_parallel_render.py',
     'tests/v23/test_blend_request_plan.py', 'tests/v23/test_blend_parallel_render.py'])
print(json.dumps(dict(status=receipt['status'], folder=str(folder), access_plan=str(dest / 'access-plan.json'))), flush=True)
