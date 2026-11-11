"""Reconcile an HTTP400 submission before considering a short-name recovery."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from common import redact

reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/bootstrap-binary-evidence-v22-r1'
dest = base/'v22/binary-submit-diagnosis-v1'
assert not dest.exists()
original = read(folder/'spec.json')
assert not (folder/'submission.json').exists()
assert read(folder/'submission-result.json')['http_status'] == 400
dest.mkdir(parents=True)
progress('PRE-STEP v22/diagnose binary-verifier SaveKernel HTTP400: authority=v22 5c/5e; duplicate check=preserved single submission intent with no returned kernel identity; account=lquangnhtt/GPU=0. Read own SC203 kernel inventory and exact ref before any recovery; no resubmission. Test shorter operational name as a possible remedy only if no original job exists; server root cause is not yet known.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
from remote_v20c import Session
record = dict(utc=utc(), ref=original['ref'], title=original['title'], title_length=len(original['title']),
    source_sha256=original['script_sha256'], new_jobs=0, gpu_hours=0, metric_calls=0)
session = None
try:
    session = Session(original['account'], dest/'inventory', {'ListKernels'}, read_only_account_lock=True)
    matches, listed = [], []
    for page in range(1, 100):
        rows = session.api.kernels_list(mine=True, user=original['account'], search='binary', page=page, page_size=100)
        for row in rows or []:
            ref = row.ref.removeprefix('/code/')
            if ref.startswith(original['account']+'/sc203'):
                listed.append(dict(ref=ref, title=row.title))
                if ref == original['ref']:
                    matches.append(ref)
        if not rows:
            break
    else:
        raise ValueError('Incomplete original identity inventory')
    record.update(listed=listed, exact_matches=matches, inventory_complete=True)
except BaseException as exc:
    record.update(inventory_error=type(exc).__name__, inventory_message=redact(str(exc)))
finally:
    if session:
        session.close()
session = None
try:
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    session = Session(original['account'], dest/'exact-identity', {'GetKernel'}, read_only_account_lock=True)
    request = ApiGetKernelRequest()
    request.user_name, request.kernel_slug = original['ref'].split('/')
    with session.api.build_kaggle_client() as client:
        kernel = client.kernels.kernels_api_client.get_kernel(request)
    record.update(exact_ref_exists=True, version=kernel.metadata.current_version_number)
except BaseException as exc:
    record.update(exact_ref_status=getattr(exc, 'status', None), exact_error=type(exc).__name__)
finally:
    if session:
        session.close()
absent = record.get('inventory_complete') and not record.get('exact_matches') and record.get('exact_ref_status') == 404
record['status'] = 'REJECTED_NO_REMOTE_IDENTITY' if absent else 'PARKED_AMBIGUOUS_SUBMISSION'
record['diagnosis'] = 'SaveKernel returned HTTP400 without a body captured by the original safety wrapper. Inventory and exact-ref lookup are authoritative for existence; a shorter title/slug is an operational hypothesis, not a proven cause.'
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — first binary verifier submit rejected\n\n- Item: SaveKernel HTTP400 before a kernel ID was returned; '+record['status']+'.\n- Evidence: `'+str(dest/'receipt.json')+'`; all original submit receipts retained.\n- Attempts: one transport recovery submission, no scientific call; original expanded verifier had cancelled without logs.\n- Next alternative: shorten the operational title/ref with identical payload only after the absence audit passes; otherwise preserve and reconcile the original.\n- User decision: none for the allowed infrastructure alternative; no integrity waiver.\n')
paths = [dest, 'docs/v21/BLOCKED.md']
if absent:
    target = base/'v20b/binary-evidence-v22'
    assert not target.exists()
    target.mkdir()
    for name in ('run.py','inputs.json'):
        shutil.copyfile(folder/name, target/name)
    spec = dict(original, ref=original['account']+'/sc203-v20-binary-evidence-v22-20261110',
        title='SC203 v20 binary evidence v22 20261110', script=str(target/'run.py'))
    assert sha(spec['script']) == original['script_sha256']
    assert len(spec['title']) < 50
    (target/'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    (target/'recovery.json').write_text(json.dumps(dict(diagnosis=dict(path=str(dest/'receipt.json'),sha256=sha(dest/'receipt.json')),
        original_folder=str(folder), payload_identical=True, transport_recovery=2, change='short operational title/ref only'), indent=2)+'\n')
    subprocess.run(['python3','-m','py_compile',str(target/'run.py')],check=True)
    paths.append(target)
progress('RESULT v22/binary submit diagnosis: '+record['status']+'; title_length='+str(record['title_length'])+'; evidence='+str(dest/'receipt.json'))
checkpoint('v22 reconcile rejected binary verifier identity',
    'Submit the committed short-name identical binary verifier only after proven absence; continue F0 train-cache preparation.', paths)
print(json.dumps(dict(status=record['status'], title_length=record['title_length'], exact_ref_status=record.get('exact_ref_status'))), flush=True)
