"""Bind one distinct pre-metric recovery after the original mount probe passes."""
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

docs = reenter()
parent = BASE / sys.argv[1]
assert parent.parent == BASE and parent.name.startswith('blend-score-')
assert parent.name.endswith('-v23') and '-r1-' not in parent.name
name = parent.name.removesuffix('-v23') + '-r1-v23'
dest = BASE.parent / 'v23/scoped-pareto-recoveries' / name
assert not dest.exists() and not (BASE / name).exists()

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

probe = BASE / 'blend-plan-mount-direct-r1-v23'
probe_result = pin(probe / 'collected-summary/pareto-mount-probe/result.json')
certificate = read(probe_result['path'])
assert read(pin(probe / 'summary-collection.json')['path'])['status'] == 'COMPLETE'
assert certificate['status'] == 'PASS_ORIGINAL_MOUNT_SCOPE'
assert certificate['tests'] == 5 and certificate['failures'] == certificate['errors'] == 0
assert len(certificate['wheels']) == 1 and certificate['wheels'][0]['status'] == 'VERIFIED_PINNED_WHEELS'
scope_source = pin('src/sonic_panel/pareto_mount_scope.py')
assert certificate['source_hashes']['sonic_panel/pareto_mount_scope.py'] == scope_source['sha256']
collection = read(pin(parent / 'summary-collection.json')['path'])
assert collection['status'] == 'ERROR'
failure_pin = pin(parent / 'collected-summary/pareto-launch-failure.json')
failure = read(failure_pin['path'])
assert failure['stage'] in ('offline-bootstrap', 'certified-scoring')
assert ((failure['stage'] == 'certified-scoring' and failure['error_type'] == 'ValueError'
         and failure['guard'] == 'Missing or ambiguous original rendered waveforms')
        or (failure['stage'] == 'offline-bootstrap' and failure['error_type'] == 'PermissionError'))
assert not any(p.name in ('result.json', 'run-lock.json', 'metric-audit.json')
               for p in (parent / 'collected-summary').glob('*scored/*'))
assert not (parent / 'collected-summary/f0-supplemental-pq').exists()
meta = read(pin(parent / 'spec.json')['path'])
original_input = pin(parent / 'inputs.json')
original = read(original_input['path'])
original_script = pin(meta['script'])
assert original_script['sha256'] == meta['script_sha256'] and not meta['gpu']
text = Path(meta['script']).read_text()
encoded, = [n.args[0].value for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == original
render = Path(original['render_result']['path']).parents[2]
render_identity = read(pin(render / 'submission.json')['path'])
ref = render_identity['ref'].removeprefix('/code/')
assert ref in meta['kernels']
assert certificate['wheels'][0]['sha256'] == original['offline_bootstrap']['archive_sha256']
assert certificate['wheels'][0]['bytes'] == original['offline_bootstrap']['archive_size']
if failure['stage'] == 'offline-bootstrap':
    assert meta['account'] == read(probe / 'spec.json')['account'], 'Wheel recovery needs same-account readback'

progress('PRE-STEP v23/scoped Pareto recovery binding: authority=W.6/5e pre-metric infrastructure recovery; '
         'duplicate check=original ERROR before metric entry, frozen request owner unchanged, no new recovery identity; '
         'account=' + meta['account'] + '/CPU/GPU=0. Preserve every numerical source and original result; '
         'use explicit original render root and a fresh session after exact pinned-wheel readback.')
dest.mkdir(parents=True)
files = {}
for target, source in payload['files'].items():
    path = dest / 'package' / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)
    files[target] = str(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashlib.sha256(source.encode()).hexdigest()
files['sonic_panel/pareto_mount_scope.py'] = scope_source['path']
files[probe_result['path']] = probe_result['path']
spec = copy.deepcopy(original)
spec['mount_scope'] = dict(original_job=str(parent), original_input=original_input,
    owner_ref=ref, report_directory=Path(original['render_result']['path']).parent.name,
    source_sha256=scope_source['sha256'], certificate=probe_result, recovery_number=1)
entry = text.split('sys.path.insert(0,str(Path.cwd()))\n', 1)[1]
old_call = '    main(spec,session_started)'
assert entry.count(old_call) == 1
new_call = '''    from sonic_panel.pareto_mount_scope import scoped_render_root
    scope=spec['mount_scope']
    assert hashlib.sha256(Path('sonic_panel/pareto_mount_scope.py').read_bytes()).hexdigest()==scope['source_sha256']
    proof=scope['certificate']
    assert hashlib.sha256(Path(proof['path']).read_bytes()).hexdigest()==proof['sha256']
    assert json.loads(Path(proof['path']).read_text())['status']=='PASS_ORIGINAL_MOUNT_SCOPE'
    original_root=scoped_render_root('/kaggle/input',scope['owner_ref'],scope['report_directory'],spec['render_result']['sha256'])
    print(json.dumps(dict(phase='VERIFIED_ORIGINAL_WAVEFORM_OWNER',owner=scope['owner_ref'])),flush=True)
    main(spec,session_started,input_root=original_root)'''
entry = entry.replace(old_call, new_call)
(dest / 'launch-entry.py').write_text(entry)
folder = pack(name, meta['account'], files, entry, spec, timeout=meta['timeout_s'],
              datasets=meta['datasets'], kernels=meta['kernels'])
assert len(Path(read(folder / 'spec.json')['script']).read_bytes()) < 1_000_000
record = dict(utc=utc(), status='PREPARED_SCOPED_PREMETRIC_RECOVERY', documents=docs,
    folder=str(folder), original_folder=str(parent), original_input=original_input,
    original_script=original_script, original_failure=failure_pin, mount_probe=probe_result,
    frozen_request_owner=spec['render_owner'], preserved_payload_files=len(payload['files']),
    numerical_sources_changed=0, recovery_number=1, remote_jobs_submitted=0,
    local_tests=0, metric_calls=0, gpu_hours=0,
    remedy='Owner-scoped metadata lookup; same pinned wheels verified in a separate read-only session. '
           'No weakened hashes, permission bypass, metric change, or scientific request reassignment.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — scoped Pareto recovery prepared\n\n'
                 'Original `' + parent.name + '` remains ERROR with one original pre-metric attempt. '
                 'Recovery 1 is prepared, not submitted, under a distinct identity. '
                 'The original waveform notebook is now selected explicitly; all numerical modules, '
                 'frozen request keys, data and runtime pins are unchanged. '
                 'The separate CPU probe verifies the original root and exact wheel bytes. '
                 'Evidence: `' + str(dest / 'receipt.json') + '`. No user decision required.\n')
progress('RESULT v23/scoped Pareto recovery prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind scoped recovery ' + parent.name,
    'Verify private inputs and fresh CPU capacity, then submit only this unique pre-metric recovery. '
    'Preserve all original active jobs and unchanged F0/F1 gates.',
    [dest / 'receipt.json', dest / 'launch-entry.py', dest / Path(__file__).name, folder, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
