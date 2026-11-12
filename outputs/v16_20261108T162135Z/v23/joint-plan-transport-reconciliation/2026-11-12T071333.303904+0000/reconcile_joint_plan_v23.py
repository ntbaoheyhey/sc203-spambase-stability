"""Resolve one rejected submission and prepare byte-identical LZMA transport."""
import ast
import base64
import fcntl
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from common import redact

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
original = base / 'v20b/blend-plan-joint-v23'
target = base / 'v20b/blend-plan-joint-r1-v23'
spec = read(original / 'spec.json')
assert spec['account'] == 'lquangnhtt' and not spec['gpu']
assert read(original / 'submission-result.json')['http_status'] == 400
assert not (original / 'submission.json').exists() and not target.exists()
dest = base / 'v23/joint-plan-transport-reconciliation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/joint planner HTTP400 reconciliation: authority=D-0/5b/5e/W.6; duplicate check=original rejected intent with no returned identity, require exact 404 and complete SC203 owner listing before a distinct recovery; account=lquangnhtt/CPU/GPU=0. Only code and JSON transport, no local scientific computation.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
import common
import remote
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest

original_mutex = remote.mutex
def serialized(kind='cpu-worker'):
    if kind != 'remote-read-' + spec['account']:
        return original_mutex(kind)
    handle = (common.OUT / ('.' + kind + '.lock')).open('a')
    start = time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:
            if time.monotonic() - start >= 45:
                handle.close()
                raise
            time.sleep(0.25)

remote.mutex = serialized
record = dict(utc=utc(), documents=documents, original_spec=dict(path=str(original / 'spec.json'), sha256=sha(original / 'spec.json')),
              original_ref=spec['ref'], new_jobs=0, metric_calls=0, scientific_changes=0, gpu_hours=0)
session = None
try:
    session = Session(spec['account'], dest / 'inventory', {'ListKernels'}, read_only_account_lock=True)
    listed, matches = [], []
    for page in range(1, 101):
        rows = session.api.kernels_list(mine=True, user=spec['account'], search='sc203', page=page, page_size=100)
        for row in rows or []:
            ref = row.ref.removeprefix('/code/')
            if ref.startswith(spec['account'] + '/sc203'):
                listed.append(dict(ref=ref, title=row.title))
                if ref == spec['ref']:
                    matches.append(ref)
        if not rows:
            break
    else:
        raise ValueError('Owner inventory incomplete')
    record.update(inventory_complete=True, listed=listed, exact_matches=matches)
except BaseException as exc:
    record.update(inventory_error=type(exc).__name__, inventory_http_status=getattr(exc, 'status', None))
finally:
    if session:
        session.close()
session = None
try:
    session = Session(spec['account'], dest / 'exact', {'GetKernel'}, read_only_account_lock=True)
    request = ApiGetKernelRequest()
    request.user_name, request.kernel_slug = spec['ref'].split('/')
    with session.api.build_kaggle_client() as client:
        result = client.kernels.kernels_api_client.get_kernel(request)
    record.update(exact_exists=True, version=result.metadata.current_version_number)
except BaseException as exc:
    record.update(exact_error=type(exc).__name__, exact_http_status=getattr(exc, 'status', None))
finally:
    if session:
        session.close()
    remote.mutex = original_mutex

absent = record.get('inventory_complete') and not record.get('exact_matches') and record.get('exact_http_status') == 404
paths = [dest, 'docs/v23/RECONCILE_v23.md', 'docs/v21/BLOCKED.md']
if absent:
    source = Path(spec['script']).read_text()
    assert sha(spec['script']) == spec['script_sha256']
    tree = ast.parse(source)
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    raw = zlib.decompress(base64.b64decode(encoded))
    assert hashlib.sha256(raw).hexdigest() == spec['payload_sha256']
    compressed = lzma.compress(raw, preset=6)
    assert lzma.decompress(compressed) == raw
    revised = source.replace('import base64,json,zlib,sys', 'import base64,json,lzma,sys')
    revised = revised.replace('zlib.decompress', 'lzma.decompress').replace(repr(encoded), repr(base64.b64encode(compressed).decode()))
    compile(revised, 'recovery-transport', 'exec')
    target.mkdir(exist_ok=False)
    (target / 'run.py').write_text(revised)
    shutil.copyfile(original / 'inputs.json', target / 'inputs.json')
    recovery = dict(spec, ref='lquangnhtt/sc203-v20-blend-plan-joint-r1-v23-20261110',
                    title='SC203 v20 blend plan joint r1 v23 20261110', script=str(target / 'run.py'),
                    script_sha256=sha(target / 'run.py'))
    (target / 'spec.json').write_text(json.dumps(recovery, indent=2) + '\n')
    record.update(status='REJECTED_NO_REMOTE_IDENTITY_RECOVERY_PREPARED', original_source_bytes=len(source.encode()),
                  recovery_source_bytes=len(revised.encode()), identical_payload_sha256=hashlib.sha256(raw).hexdigest(),
                  recovery_folder=str(target), remedy='LZMA transport of byte-identical decoded payload; original server error body was not retained, so payload-size cause remains a hypothesis.')
    (original / 'latest-status.json').write_text(json.dumps(dict(utc=utc(), ref=spec['ref'], status='REJECTED_NO_JOB', evidence=str(dest / 'receipt.json'))) + '\n')
    paths.extend([target, original / 'latest-status.json'])
else:
    record['status'] = 'PARKED_AMBIGUOUS_SUBMISSION_NO_RECOVERY'
record['utc'] = utc()
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + utc() + ' — joint request planner HTTP400\n\n- Item: ' + record['status'] + '.\n- Evidence: `' + str(dest / 'receipt.json') + '`.\n- Attempts: one original rejected request; no remote planning or scoring executed.\n- Next alternative: distinct byte-identical LZMA code transport only after absence is proven; original seals and all scientific code stay unchanged. Capture the sanitized error on any recovery rejection.\n- User decision: none within pre-metric infrastructure recovery scope.\n')
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + utc() + ' — original F0 gates and joint plan reconciled\n\n| Item | State | Evidence / next action |\n|---|---|---|\n| Phase R, W.1 replay, W.2 cache, W.3 contracts/research | DONE | Prior immutable receipts retained; no rerun. |\n| F0 matched training and all 38 score collections | DONE | Original 77-step CPU pair; 19 original partitions per arm. |\n| F0 independent full-support gate analysis | IN PROGRESS | Original sirvesta128 gate owners observed RUNNING; never resubmit. |\n| Six serial blend owners and 17 parallel render collections | DONE | Original metadata collections retained; no regeneration or rescoring. |\n| Request ownership contracts | DONE | 14 blend plus 7 F0 PQ contracts passed on Kaggle. |\n| Joint request plan | IN PROGRESS | ' + record['status'] + '; `' + str(dest / 'receipt.json') + '`. |\n| Remaining blend/F0 PQ scores and Pareto report | NOT STARTED | Require committed joint ownership freeze. |\n| F1/G-F1, V.6 switch, F2 freeze | NOT STARTED | Independent F0 gates remain required. |\n')
progress('RESULT v23/joint planner reconciliation: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile rejected joint planner and retain original F0 gates',
           'Verify the distinct byte-identical LZMA planner inputs and submit once after proven absence; inspect original F0 gates without duplication. Freeze request ownership before new blend or PQ scores.', paths)
print(json.dumps({key: record.get(key) for key in ('status', 'recovery_folder', 'original_source_bytes', 'recovery_source_bytes', 'identical_payload_sha256')}), flush=True)
