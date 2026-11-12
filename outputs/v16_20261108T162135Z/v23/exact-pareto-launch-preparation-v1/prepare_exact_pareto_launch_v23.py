"""Certify exact-path Pareto launchers on Kaggle; never run local science."""
import ast
import base64
import copy
import hashlib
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
dest = BASE.parent / 'v23/exact-pareto-launch-preparation-v1'
name = 'blend-plan-exact-launch-v23'
assert not dest.exists() and not (BASE / name).exists()
software = BASE / 'blend-plan-exact-contract-v23'
software_result = pin(software / 'collected/exact-mount-contracts/result.json')
certificate = read(software_result['path'])
assert certificate['status'] == 'PASS_BOUNDED_EXACT_MOUNT_CONTRACTS'
assert certificate['tests'] == 8 and certificate['failures'] == certificate['errors'] == 0
parent = BASE / 'blend-score-pq-launch-check-v23'
meta = read(pin(parent / 'spec.json')['path'])
original = read(pin(parent / 'inputs.json')['path'])
text = Path(pin(meta['script'])['path']).read_text()
encoded, = [n.args[0].value for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == original
probe = BASE / 'blend-plan-mount-direct-r1-v23'
probe_inputs = read(pin(probe / 'inputs.json')['path'])
probe_meta = read(pin(probe / 'spec.json')['path'])
progress('PRE-STEP v23/exact Pareto launcher validation: authority=W.6/5e/fix-1; duplicate check=original F0 gates and direct probe retained, no exact-launch identity or scorer recovery; account=lquangnhtt/CPU/GPU=0 planned. The eight pure metadata tests passed. Prepare full pinned-runtime regression and actual exact-report/wheel checks without traversing notebook trees. Numerical functions and frozen request identities remain unchanged; no local tests, metrics or audio.')
dest.mkdir(parents=True)
files = {}
for target, body in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[target] = str(path)

module = BASE.parent / 'v23/exact-mount-contract-preparation-v1/pareto_exact_mount.py'
test = module.with_name('test_pareto_exact_mount.py')
assert sha(pin(module)['path']) == certificate['source_hashes'][module.name]
files['pareto_exact_mount.py'] = str(module)
files['test_pareto_exact_mount.py'] = str(test)
changes = []
for target, pattern in [
    ('sonic_panel/blend_parallel_score.py', "'blend-parallel-render/result.json'"),
    ('sonic_panel/f0_pq_execution.py', "spec['arm'].lower() + '-f0-rendered/result.json'")]:
    path = Path(files[target])
    before = path.read_text()
    old = "    matches = [p for p in Path(input_root).rglob(" + pattern + ")\n               if sha256_file(p) == spec['render_result']['sha256']]"
    directory = "'blend-parallel-render'" if 'blend_parallel' in target else "spec['arm'].lower() + '-f0-rendered'"
    new = ("    from pareto_exact_mount import exact_report\n"
           "    matches = [exact_report(input_root, spec['exact_mount']['owner_ref'],\n"
           "                            " + directory + ", spec['render_result']['sha256'])]")
    assert before.count(old) == 1
    path.write_text(before.replace(old, new))
    # Only the transport expression changes. All functions that assign or
    # execute metrics are byte-identical to the previously certified source.
    assert path.read_text().replace(new, old) == before
    changes.append(dict(path=target, original_sha256=hashlib.sha256(before.encode()).hexdigest(),
                        changed_sha256=sha(path), original_expression=old, new_expression=new))

worker = dest / 'package/exact_pareto_launch_worker.py'
worker.write_text('''import hashlib,json,time,unittest
from pathlib import Path
from pareto_exact_mount import exact_report

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b''):h.update(block)
    return h.hexdigest()

def main(spec,started):
    out=Path('exact-launch-contracts')
    assert not Path('STOP').exists()
    for path,expected in spec['all_source_hashes'].items():assert digest(path)==expected,path
    observations=[]
    for binding in spec['renders']:
        p=exact_report('/kaggle/input',binding['ref'],binding['report_directory'],binding['sha256'])
        row=dict(binding,path=str(p),status='VERIFIED_EXACT_ORIGINAL_REPORT')
        observations.append(row)
        print(json.dumps(row),flush=True)
    owner,slug=spec['wheel_dataset'].split('/')
    candidates=[Path('/kaggle/input/datasets')/owner/slug/'offline-wheels.bin',Path('/kaggle/input')/slug/'offline-wheels.bin']
    candidates=[p for p in candidates if p.is_file() and not p.is_symlink()]
    assert len(candidates)==1,'Exactly one original wheel mount required'
    wheel=candidates[0]
    assert wheel.stat().st_size==spec['offline_bootstrap']['archive_size']
    assert digest(wheel)==spec['offline_bootstrap']['archive_sha256']
    # Give the byte-identical original bootstrap an isolated view of its
    # sole pinned archive, so it cannot traverse unrelated notebook outputs.
    import offline_bootstrap_worker as bootstrap
    original_path=bootstrap.Path
    class ExactWheelRoot:
        def rglob(self,pattern):
            assert pattern=='offline-wheels.bin'
            return iter([wheel])
    def bounded_path(value):
        return ExactWheelRoot() if value=='/kaggle/input' else original_path(value)
    bootstrap.Path=bounded_path
    try:bootstrap.main(spec['offline_bootstrap'])
    finally:bootstrap.Path=original_path
    runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
    out.mkdir(exist_ok=False)
    suites=['test_blend_request_plan','test_blend_parallel_score','test_f0_pq_ownership','test_f0_pq_execution','test_pareto_exact_mount']
    with (out/'tests.log').open('x') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in suites))
    passed=result.wasSuccessful() and result.testsRun==34
    value=dict(status='PASS_EXACT_PARETO_LAUNCH' if passed else 'FAIL_EXACT_PARETO_LAUNCH',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        source_hashes=spec['all_source_hashes'],original_source_hashes=spec['source_hashes'],orchestration_sources=spec['orchestration_sources'],pq_source_hashes=spec['pq_source_hashes'],pq_execution_sources=spec['pq_execution_sources'],
        runtime=runtime['runtime'],account=spec['account'],observations=observations,wheel_sha256=digest(wheel),wheel_bytes=wheel.stat().st_size,
        numerical_function_changes=0,metric_calls=0,model_calls=0,audio_calls=0,statistical_calls=0,gpu_hours=0,wall_seconds=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(value,indent=2)+'\\n')
    # Preserve existing certificate schemas for the isolated transport edit.
    for directory,report in [
        ('blend-score-contracts',dict(status='PASS_DISJOINT_BLEND_SCORING_CONTRACTS',source_hashes=spec['orchestration_sources'],original_source_hashes=spec['source_hashes'])),
        ('f0-pq-launch-contracts',dict(status='PASS_F0_PQ_LAUNCH_CONTRACTS',source_hashes=spec['pq_execution_sources']))]:
        if passed:
            p=out/directory;p.mkdir();report.update(exact_launch_status=value['status'],tests=result.testsRun,failures=0,errors=0,runtime=runtime['runtime'])
            (p/'result.json').write_text(json.dumps(report,indent=2)+'\\n')
    print(json.dumps(dict(status=value['status'],tests=result.testsRun,wall_seconds=value['wall_seconds'])),flush=True)
    assert passed,'Preserve exact-launch failure before any recovery'
''')
files[worker.name] = str(worker)
spec = copy.deepcopy(original)
spec['account'] = 'lquangnhtt'
spec['offline_bootstrap']['account'] = spec['account']
for field in ('orchestration_sources', 'pq_execution_sources'):
    for path in spec[field]:
        spec[field][path] = sha(files[path])
spec.update(renders=probe_inputs['renders'], wheel_dataset=probe_inputs['wheel_dataset'],
            all_source_hashes={path: sha(source) for path, source in files.items()},
            prior_software_certificate=software_result)
entry = 'import time\nstarted=time.monotonic()\nfrom exact_pareto_launch_worker import main\nmain(bundle["spec"],started)'
folder = pack(name, spec['account'], files, entry, spec, timeout=3600,
              datasets=probe_meta['datasets'], kernels=probe_meta['kernels'])
record = dict(utc=utc(), status='PREPARED_EXACT_PARETO_LAUNCH_VALIDATION', documents=documents,
              folder=str(folder), software_certificate=software_result, changes=changes,
              all_source_hashes=spec['all_source_hashes'], local_tests=0, metric_calls=0, new_jobs=0,
              gpu_hours=0, original_direct_probe_preserved=True,
              rationale='Distinct validation of new no-traversal launch integration; original active recursive probe is not interrupted or resubmitted. Recovery remains blocked until this real-mount and full-runtime certificate passes.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/exact Pareto launcher validation prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare exact Pareto launch validation',
           'Verify private inputs and submit the new exact-launch certificate once; preserve original F0 gates/direct probe. No scorer recovery before the real-mount and runtime checks pass.',
           [dest/'receipt.json', dest/Path(__file__).name, folder])
print(json.dumps(dict(status=record['status'],folder=str(folder))),flush=True)
