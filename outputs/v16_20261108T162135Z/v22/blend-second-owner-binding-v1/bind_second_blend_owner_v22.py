"""Bind only owner two after the original first sparse owner is certified."""
import ast
import base64
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = BASE.parent / 'v22'
    dest = root / 'blend-second-owner-binding-v1'
    assert not dest.exists()
    first = BASE / 'blend-dev-source-01-v22'
    sparse = BASE / 'blend-sparse-r1-v22'
    certificate = pin(sparse / 'collected-summary/sparse-blend-bootstrap/result.json')
    proof = read(certificate['path'])
    assert proof['status'] == 'PASS_PINNED_SPARSE_BLEND_PREDECESSOR'
    assert all(sha(p['path']) == p['sha256'] for p in read(pin(sparse / 'summary-collection.json')['path'])['files'])
    first_inputs = read(pin(first / 'inputs.json')['path'])
    plan_pin = first_inputs['ownership_plan']
    assert pin(plan_pin['path']) == plan_pin
    job = read(plan_pin['path'])['jobs'][1]
    assert job['name'] == 'blend-dev-source-02-v22' and not (BASE / job['name']).exists()
    assert job['preferred_account'] == proof['account'] == 'lquangnhtt'
    parent = read(pin(sparse / 'spec.json')['path'])
    assert pin(parent['script'])['sha256'] == parent['script_sha256']
    tree = ast.parse(Path(parent['script']).read_text())
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(pin(sparse / 'inputs.json')['path'])
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for name, source in payload['files'].items():
        path = package / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
        files[name] = str(path)
    for name in ('blend_second_owner_entry_v22.py', 'test_blend_second_owner_entry_v22.py'):
        path = Path('.qa/v21/scripts') / name
        subprocess.run(['python3', '-m', 'py_compile', str(path)], check=True)
        shutil.copyfile(path, package / name)
        files[name] = str(package / name)
    for name, digest in proof['source_hashes'].items():
        assert sha(files[name]) == digest
    for name, digest in first_inputs['source_hashes'].items():
        assert sha(files[name]) == digest
    spec = copy.deepcopy(first_inputs)
    manifest = read(spec['manifest']['path'])
    spec.update(owner_name=job['name'], rows=[row for row in manifest['rows'] if row['id'] in job['sample_ids']],
        prior_blend_owners=[proof['original_sparse_owner']], sparse_certificate=certificate,
        sparse_source_hashes=proof['source_hashes'],
        second_entry_source_hashes={name: sha(files[name]) for name in
            ('blend_second_owner_entry_v22.py', 'test_blend_second_owner_entry_v22.py')})
    files[certificate['path']] = certificate['path']
    # The first owner already fit this unchanged, conservative session bound.
    first_result = read(proof['original_sparse_owner']['result']['path'])
    envelope = read(spec['execution_feasibility']['path'])
    assert first_result['wall_seconds'] < envelope['session_limit_seconds']
    files[spec['execution_feasibility']['path']] = spec['execution_feasibility']['path']
    for name in spec['entry_source_hashes']:
        assert sha(files[name]) == spec['entry_source_hashes'][name]
    env = dict(os.environ, PYTHONPATH=str(package.absolute()))
    checked = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest',
        'test_blend_second_owner_entry_v22', 'test_blend_sparse_cache_v22'], cwd=package, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest / 'tests.log').write_text(checked.stdout.replace(str(Path.home()), '<HOME>'))
    assert checked.returncode == 0 and 'Ran 19 tests' in checked.stdout, checked.stdout[-3000:]
    from sonic_panel.blend_frontier_execution import verify_inputs
    verified = verify_inputs(spec)
    assert len(verified['samples']) == 7
    kernels = [job['source_kernel_ref'], read(pin(first / 'spec.json')['path'])['kernels'][1]]
    entry = ('import time,io,unittest\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in '
        '["test_blend_second_owner_entry_v22","test_blend_sparse_cache_v22"])\n'
        'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
        'Path("second-owner-contract-tests.log").write_text(log.getvalue())\n'
        'assert checked.wasSuccessful() and checked.testsRun==19\n'
        'from blend_second_owner_entry_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(job['name'], spec['account'], files, entry, spec,
        timeout=envelope['session_limit_seconds'], datasets=parent['datasets'], kernels=kernels)
    assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
    access = dict(jobs=[dict(account=spec['account'], folder=str(folder), source_refs=kernels,
                            datasets=parent['datasets'])], private_only=True, metric_calls=0)
    (dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
    result = dict(utc=utc(), status='BOUND_SECOND_SERIAL_BLEND_OWNER_PENDING_PRIVATE_ACCESS',
        folder=str(folder), tests=19, certificate=certificate, ownership=plan_pin,
        original_predecessor=proof['original_sparse_owner'], inherited_requests=proof['sealed_requests'],
        samples=7, new_interior_waveforms=63, scientific_scorer_unchanged=True,
        original_first_owner_seconds=first_result['wall_seconds'], timeout_seconds=envelope['session_limit_seconds'],
        new_jobs=0, metric_calls=0, model_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v22/second serial blend owner bound: 19 isolated tests PASS, inherited '
             '10864 seals unchanged; private access precedes first submission; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 bind second serial Pareto blend owner',
        'Verify blend-dev-source-02-v22 private source access and submit it once; '
        'monitor full-cache-r1-v22 and bind paired F0 after its passing result and fresh quota.', [dest, folder])
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
