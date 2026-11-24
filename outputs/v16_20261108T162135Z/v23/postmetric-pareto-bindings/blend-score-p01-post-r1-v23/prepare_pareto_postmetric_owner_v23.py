"""Bind one missing-only continuation to the original immutable request owner."""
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

def unpack(folder):
    meta = read(pin(folder / 'spec.json')['path'])
    text = Path(pin(meta['script'])['path']).read_text()
    encoded, = [n.args[0].value for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    value = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert value['spec'] == read(pin(folder / 'inputs.json')['path'])
    return meta, value

docs = reenter()
parent = BASE / sys.argv[1]
name = sys.argv[2]
assert parent.parent == BASE and name.startswith('blend-score-') and name.endswith('-v23')
meta, payload = unpack(parent)
original = payload['spec']
assert read(pin(parent / 'summary-collection.json')['path'])['status'] == 'ERROR'
proof_pin = pin(BASE.parent / 'v23/partial-pareto-seals' / parent.name / 'receipt.json')
proof = read(proof_pin['path'])
assert proof['status'] == 'PASS_PARTIAL_PARETO_SEALS_PRESERVED'
assert proof['original_ref'] == read(pin(parent / 'submission.json')['path'])['ref'].removeprefix('/code/')
assert proof['render_owner'] == original['render_owner'] and proof['completed_requests'] == 1
assert proof['request_freeze'] == original['request_freeze'] and proof['render_result'] == original['render_result']
for peer in BASE.glob('blend-score-*/inputs.json'):
    prior = read(peer).get('postmetric_resume')
    assert not (prior and prior['manifest'] == proof_pin and (peer.parent / 'submission-intent.json').exists()), 'One post-metric recovery only'
check = BASE / 'blend-plan-resume-check-v23'
_, certified_payload = unpack(check)
certificate = pin(check / 'collected/exact-launch-contracts/result.json')
cert = read(certificate['path'])
assert read(pin(check / 'metadata-collection.json')['path'])['status'] == 'COMPLETE'
assert cert['status'] == 'PASS_EXACT_PARETO_LAUNCH' and cert['tests'] == 40
assert cert['errors'] == cert['failures'] == cert['metric_calls'] == cert['model_calls'] == 0
dest = BASE.parent / 'v23/postmetric-pareto-bindings' / name
assert not dest.exists() and not (BASE / name).exists()
progress('PRE-STEP v23/missing-only Pareto continuation binding: authority=5c one diagnosed post-metric recovery/V change2/W.6; duplicate check=original ERROR identity, complete one-request seal inventory and no recovery intent; account=' + meta['account'] + '/CPU/GPU=0. Require original 40/40 Kaggle certificate; import exact original sealed request without calling its metric. All remaining frozen requests retain their original owner and recipe.')
dest.mkdir(parents=True)
files = {}
for target, body in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[target] = str(path)
spec = copy.deepcopy(original)
for target in ('sonic_panel/blend_parallel_score.py', 'sonic_panel/f0_pq_execution.py', 'sonic_panel/pareto_resume.py'):
    if target not in files and target != 'sonic_panel/pareto_resume.py':
        continue
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(certified_payload['files'][target])
    assert sha(path) == cert['source_hashes'][target]
    files[target] = str(path)
for field in ('orchestration_sources', 'pq_execution_sources'):
    if field in spec:
        for target in spec[field]:
            spec[field][target] = sha(files[target])
        spec[field]['sonic_panel/pareto_resume.py'] = sha(files['sonic_panel/pareto_resume.py'])
for field, directory in [('scoring_certificate', 'blend-score-contracts'), ('pq_execution_certificate', 'f0-pq-launch-contracts')]:
    if field in spec:
        value = pin(check / 'collected/exact-launch-contracts' / directory / 'result.json')
        spec[field] = value
        files[value['path']] = value['path']
files[certificate['path']] = certificate['path']
files[proof_pin['path']] = proof_pin['path']
for item in proof['files']:
    original_pin = pin(item['path'])
    assert original_pin['sha256'] == item['sha256']
    files[item['path']] = item['path']
entry_name = 'exact_pareto_dataset_entry_v23.py'
entry = Path(files[entry_name])
body = entry.read_text()
assert body.count("proof['tests'] == 34") == 1
entry.write_text(body.replace("proof['tests'] == 34", "proof['tests'] == 40"))
spec['exact_transport']['certificate'] = certificate
spec['exact_transport']['entry_sha256'] = sha(entry)
spec['exact_transport']['postmetric_recovery_of'] = str(parent)
spec['postmetric_resume'] = dict(manifest=proof_pin, original_ref=proof['original_ref'], recovery_number=1)
assert all(spec[key] == original[key] for key in ('source_hashes', 'metric_sources', 'implementation_hashes', 'execution', 'request_freeze', 'render_result'))
folder = pack(name, meta['account'], files, 'from exact_pareto_dataset_entry_v23 import main\nmain(bundle["spec"])',
              spec, timeout=meta['timeout_s'], datasets=meta['datasets'], kernels=meta['kernels'])
metadata = read(folder / 'spec.json')
label = 'o01' if original['scorer_kind'] == 'blend' else 'p01'
metadata.update(ref=meta['account'] + '/sc203-v23-' + label + '-post-r1', title='SC203 v23 ' + label + ' postmetric recovery')
(folder / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_ONE_POSTMETRIC_CONTINUATION', folder=str(folder),
    original_folder=str(parent), original_seals=proof_pin, certificate=certificate,
    original_owner=original['render_owner'], recovered_requests=1, postmetric_recovery_number=1,
    numerical_function_changes=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/missing-only Pareto continuation prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind one missing-only Pareto continuation ' + label,
           'Verify private inputs and submit this unique continuation once. Preserve the original sealed first request, immutable joint freeze and active F0 gate analyses.',
           [dest / 'receipt.json', dest / Path(__file__).name, folder])
print(json.dumps(record), flush=True)
