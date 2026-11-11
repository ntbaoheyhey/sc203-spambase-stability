"""Complete authenticated owner inventory after ambiguous SaveKernel HTTP400."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from remote_v20c import Session

reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/bootstrap-binary-evidence-v22-r1'
dest = base/'v22/binary-submit-identity-v2'
assert not dest.exists()
assert not (folder/'submission.json').exists()
assert read(folder/'submission-result.json')['http_status'] == 400
spec = read(folder/'spec.json')
prior = read(base/'v22/binary-submit-diagnosis-v1/receipt.json')
assert prior['status'] == 'PARKED_AMBIGUOUS_SUBMISSION'
progress('PRE-STEP v22/reconcile binary-verifier identity: authority=v22 5c/5e; duplicate check=one rejected SaveKernel, no returned identity, original receipt preserved. Previous filtered inventory was empty and GetKernel returned 403, so it did not prove absence. Read the complete authenticated owner listing without search/user filters and require an existing known owner as positive control; account=lquangnhtt, GPU=0. No submit, metric, audio or model call.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
session = Session(spec['account'], dest/'transport', {'ListKernels','GetKernelSessionStatus'}, read_only_account_lock=True)
try:
    listed = []
    for page in range(1,101):
        session.operation = 'v22_complete_authenticated_owner_inventory'
        items = session.api.kernels_list(mine=True, page=page, page_size=100)
        for row in items:
            ref = row.ref.removeprefix('/code/')
            if ref.startswith(spec['account']+'/sc203'):
                listed.append(dict(ref=ref, title=row.title))
        if len(items) < 100:
            break
    else:
        raise RuntimeError('Incomplete owner inventory')
    known = read(base/'v20b/bootstrap-expanded-metadata-v22/submission.json')['ref'].removeprefix('/code/')
    positive = any(row['ref'] == known for row in listed)
    matches = [row for row in listed if row['ref']==spec['ref'] or row['title']==spec['title']]
    session.operation = 'v22_known_owner_status_positive_control'
    known_status = session.api.kernels_status(known).status.name
finally:
    session.close()
record = dict(utc=utc(), status='REJECTED_NO_REMOTE_IDENTITY' if positive and not matches else 'PARKED_AMBIGUOUS_SUBMISSION',
    ref=spec['ref'], complete_listing_pages=page, sc203_kernels=listed, exact_matches=matches,
    positive_control=dict(ref=known, listed=positive, status=known_status), original_http_status=400,
    original_submission_result=dict(path=str(folder/'submission-result.json'),sha256=sha(folder/'submission-result.json')),
    new_jobs=0, metric_calls=0, gpu_hours=0,
    diagnosis='Complete authenticated owner inventory with a listed and status-readable known owner determines identity presence. HTTP403 is retained as nondiagnostic. Shortening the title/ref is an operational remedy hypothesis; the server did not disclose the original HTTP400 cause.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
paths=[dest]
if record['status']=='REJECTED_NO_REMOTE_IDENTITY':
    target=base/'v20b/binary-evidence-v22'
    assert not target.exists()
    target.mkdir()
    for name in ('run.py','inputs.json'):
        shutil.copyfile(folder/name,target/name)
    replacement=dict(spec,ref=spec['account']+'/sc203-v20-binary-evidence-v22-20261110',
        title='SC203 v20 binary evidence v22 20261110',script=str(target/'run.py'))
    assert sha(replacement['script'])==spec['script_sha256']
    (target/'spec.json').write_text(json.dumps(replacement,indent=2)+'\n')
    (target/'recovery.json').write_text(json.dumps(dict(original_folder=str(folder),
        diagnosis=dict(path=str(dest/'receipt.json'),sha256=sha(dest/'receipt.json')),
        identical_payload=True,infrastructure_recovery=2,change='short operational title and ref only'),indent=2)+'\n')
    (folder/'absence-reconciliation.json').write_text(json.dumps(record,indent=2)+'\n')
    (folder/'latest-status.json').write_text(json.dumps(dict(utc=utc(),ref=spec['ref'],status='REJECTED_NO_JOB',evidence=str(dest/'receipt.json')))+'\n')
    subprocess.run(['python3','-m','py_compile',str(target/'run.py')],check=True)
    paths += [target,folder/'absence-reconciliation.json',folder/'latest-status.json']
progress('RESULT v22/binary identity reconciliation: '+record['status']+'; evidence='+str(dest/'receipt.json')+'; no job submitted.')
checkpoint('v22 reconcile complete binary verifier owner inventory',
    'Submit short-name identical verifier only if absence is proven; prepare original partition 21 train-audio cache.',paths)
print(json.dumps(dict(status=record['status'],known_listed=positive,known_status=known_status,sc203_count=len(listed),matches=matches)),flush=True)
