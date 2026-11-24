"""Use a different approved execution account for one never-submitted frozen owner."""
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

def unpack(folder):
    meta = read(pin(folder / 'spec.json')['path'])
    script = Path(pin(meta['script'])['path']).read_text()
    encoded, = [n.args[0].value for n in ast.walk(ast.parse(script)) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(pin(folder / 'inputs.json')['path'])
    return meta, payload

docs = reenter()
target_account = sys.argv[2]
assert target_account in {'aajayagh','lquangnhtt','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
parent = BASE / sys.argv[1]
assert parent.parent == BASE and parent.name.startswith('blend-score-') and parent.name.endswith('-v23')
meta, payload = unpack(parent)
original = payload['spec']
assert meta['account'] == 'sirvesta128' and original['account'] == meta['account']
assert not (parent / 'submission-intent.json').exists()
assert not (parent / 'submission.json').exists()
assert original['scorer_kind'] in ('blend', 'pq')
assert parent.name.count('-owner-') == 1
submitted = (parent / 'submission.json').exists()
if submitted:
    pin(parent / 'submission.json')
    assert read(pin(parent / 'summary-collection.json')['path'])['status'] == 'ERROR'
    failure_pin = pin(parent / 'collected-summary/pareto-launch-failure.json')
    failure = read(failure_pin['path'])
    assert (failure['stage'], failure['error_type']) in (
        ('offline-bootstrap', 'PermissionError'), ('certified-scoring', 'ValueError'))
    if failure['stage'] == 'certified-scoring':
        assert failure['guard'] == 'Missing or ambiguous original rendered waveforms'
    assert not list((parent / 'collected-summary').glob('*scored/*'))
    assert not (parent / 'collected-summary/f0-supplemental-pq').exists()
else:
    assert not (parent / 'submission-intent.json').exists()
    failure_pin = None
name = parent.name.removesuffix('-v23') + '-capacity-v23'
dest = BASE.parent / 'v23/capacity-pareto-owner-bindings' / name
assert not dest.exists() and not (BASE / name).exists()
for peer in BASE.glob(parent.name.removesuffix('-v23') + '-*/inputs.json'):
    if peer.parent != parent:
        assert not (peer.parent / 'submission-intent.json').exists(), 'Preserve existing recovery intent'
check = BASE / 'blend-plan-resume-check-v23'
check_meta, check_payload = unpack(check)
certificate = pin(check / 'collected/exact-launch-contracts/result.json')
proof = read(certificate['path'])
assert proof['status'] == 'PASS_EXACT_PARETO_LAUNCH'
assert proof['tests'] == 40 and proof['errors'] == proof['failures'] == 0
assert read(pin(check / 'metadata-collection.json')['path'])['status'] == 'COMPLETE'
compact = BASE / 'blend-plan-compact-v23'
compact_certificate = pin(compact / 'collected-summary/compact-plan-result.json')
compact_inputs = read(pin(compact / 'inputs.json')['path'])
compact_identity = read(pin(compact / 'submission.json')['path'])
assert read(compact_certificate['path'])['status'] == 'VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
assert read(pin(compact / 'summary-collection.json')['path'])['status'] == 'COMPLETE'
compact_ref = compact_identity['ref'].removeprefix('/code/')
assert compact_inputs['original_ref'] in meta['kernels']
for field in original['mounted_joint_fields']:
    value = original[field]
    assert pin(compact / 'collected-summary/joint-request-plan' / Path(value['path']).name)['sha256'] == value['sha256']
render = Path(original['render_result']['path']).parents[2]
render_ref = read(pin(render / 'submission.json')['path'])['ref'].removeprefix('/code/')
assert render_ref in meta['kernels']
cache_result = pin(BASE.parent / 'v21/combined-cache-lq-v1/manifest.json')
cache_ref = read(cache_result['path'])['dataset']
cache_metadata = read(pin(BASE.parent / 'v21/combined-cache-lq-v1/verified.json')['path'])
assert cache_metadata['dataset'] == cache_ref and cache_metadata['manifest_sha256'] == cache_result['sha256']
assert cache_metadata['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
manifest = json.loads(payload['files']['metric-cache-manifest.json'])
known = {p['name']:p for p in read(cache_result['path'])['files']}
assert all(all(known[p['name']][k] == p[k] for k in ('bytes','sha256')) for p in manifest['files'])
visqol_refs = [ref for ref in meta['kernels'] if '/sc203-v20-visqol-' in ref]
assert original['scorer_kind'] != 'blend' or len(visqol_refs) == 1
wheel_refs = [ref for ref in meta['datasets'] if ref.endswith('/sc203-v21-pinned-metric-wheels-20261110')]
assert len(wheel_refs) == 1 and wheel_refs[0] == cache_ref
progress('PRE-STEP v23/exact Pareto owner binding: authority=V change 2/W.6/5e; duplicate check=original terminal pre-metric failure or no submission, frozen owner retained, no recovery intent; account=' + target_account + '/CPU/GPU=0. Original sirvesta128 owner was never submitted; only its execution account changes to use an available slot. Use the passing 40-test exact transport and owned-directory fix. Reuse the already mounted combined model/wheel dataset, with original manifest size/hash pins; scope unchanged model/ViSQOL discovery. The inherited missing-model diagnosis is corrected by the original combined-cache manifest. No numerical recipe or request key changes.')
dest.mkdir(parents=True)
files = {}
for target, body in payload['files'].items():
    p = dest / 'package' / target
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body)
    files[target] = str(p)
spec = copy.deepcopy(original)
spec['account'] = target_account
spec['offline_bootstrap']['account'] = target_account
if 'target_account' in spec['offline_bootstrap']:
    spec['offline_bootstrap']['target_account'] = target_account
for target in ('sonic_panel/blend_parallel_score.py', 'sonic_panel/f0_pq_execution.py', 'sonic_panel/pareto_resume.py'):
    if target not in files and target != 'sonic_panel/pareto_resume.py':
        continue
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(check_payload['files'][target])
    assert sha(path) == proof['source_hashes'][target]
    files[target] = str(path)
for field in ('orchestration_sources', 'pq_execution_sources'):
    if field in spec:
        for target in spec[field]:
            spec[field][target] = sha(files[target])
        spec[field]['sonic_panel/pareto_resume.py'] = sha(files['sonic_panel/pareto_resume.py'])
exact = dest / 'package/pareto_exact_mount.py'
exact.write_text(check_payload['files']['pareto_exact_mount.py'])
assert sha(exact) == proof['source_hashes']['pareto_exact_mount.py']
files['pareto_exact_mount.py'] = str(exact)
for field, suffix in [('scoring_certificate','blend-score-contracts'),('pq_execution_certificate','f0-pq-launch-contracts')]:
    if field in spec:
        value = pin(check / 'collected/exact-launch-contracts' / suffix / 'result.json')
        spec[field] = value
        files[value['path']] = value['path']
for value in (certificate, compact_certificate):
    files[value['path']] = value['path']
entry_file = dest / 'exact_pareto_dataset_entry_v23.py'
entry_body = Path('.qa/v21/scripts/exact_pareto_dataset_entry_v23.py').read_text()
assert entry_body.count("proof['tests'] == 34") == 1
entry_file.write_text(entry_body.replace("proof['tests'] == 34", "proof['tests'] == 40"))
files[entry_file.name] = str(entry_file)
spec['exact_mount'] = dict(owner_ref=render_ref)
spec['exact_transport'] = dict(certificate=certificate, compact_certificate=compact_certificate,
    compact_ref=compact_ref, metric_cache_dataset=cache_ref, metric_cache_evidence=cache_result,
    visqol_ref=visqol_refs[0] if visqol_refs else None, wheel_dataset=wheel_refs[0],
    entry_sha256=sha(entry_file), original_folder=str(parent),
    recovery_number=1 if submitted else 0)
# Assert every numerical/source pin outside the certified path expression is unchanged.
assert spec['source_hashes'] == original['source_hashes']
assert spec['metric_sources'] == original['metric_sources']
assert spec['implementation_hashes'] == original['implementation_hashes']
assert spec['execution'] == original['execution']
entry = 'from exact_pareto_dataset_entry_v23 import main\nmain(bundle["spec"])'
kernels = [compact_ref if r == compact_inputs['original_ref'] else r for r in meta['kernels']]
assert cache_ref in meta['datasets']
folder = pack(name, target_account, files, entry, spec, timeout=meta['timeout_s'],
              datasets=meta['datasets'], kernels=kernels)
launch_meta = read(folder / 'spec.json')
owner_index = parent.name.split('-owner-')[1].split('-')[0]
owner_kind = 'o' if original['scorer_kind'] == 'blend' else 'p'
short_label = owner_kind + owner_index + ('-r1' if submitted else '')
launch_meta['ref'] = target_account + '/sc203-v23-capacity-' + short_label
launch_meta['title'] = 'SC203 v23 capacity ' + short_label
assert len(launch_meta['ref'].split('/')[1]) <= 50 and len(launch_meta['title']) <= 50
(folder / 'spec.json').write_text(json.dumps(launch_meta, indent=2) + '\n')
assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
record = dict(utc=utc(), status='PREPARED_CERTIFIED_CAPACITY_OWNER', original_account=meta['account'], target_account=target_account, account_change_only=True, documents=docs,
    folder=str(folder), original_folder=str(parent), original_failure=failure_pin,
    certificate=certificate, compact_certificate=compact_certificate, metric_cache=cache_result,
    frozen_request_owner=spec['render_owner'], recovery_number=1 if submitted else 0,
    numerical_function_changes=0, metric_calls=0, gpu_hours=0, submitted=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/capacity Pareto owner prepared; private-access check and one submission remain; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare unsubmitted Pareto owner on free account ' + parent.name,
    'Verify the exact private inputs including original metric cache; submit this unique owner once only after access and fresh CPU capacity pass. Preserve active F0 gates.',
    [dest / 'receipt.json', dest / Path(__file__).name, entry_file, folder])
print(json.dumps(record), flush=True)
