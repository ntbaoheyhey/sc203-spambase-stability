"""Bind collected JSON evidence for one Kaggle-only joint ownership plan."""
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
name = 'blend-plan-joint-v23'
dest = BASE.parent / 'v23/joint-request-plan-preparation-v1'
assert not dest.exists() and not (BASE / name).exists()
assert not any(name in row['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
parent = BASE / 'blend-score-f0-pq-contract-v23'
parent_meta = read(parent / 'spec.json')
assert subprocess.check_output(['git', 'show', 'HEAD:' + parent_meta['script']]) == Path(parent_meta['script']).read_bytes()
tree = ast.parse(Path(parent_meta['script']).read_text())
encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
render_parent = BASE / 'blend-render-01-v23'
spec = copy.deepcopy(read(render_parent / 'inputs.json'))
assert spec['account'] == 'lquangnhtt'
progress('PRE-STEP v23/joint Pareto request binding: authority=V change 2/W.6/5b; duplicate check=all 17 original blend renders, 38 original F0 score/render owners and six retained serial owners; no joint plan submission; account=lquangnhtt/CPU/GPU=0. Bind original metadata only; all request planning and seal audit runs on Kaggle, never local metrics or analysis.')
dest.mkdir(parents=True)
files, evidence = {}, {}
for target, body in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[target] = str(path)


def include(path, expected=None, committed=True):
    path = Path(path)
    digest = sha(path)
    if expected:
        assert digest == expected, path
    if committed:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    files[str(path)] = str(path)
    evidence[str(path)] = dict(path=str(path), sha256=digest)
    return evidence[str(path)]


spec['scoring_certificate'] = include(BASE / 'blend-score-contract-v23/collected-summary/blend-score-contracts/result.json')
spec['pq_certificate'] = include(parent / 'collected-summary/f0-pq-contracts/result.json')
cert = read(spec['scoring_certificate']['path'])
pq_cert = read(spec['pq_certificate']['path'])
assert cert['status'] == 'PASS_DISJOINT_BLEND_SCORING_CONTRACTS' and cert['tests'] == 14
assert pq_cert['status'] == 'PASS_F0_PQ_OWNERSHIP_CONTRACTS' and pq_cert['tests'] == 7
spec['orchestration_sources'] = cert['source_hashes']
spec['pq_source_hashes'] = pq_cert['source_hashes']
spec['offline_bootstrap'] = copy.deepcopy(payload['spec']['offline_bootstrap'])
spec['offline_bootstrap']['account'] = spec['account']
for field in ('manifest', 'ownership_plan', 'render_reservation', 'metadata_certification'):
    binding = spec[field]
    include(binding['path'], binding['sha256'])
reservation = read(spec['render_reservation']['path'])
spec['retained_serial'] = []
for owner_name in reservation['retained_owners']:
    folder = BASE / owner_name
    root = folder / 'collected/blend-frontier-scored'
    binding = dict(name=owner_name,
                   result=include(root / 'result.json'), metric_audit=include(root / 'metric-audit.json'),
                   collection=include(folder / 'metadata-collection.json'))
    audit = read(binding['metric_audit']['path'])
    members = {row['path']: row['sha256'] for row in read(binding['collection']['path'])['files']}
    for key in audit['new_request_results']:
        for leaf in ('intent.json', 'result.json', 'complete.json'):
            path = root.parent / key / leaf
            include(path, members[str(path)], committed=False)
    spec['retained_serial'].append(binding)
spec['blend_renders'] = []
for job in reservation['render_jobs']:
    matches = []
    for identity in BASE.glob('blend-render-*/submission.json'):
        folder = identity.parent
        if read(folder / 'inputs.json')['render_owner'] == job['name']:
            matches.append(folder)
    folder, = matches
    collection = read(include(folder / 'summary-collection.json')['path'])
    assert collection['status'] == 'COMPLETE'
    path = folder / 'collected-summary/blend-parallel-render/result.json'
    member, = [row for row in collection['files'] if row['path'] == str(path)]
    spec['blend_renders'].append(dict(owner=job['name'], folder=str(folder),
        ref=read(folder / 'submission.json')['ref'].removeprefix('/code/'),
        result=include(path, member['sha256'])))
spec['f0_owners'] = []
runtime = set()
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    for index in range(1, 20):
        folder = BASE / (first if index == 1 else arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')
        scorer = read(include(folder / 'inputs.json')['path'])
        collection = read(include(folder / 'summary-collection.json')['path'])
        assert collection['status'] == 'COMPLETE'
        root = folder / 'collected-summary' / (arm.lower() + '-f0-scored')
        binding = {key: include(root / filename) for key, filename in
                   [('result', 'result.json'), ('run_lock', 'run-lock.json'), ('metric_audit', 'metric-audit.json')]}
        rendering, = scorer['render_owners']
        render = include(rendering['result']['path'], rendering['result']['sha256'])
        render_folder = Path(render['path']).parents[2]
        runtime.add(read(binding['result']['path'])['metric_binding'])
        spec['f0_owners'].append(dict(**binding, arm=arm, render=render,
            checkpoint_sha256=scorer['checkpoint']['sha256'], pq_owner=render_folder.name,
            render_folder=str(render_folder), render_ref=read(render_folder / 'submission.json')['ref'].removeprefix('/code/')))
spec['metric_binding'], = runtime
worker = dest / 'joint_request_plan_worker_v23.py'
shutil.copyfile('.qa/v21/scripts/joint_request_plan_worker_v23.py', worker)
files[worker.name] = str(worker)
spec['planning_sources'] = {target: sha(path) for target, path in files.items() if target.endswith('.py')}
spec['evidence_pins'] = list(evidence.values())
entry = 'import time\nstarted=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom joint_request_plan_worker_v23 import main\nmain(bundle["spec"],started)'
folder = pack(name, spec['account'], files, entry, spec, timeout=7200,
              datasets=read(render_parent / 'spec.json')['datasets'])
receipt = dict(utc=utc(), status='PREPARED_JOINT_REQUEST_PLAN', documents=docs, folder=str(folder),
               script_bytes=(folder / 'run.py').stat().st_size, source_sha256=sha(worker),
               blend_owners=len(spec['blend_renders']), f0_owners=len(spec['f0_owners']),
               retained_serial=len(spec['retained_serial']), original_pins=len(evidence),
               metric_calls=0, local_planning_calls=0, local_tests=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/joint Pareto plan prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind joint F0 PQ and blend request plan',
           'Verify private inputs and submit the unique Kaggle-only joint planner. Original F0 gates continue. Collect and commit the plan freeze before any new blend or F0 PQ metric request.',
           [folder, dest / 'receipt.json', worker, dest / Path(__file__).name])
print(json.dumps(receipt), flush=True)
