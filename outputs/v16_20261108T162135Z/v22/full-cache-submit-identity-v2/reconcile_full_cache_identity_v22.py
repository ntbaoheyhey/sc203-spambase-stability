"""Prove rejection using complete authenticated inventory and a positive control."""
import json
import os
from pathlib import Path
import shutil
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from remote_v20c import Session

reenter()
root = Path('outputs/v16_20261108T162135Z')
folder = root / 'v20b/full-train-cache-v22'
dest = root / 'v22/full-cache-submit-identity-v2'
assert not dest.exists() and not (folder / 'submission.json').exists()
spec = read(folder / 'spec.json')
assert read(folder / 'submission-result.json')['http_status'] == 400
assert read(root / 'v22/full-cache-submit-diagnosis-v1/receipt.json')['status'] == 'PARKED_AMBIGUOUS_SUBMISSION'
progress('PRE-STEP v22/complete full-cache identity reconciliation: authority=v22 sections 5b/5c/5e; duplicate check=preserved original HTTP400 and no returned identity, zero recovery; account=lquangnhtt/GPU=0. Filtered listing was empty and exact GetKernel returned nondiagnostic 403. Use complete authenticated owner listing without search/user filters and known original sparse owner as positive control; no job, download or metric.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
session = Session(spec['account'], dest / 'transport', {'ListKernels', 'GetKernelSessionStatus'}, read_only_account_lock=True)
try:
    listed = []
    for page in range(1, 101):
        session.operation = 'v22_complete_authenticated_owner_inventory'
        items = session.api.kernels_list(mine=True, page=page, page_size=100)
        for row in items:
            ref = row.ref.removeprefix('/code/')
            if ref.startswith(spec['account'] + '/sc203'):
                listed.append(dict(ref=ref, title=row.title))
        if len(items) < 100:
            break
    else:
        raise RuntimeError('Incomplete authenticated owner inventory')
    known = read(root / 'v20b/blend-sparse-check-v22/submission.json')['ref'].removeprefix('/code/')
    positive = any(row['ref'] == known for row in listed)
    matches = [row for row in listed if row['ref'] == spec['ref'] or row['title'] == spec['title']]
    session.operation = 'v22_original_owner_positive_control'
    known_status = session.api.kernels_status(known).status.name
finally:
    session.close()
record = dict(utc=utc(), status='REJECTED_NO_REMOTE_IDENTITY' if positive and not matches else 'PARKED_AMBIGUOUS_SUBMISSION',
    ref=spec['ref'], listing_pages=page, sc203_kernels=listed, exact_matches=matches,
    positive_control=dict(ref=known, listed=positive, status=known_status), original_http_status=400,
    original_submission_result=dict(path=str(folder / 'submission-result.json'), sha256=sha(folder / 'submission-result.json')),
    new_jobs=0, metric_calls=0, gpu_hours=0,
    diagnosis='Authenticated complete owner inventory with listed and status-readable original owner determines presence. HTTP403 remains nondiagnostic. The original HTTP400 cause is not known; smaller source transport is a concrete remedy hypothesis.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
paths = [dest]
if record['status'] == 'REJECTED_NO_REMOTE_IDENTITY':
    (folder / 'absence-reconciliation.json').write_text(json.dumps(record, indent=2) + '\n')
    (folder / 'latest-status.json').write_text(json.dumps(dict(utc=utc(), ref=spec['ref'], status='REJECTED_NO_JOB', evidence=str(dest / 'receipt.json'))) + '\n')
    paths += [folder / 'absence-reconciliation.json', folder / 'latest-status.json']
progress('RESULT v22/full-cache owner inventory: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v22 reconcile complete full-cache owner inventory', 'Prepare the smaller original-owner-metadata full-cache recovery after proven absence; submit unique sparse bootstrap recovery and preserve all original seals.', paths)
print(json.dumps(dict(status=record['status'], known_listed=positive, known_status=known_status, matched=matches, kernels=len(listed))), flush=True)
