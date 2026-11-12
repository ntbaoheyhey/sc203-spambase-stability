"""Bind one next registered whole-source owner after all predecessor collections."""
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

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    parent_folder = BASE / 'blend-dev-source-02-v22'
    template = read(pin(parent_folder / 'inputs.json')['path'])
    plan_pin = template['ownership_plan']
    assert pin(plan_pin['path']) == plan_pin
    plan = read(plan_pin['path'])
    todo = [job for job in plan['jobs'] if not (BASE / job['name'] / 'metadata-collection.json').exists()]
    assert todo, 'All owners already collected'
    job = todo[0]
    index = [row['name'] for row in plan['jobs']].index(job['name'])
    assert index >= 2 and not (BASE / job['name']).exists(), 'Never rebind an existing owner'
    assert not any(row['ref'].split('/')[1] == 'sc203-v20-' + job['name'] + '-20261110'
                   for row in read(BASE / 'kaggle-runs.json')['runs'])
    dest = BASE.parent / 'v22' / (job['name'] + '-binding-v1')
    assert not dest.exists()
    parent = read(pin(parent_folder / 'spec.json')['path'])
    assert pin(parent['script'])['sha256'] == parent['script_sha256']
    tree = ast.parse(Path(parent['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == template
    progress('PRE-STEP v22/next serial Pareto binding: authority=v22 V change 2 and 5b/5e; '
             'duplicate check=first uncollected registered owner, no existing folder or registry identity, '
             'all earlier owners collected; account=lquangnhtt/CPU/GPU=0. Preserve every source and scientific '
             'scorer; extend only sparse original-seal transport to the complete predecessor chain.')
    dest.mkdir(parents=True, exist_ok=False)
    package = dest / 'package'
    files = {}
    for name, body in payload['files'].items():
        path = package / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[name] = str(path)
    for name in ('blend_serial_owner_entry_v22.py', 'test_blend_serial_owner_entry_v22.py'):
        source = Path('.qa/v21/scripts') / name
        subprocess.run(['python3', '-m', 'py_compile', str(source)], check=True)
        shutil.copyfile(source, package / name)
        files[name] = str(package / name)
    predecessors, counts = [], []
    for previous in plan['jobs'][:index]:
        folder = BASE / previous['name']
        collection_pin = pin(folder / 'metadata-collection.json')
        collection = read(collection_pin['path'])
        assert collection['status'] == 'COMPLETE'
        owner = dict(collection=collection_pin)
        for key, filename in [('result', 'result.json'), ('run_lock', 'run-lock.json'),
                              ('metric_audit', 'metric-audit.json')]:
            item, = [p for p in collection['files']
                     if p['path'].endswith('/blend-frontier-scored/' + filename)]
            owner[key] = dict(path=item['path'], sha256=item['sha256'])
        values = {key: read(owner[key]['path']) for key in ('result', 'run_lock', 'metric_audit')}
        audit = values['metric_audit']
        assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
        assert values['result']['owner_name'] == previous['name']
        assert values['result']['ownership_plan_sha256'] == plan_pin['sha256']
        predecessors.append(owner)
        counts.append(dict(owner=previous['name'], sealed_requests=audit['sealed_requests'],
                           wall_seconds=values['result']['wall_seconds']))
        files[collection_pin['path']] = collection_pin['path']
        for member in read(collection_pin['path'])['files']:
            assert pin(member['path'])['sha256'] == member['sha256']
            files[member['path']] = member['path']
    spec = copy.deepcopy(template)
    manifest = read(spec['manifest']['path'])
    spec.update(owner_name=job['name'], rows=[r for r in manifest['rows'] if r['id'] in job['sample_ids']],
                prior_blend_owners=predecessors,
                serial_entry_source_hashes={n: sha(files[n]) for n in
                    ('blend_serial_owner_entry_v22.py', 'test_blend_serial_owner_entry_v22.py')})
    proof = read(pin(spec['sparse_certificate']['path'])['path'])
    assert proof['original_sparse_owner'] == predecessors[0]
    assert proof['source_hashes'] == spec['sparse_source_hashes']
    for name, digest in {**spec['source_hashes'], **spec['sparse_source_hashes'], **spec['entry_source_hashes']}.items():
        assert sha(files[name]) == digest, name
    assert len(spec['rows']) == 7 and {row['id'] for row in spec['rows']} == set(job['sample_ids'])
    assert len({row['source_id'] for row in spec['rows']}) == 1
    assert all(row['official_split'] == 'train' and row['role'] == 'fgd-dev' for row in spec['rows'])
    envelope = read(spec['execution_feasibility']['path'])
    assert all(row['wall_seconds'] < envelope['session_limit_seconds'] for row in counts)
    kernels = [job['source_kernel_ref'], parent['kernels'][1]]
    assert len(kernels) == len(set(kernels))
    entry = ('import time,io,unittest\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in '
        '["test_blend_serial_owner_entry_v22","test_blend_sparse_cache_v22"])\n'
        'log=io.StringIO()\nchecked=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)\n'
        'Path("serial-owner-contract-tests.log").write_text(log.getvalue())\n'
        'assert checked.wasSuccessful() and checked.testsRun==20\n'
        'from blend_serial_owner_entry_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(job['name'], spec['account'], files, entry, spec,
                  timeout=envelope['session_limit_seconds'], datasets=parent['datasets'], kernels=kernels)
    assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
    access = dict(jobs=[dict(account=spec['account'], folder=str(folder), source_refs=kernels,
                            datasets=parent['datasets'])], private_only=True, metric_calls=0)
    (dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
    record = dict(utc=utc(), status='BOUND_NEXT_SERIAL_BLEND_PENDING_PRIVATE_ACCESS',
        folder=str(folder), local_tests=0, remote_tests_required_before_scoring=20,
        local_numerical_analysis=0, certificate=spec['sparse_certificate'], ownership=plan_pin,
        predecessors=predecessors, predecessor_counts=counts, inherited_requests=counts[-1]['sealed_requests'],
        samples=7, new_interior_waveforms=63, scientific_scorer_unchanged=True,
        timeout_seconds=envelope['session_limit_seconds'], new_jobs=0, metric_calls=0, model_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/next serial Pareto bound: 20 contracts scheduled on Kaggle before scoring; '
             'Mac serialized original code/JSON only, all prior seals retained; evidence='
             + str(dest / 'receipt.json'))
    checkpoint('v22 bind next serial Pareto owner ' + job['name'],
               'Verify the new owner private inputs and submit once; collect sole F0 transport certification '
               'and monitor original paired pilots, without new selection or duplicate requests.',
               [dest / 'receipt.json', dest / 'access-plan.json',
                dest / Path(__file__).name, package / 'blend_serial_owner_entry_v22.py',
                package / 'test_blend_serial_owner_entry_v22.py', folder])
    print(json.dumps(dict(folder=str(folder), access_plan=str(dest / 'access-plan.json'))), flush=True)


if __name__ == '__main__':
    main()
