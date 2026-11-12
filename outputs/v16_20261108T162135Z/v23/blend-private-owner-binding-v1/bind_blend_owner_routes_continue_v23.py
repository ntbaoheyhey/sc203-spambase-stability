"""Bind only unsubmitted reservations to their private source owner."""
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
dest = BASE.parent / 'v23/blend-private-owner-binding-v1'
assert not dest.exists()
certificate_pin = pin(BASE / 'blend-plan-routing-check-v23/collected-summary/blend-parallel-contracts/result.json')
certificate = read(certificate_pin['path'])
assert certificate['status'] == 'PASS_BLEND_PARALLEL_CONTRACTS'
assert certificate['tests'] == 13 and certificate['failures'] == certificate['errors'] == 0
assert certificate['metric_calls'] == certificate['model_calls'] == certificate['gpu_hours'] == 0
contract_folder = BASE / 'blend-plan-routing-check-v23'
contract_spec = read(pin(contract_folder / 'spec.json')['path'])
pin(contract_spec['script'])
tree = ast.parse(Path(contract_spec['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
contract_files = json.loads(zlib.decompress(base64.b64decode(encoded)))['files']
progress('PRE-STEP v23/private source-owner render binding: authority=V change 2/W.6/5b/5e; duplicate check=reserved owners 09-13 have no intent/identity and no registered route; account=sirvesta128/CPU/GPU=0. Original thirteen-contract Kaggle certificate passes; preserve reservation, original numerical sources and all existing renders. No tests, audio or statistics on Mac.')
dest.mkdir(parents=True)
paths, jobs = [], []
registered = {r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs']}
for index in range(9, 14):
    old = BASE / ('blend-render-' + format(index, '02d') + '-v23')
    name = 'blend-render-' + format(index, '02d') + '-owner-v23'
    assert not (BASE / name).exists()
    for forbidden in ['submission-intent.json', 'submission.json', 'submission-result.json']:
        assert not (old / forbidden).exists(), 'Original reservation already attempted'
    meta = read(pin(old / 'spec.json')['path'])
    template = read(pin(old / 'inputs.json')['path'])
    assert meta['ref'] not in registered
    assert len(meta['kernels']) == 1
    account = meta['kernels'][0].split('/')[0]
    assert account == 'sirvesta128'
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == template
    assert certificate['original_source_hashes'] == template['source_hashes']
    package = dest / name / 'package'
    files = {}
    for key, body in payload['files'].items():
        path = package / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[key] = str(path)
    for key, digest in certificate['parallel_source_hashes'].items():
        path = package / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contract_files[key])
        assert sha(path) == digest
        files[key] = str(path)
    files[certificate_pin['path']] = certificate_pin['path']
    bound = copy.deepcopy(template)
    bound['metadata_certificate_account'] = template['account']
    bound['account'] = bound['offline_bootstrap']['account'] = account
    bound['parallel_certificate'] = certificate_pin
    bound['parallel_source_hashes'] = certificate['parallel_source_hashes']
    assert bound['render_owner'] == old.name
    for key, digest in {**bound['source_hashes'], **bound['parallel_source_hashes'], **bound['entry_source_hashes']}.items():
        assert sha(files[key]) == digest, key
    entry = ('import time\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'from sonic_panel.blend_parallel_render import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, account, files, entry, bound, timeout=7200,
                  datasets=meta['datasets'], kernels=meta['kernels'])
    paths.append(folder)
    jobs.append(dict(folder=str(folder), account=account, reserved_owner=old.name,
                     original_spec=pin(old / 'spec.json'), source_refs=meta['kernels'], datasets=meta['datasets']))
record = dict(utc=utc(), status='BOUND_UNSUBMITTED_PRIVATE_OWNER_ROUTES', documents=documents,
              certificate=certificate_pin, jobs=jobs, metric_calls=0, local_tests=0,
              local_audio_processing=0, gpu_hours=0, submissions=0,
              preserved_reservations=True, scientific_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
(dest / 'access-plan.json').write_text(json.dumps(dict(jobs=jobs, private_only=True), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — source-owner routing certified and bound\n\n'
                 'All thirteen original Kaggle routing contracts pass. Five never-submitted reservations '
                 '(09–13) now have distinct sirvesta128 execution bundles, retaining their original '
                 'reservation names, bytes, numerical source hashes and metadata certificate owner. '
                 'The superseded lquangnhtt bundles remain unsubmitted and must never be launched. '
                 'Private incoming readback and fresh CPU capacity still precede each submission. '
                 'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/private source-owner render binding: five unique routes prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind certified private source-owner render routes',
           'Verify private incoming assets and CPU capacity for owner routes 09-13; first-submit once per reservation. Continue unchanged renders 14-17 and original F0 collections/gates. No scoring before global request ownership is frozen.',
           [dest / 'receipt.json', dest / 'access-plan.json', dest / Path(__file__).name, doc, *paths])
print(json.dumps(dict(status=record['status'], jobs=jobs)), flush=True)
