"""Prepare a new transport-only certificate; preserve both active F0 gates."""
import ast
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base/'v20b'
dest = base/'v23/f0-bound-mount-contracts-v1'
name = 'blend-plan-f0-bound-mount-v23'
assert not dest.exists() and not (jobs/name).exists()
original = jobs/'dft-f0-gate-v23'
meta, original_input = read(original/'spec.json'), read(original/'inputs.json')
assert sha(meta['script']) == meta['script_sha256']
encoded, = [node.args[0].value for node in ast.walk(ast.parse(Path(meta['script']).read_text()))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
certificate = original_input['gate']['metadata_certification']
assert sha(certificate['path']) == certificate['sha256']
proof = read(certificate['path'])
assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
bindings = []
for arm in ('dft', 'fgd'):
    p = jobs/(arm+'-f0-gate-v23')/'inputs.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
    assert read(p)['gate']['metadata_certification'] == certificate
    bindings.append(dict(path=str(p), sha256=sha(p)))
progress('PRE-STEP v23/bounded F0 transport certificate: authority=W.6/5e/5b; duplicate check=original F0 gates retained and unique certificate absent; account=cementtttt/CPU/GPU=0. Prepare eight synthetic contracts and original metadata hash checks on Kaggle; no gate recovery, scoring or statistics.')
dest.mkdir(parents=True)
files = {}
for target in ('offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json',
               'train_ec_owner_v22.py'):
    output = dest/'package'/target
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(payload['files'][target])
    assert sha(output) == original_input['gate']['source_hashes'][target]
    files[target] = str(output)
for target, source in (
    ('sonic_panel/f0_gate_bound_mounts.py', 'src/sonic_panel/f0_gate_bound_mounts.py'),
    ('test_f0_gate_bound_mounts.py', 'tests/v23/test_f0_gate_bound_mounts.py'),
    ('f0_bound_mount_check_v23.py', '.qa/v21/scripts/f0_bound_mount_check_v23.py'),
):
    output = dest/'package'/target
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
wheel, = [ref for ref in meta['datasets'] if 'pinned-metric-wheels' in ref]
evidence, = [ref for ref in meta['datasets'] if 'evidence-binary' in ref]
spec = dict(account='cementtttt', gpu=False,
    offline_bootstrap=dict(original_input['offline_bootstrap'], account='cementtttt'),
    wheel_dataset=wheel, evidence_dataset=evidence, expected_tests=8,
    metadata_files=proof['files'], metadata_certificate=certificate,
    original_gate_bindings=bindings, source_hashes={name:sha(path) for name,path in files.items()})
folder = pack(name, spec['account'], files,
    'from f0_bound_mount_check_v23 import main\nmain(bundle["spec"])', spec,
    timeout=1800, datasets=[wheel,evidence], kernels=[])
packed = read(folder/'spec.json')
packed.update(ref=spec['account']+'/sc203-v23-f0-bound-mount-check', title='SC203 F0 bound mount checks')
(folder/'spec.json').write_text(json.dumps(packed,indent=2)+'\n')
assert Path(packed['script']).stat().st_size < 1_000_000
record = dict(utc=utc(), status='PREPARED_BOUND_F0_TRANSPORT_CERTIFICATE', documents=docs,
    folder=str(folder), original_gate_bindings=bindings, metadata_certificate=certificate,
    source_hashes=spec['source_hashes'], expected_tests=8, local_tests=0, gate_calls=0,
    metric_calls=0, statistical_calls=0, gpu_hours=0, original_gates_preserved=True,
    causal_claim='Global traversal is present in original code; cause of live duration unproven')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/bounded F0 transport prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare bounded original F0 transport certificate',
    'Verify exact private wheel/evidence inputs and first-submit the unique transport-only CPU certificate. Preserve both running F0 gates; continue original final Pareto collections.',
    [folder,dest/'receipt.json',dest/Path(__file__).name,dest/'package/f0_bound_mount_check_v23.py',
     'src/sonic_panel/f0_gate_bound_mounts.py','tests/v23/test_f0_gate_bound_mounts.py'])
print(json.dumps(dict(folder=str(folder),receipt=str(dest/'receipt.json'))),flush=True)
