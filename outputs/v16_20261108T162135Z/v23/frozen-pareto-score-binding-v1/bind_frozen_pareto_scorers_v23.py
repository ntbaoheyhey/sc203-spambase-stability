"""Serialize unique original request owners; scientific work stays on Kaggle."""
import ast
import base64
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

docs = reenter()
dest = BASE.parent / 'v23/frozen-pareto-score-binding-v1'
assert not (dest / 'receipt.json').exists()
closure = BASE.parent / 'v23/joint-freeze-closure-v1/receipt.json'
assert read(closure)['status'] == 'VERIFIED_COMMITTED_JOINT_FREEZE_AND_EXECUTION_CERTIFICATES'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(closure)]) == closure.read_bytes()
assert not list(BASE.glob('blend-score-owner-*')) and not list(BASE.glob('blend-score-pq-owner-*'))
progress('PRE-STEP v23/unique Pareto scorer binding: authority=V change 2/W.6/5b; duplicate check=committed joint ownership freeze and no scorer identities/folders, preserve six serial owners and all F0 cheap/ViSQOL seals; accounts=eight approved SC203 profiles/CPU/GPU=0. Serialize existing numerical code and JSON only; bounds use retained original runtime receipts. No local tests or scientific analysis.')
dest.mkdir(parents=True, exist_ok=True)

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

parent = BASE / 'blend-score-pq-launch-check-v23'
meta = read(pin(parent / 'spec.json')['path'])
old = read(pin(parent / 'inputs.json')['path'])
assert sha(meta['script']) == meta['script_sha256']
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == old
files = {}
for name, text in payload['files'].items():
    # The contract package contains original numerical sources and small
    # bootstrap metadata. It contains no scientific scores or waveforms.
    if name.startswith('outputs/'):
        continue
    path = dest / 'package' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_text() == text
    else:
        path.write_text(text)
    files[name] = str(path)
for name, digest in {**old['source_hashes'], **old['orchestration_sources'],
                     **old['pq_source_hashes'], **old['pq_execution_sources']}.items():
    assert sha(files[name]) == digest, name

original = read(pin(BASE / 'blend-dev-source-06-v22/inputs.json')['path'])
joint = BASE / 'blend-plan-joint-r2-v23'
joint_input = read(pin(joint / 'inputs.json')['path'])
joint_ref = read(pin(joint / 'submission.json')['path'])['ref'].removeprefix('/code/')
root = joint / 'collected-summary/joint-request-plan'
freeze_pin = pin(root / 'freeze.json')
freeze = read(freeze_pin['path'])
assert freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS' and not freeze['pending_original_f0_collisions']
plan_pins = {kind: pin(root / name) for kind, name in
             [('blend', 'request-plan.json'), ('pq', 'f0-pq-plan.json')]}
plans = {kind: read(value['path']) for kind, value in plan_pins.items()}
assert freeze['request_plan_sha256'] == plan_pins['blend']['sha256']
assert freeze['f0_pq_plan_sha256'] == plan_pins['pq']['sha256']

certs = {
    'scoring_certificate': pin(BASE / 'blend-score-contract-v23/collected-summary/blend-score-contracts/result.json'),
    'pq_certificate': pin(BASE / 'blend-score-f0-pq-contract-v23/collected-summary/f0-pq-contracts/result.json'),
    'pq_execution_certificate': pin(parent / 'collected-summary/f0-pq-launch-contracts/result.json'),
}
for binding in certs.values():
    files[binding['path']] = binding['path']
times = []
for owner in joint_input['retained_serial']:
    binding = pin(owner['result']['path'])
    assert binding == owner['result']
    value = read(binding['path'])
    times.append(dict(**binding, wall_seconds=value['wall_seconds'], samples=len(value['rows'])))
assert len(times) == 6 and all(item['samples'] == 7 for item in times)
# Conservative operational bound, not a scientific statistic: twice the
# slowest original complete one-source blend worker divided by 189 requests.
request_bound = math.ceil(2 * max(item['wall_seconds'] for item in times) / (7 * 9 * 3))
bounds = dict(request_seconds_bound=request_bound, setup_seconds_bound=3600,
              finalization_seconds_bound=900, session_limit_seconds=43200)
feasibility = dict(utc=utc(), original_runtime_receipts=times, execution=bounds,
    rule='ceil(2 * slowest original entire seven-variant blend worker / 189 requests); preserve 3600-second setup and 900-second finalization',
    scope='Operational complete-session estimate only, no metric or model selection', gpu_hours=0)
(dest / 'execution-feasibility.json').write_text(json.dumps(feasibility, indent=2) + '\n')

entry = '''import time,hashlib,shutil
session_started=time.monotonic()
stage='offline-bootstrap'
try:
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['offline_bootstrap'])
    stage='original-joint-metadata'
    spec=bundle['spec']
    for field in spec['mounted_joint_fields']:
        binding=spec[field]
        leaf=Path(binding['path']).name
        matches=[p for p in Path('/kaggle/input').rglob('joint-request-plan/'+leaf)
                 if hashlib.sha256(p.read_bytes()).hexdigest()==binding['sha256']]
        assert len(matches)==1,'Missing or ambiguous original joint metadata'
        target=Path(binding['path'])
        target.parent.mkdir(parents=True,exist_ok=True)
        assert not target.exists(),'Preserve pre-existing staged input'
        shutil.copyfile(matches[0],target)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==binding['sha256']
    stage='certified-scoring'
    if spec['scorer_kind']=='blend':
        from sonic_panel.blend_parallel_score import main
    else:
        from sonic_panel.f0_pq_execution import main
    main(spec,session_started)
except BaseException as exc:
    failure=Path('pareto-launch-failure.json')
    if not failure.exists():
        failure.write_text(json.dumps(dict(status='PRESERVED_PARETO_LAUNCH_FAILURE',stage=stage,
            error_type=type(exc).__name__,guard=str(exc)[:1000]))+'\\n')
    raise
'''
(dest / 'launch-entry.py').write_text(entry)
allowed = ['lquangnhtt', 'aajayagh', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710']
jobs = []
counts = {'blend': 0, 'pq': 0}
seen = set()

def bind(kind, owner, folder, render_pin, arm=None, checkpoint_hash=None):
    render_meta = read(pin(folder / 'spec.json')['path'])
    render_identity = read(pin(folder / 'submission.json')['path'])
    render_ref = render_identity['ref'].removeprefix('/code/')
    assert read(pin(folder / 'summary-collection.json')['path'])['status'] == 'COMPLETE'
    assert pin(render_pin['path']) == render_pin
    candidates = [r for r in plans[kind]['requests'] if r['owner'] == owner
                  and r['disposition'] == ('SINGLE_NEW_OWNER' if kind == 'blend' else 'SINGLE_NEW_F0_PQ_OWNER')]
    assert candidates, owner
    keys = {r['key'] for r in candidates}
    assert len(keys) == len(candidates) and not keys.intersection(seen)
    seen.update(keys)
    index = counts[kind] + 1
    counts[kind] = index
    name = 'blend-score-' + ('owner-' if kind == 'blend' else 'pq-owner-') + format(index, '02d') + '-v23'
    if kind == 'blend' and render_meta['account'] != 'sirvesta128':
        account = allowed[(index - 1) % len(allowed)]
    else:
        account = render_meta['account']
    assert account in set(allowed) | {'sirvesta128'}
    spec = {key: copy.deepcopy(original[key]) for key in (
        'metric_pins', 'metric_sources', 'implementation_hashes', 'visqol',
        'source_hashes', 'metric_cache_manifest_sha256')}
    spec.update({key: copy.deepcopy(old[key]) for key in
                 ('offline_bootstrap', 'orchestration_sources', 'pq_source_hashes', 'pq_execution_sources')})
    spec.update(account=account, gpu=False, scorer_kind=kind, render_owner=owner,
                render_result=render_pin, request_freeze=freeze_pin, execution=bounds,
                source_checkpoint_closure=pin(closure), scientific_gate_changes=0,
                **certs)
    spec['offline_bootstrap']['account'] = account
    field = 'request_plan' if kind == 'blend' else 'pq_plan'
    spec[field] = plan_pins[kind]
    spec['mounted_joint_fields'] = [field, 'request_freeze']
    if kind == 'pq':
        spec.update(arm=arm, checkpoint_sha256=checkpoint_hash)
    assert (bounds['setup_seconds_bound'] + len(candidates) * request_bound
            + bounds['finalization_seconds_bound']) <= bounds['session_limit_seconds'], owner
    local_files = dict(files)
    local_files[render_pin['path']] = render_pin['path']
    kernels = [joint_ref, render_ref]
    if kind == 'blend':
        visqol_ref, = [ref for ref in read(BASE / 'blend-dev-source-06-v22/spec.json')['kernels'] if 'visqol' in ref]
        kernels.append(visqol_ref)
    new_folder = pack(name, account, local_files, entry, spec, timeout=bounds['session_limit_seconds'],
                      datasets=meta['datasets'], kernels=kernels)
    assert (new_folder / 'run.py').stat().st_size < 1_000_000
    jobs.append(dict(kind=kind, name=name, folder=str(new_folder), account=account,
                     render_owner=owner, source_refs=kernels, datasets=meta['datasets'],
                     requests=len(candidates), expected_keys=sorted(keys),
                     planned_bound_seconds=bounds['setup_seconds_bound'] + len(candidates)*request_bound + bounds['finalization_seconds_bound']))

for owner in joint_input['blend_renders']:
    bind('blend', owner['owner'], Path(owner['folder']), owner['result'])
for owner in joint_input['f0_owners']:
    bind('pq', owner['pq_owner'], Path(owner['render_folder']), owner['render'],
         owner['arm'], owner['checkpoint_sha256'])
assert counts == {'blend': 17, 'pq': 38}
summary = read(root / 'result.json')
assert sum(j['requests'] for j in jobs if j['kind'] == 'blend') == summary['new_blend_requests']
assert sum(j['requests'] for j in jobs if j['kind'] == 'pq') == summary['new_f0_pq_requests']
record = dict(utc=utc(), status='BOUND_UNIQUE_FROZEN_PARETO_SCORERS_PENDING_PRIVATE_ACCESS',
              documents=docs, closure=pin(closure), plans=plan_pins, freeze=freeze_pin,
              jobs=jobs, local_tests=0, scientific_calls=0, gpu_hours=0,
              execution_feasibility=dict(path=str(dest / 'execution-feasibility.json'), sha256=sha(dest / 'execution-feasibility.json')))
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'access-plan.json').write_text(json.dumps(dict(jobs=jobs, private_only=True, metric_calls=0), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/unique frozen Pareto scorers bound: 17 blend + 38 PQ owners, all new requests assigned once; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind unique frozen Pareto score owners',
    'Verify private planner/render/model inputs; first-submit unique blend/PQ scorers within available CPU slots across eight accounts. Keep original F0 gates running; no scoring duplicates and F1/F2 remain gated.',
    [dest / 'receipt.json', dest / 'access-plan.json', dest / 'execution-feasibility.json', dest / 'launch-entry.py', dest / Path(__file__).name,
     *[Path(j['folder']) for j in jobs]])
print(json.dumps(dict(status=record['status'], counts=counts, requests=len(seen), request_seconds_bound=request_bound,
                      receipt=str(dest / 'receipt.json'))), flush=True)
