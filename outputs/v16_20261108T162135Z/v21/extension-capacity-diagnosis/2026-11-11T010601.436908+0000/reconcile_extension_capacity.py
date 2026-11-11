"""Reconcile one rejected extension request using read-only owner evidence."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from remote_v20c import Session
from quota_sdk import fetch_quota
from common import artifact

docs = reenter()
base = Path('outputs/v16_20261108T162135Z/v20b')
root = base.parent/'v21'
folder = base/'extension-render-1'
spec, saved = read(folder/'spec.json'), read(folder/'submission.json')
assert saved['kernel_id'] == saved['version'] == 0 and saved['ref'] == ''
assert saved['error'] == 'Maximum batch GPU session count of 2 reached.'
assert not (folder/'rejected-no-job.json').exists()
for label in ['v21c fix-1', 'v21c fix-3 / section 5e']:
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## '+label+'\n') == 1
    assert Path('docs/v21/STATE.md').read_text().count(label) == 1
collector = read(root/'fix-1/collector-reconciled.json')
assert subprocess.run(['ps', '-p', str(collector['original_collector_pid'])], stdout=subprocess.DEVNULL).returncode != 0
assert sha(collector['receipt']['path']) == collector['receipt']['sha256']
assert all(sha(row['path']) == row['sha256'] for row in read(collector['receipt']['path'])['files'])
progress('PRE-STEP R/extension capacity diagnosis: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=zero kernel ID/version and server concurrency rejection, preserve single SaveKernel evidence and verify full owner listing; account='+spec['account']+', read-only/GPU=0. Exact-once authorization and original collector hashes verified; no watcher restart or metric call.')
dest = root/'extension-capacity-diagnosis'/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
session = Session(spec['account'], dest/'transport', {'ListKernels','GetAcceleratorQuotaStatistics','GetKernelSessionStatus'}, read_only_account_lock=True)
try:
    seen = []
    for page in range(1, 101):
        session.operation = 'v21_reconcile_extension_rejection_owner_listing'
        items = session.api.kernels_list(mine=True, page=page, page_size=100)
        seen.extend(dict(ref=x.ref, title=x.title) for x in items if 'sc203' in x.ref.lower())
        if len(items) < 100:
            break
    else:
        raise RuntimeError('Owner listing incomplete')
    assert not any(x['ref'].removeprefix('/code/') == spec['ref'] or x['title'] == spec['title'] for x in seen)
    session.operation = 'v21_read_fresh_quota_after_capacity_rejection'
    q = fetch_quota(session.api).gpu_quota
    quota = dict(used=q.time_used.total_seconds()/3600, reserved=q.time_reserved.total_seconds()/3600,
                 available=(q.total_time_allowed-q.time_used-q.time_reserved).total_seconds()/3600)
    statuses = []
    for item in read(base/'kaggle-runs.json')['runs']:
        if not item.get('gpu') or item['account'] != spec['account']:
            continue
        peer = Path(item['folder'])
        if not (peer/'submission.json').exists():
            continue
        identity = read(peer/'submission.json')
        if not identity.get('kernel_id') or not identity.get('ref'):
            continue
        ref = identity['ref'].removeprefix('/code/')
        session.operation = 'v21_read_existing_sc203_gpu_status'
        statuses.append(dict(ref=ref, status=session.api.kernels_status(ref).status.name))
finally:
    session.close()
transport = [read(p) for p in (folder/'submission-transport').glob('http-*.json')]
calls = [x for x in transport if x['endpoint'].endswith('SaveKernel')]
assert len(calls) == 1
record = dict(utc=utc(), status='REJECTED_NO_JOB', account=spec['account'], ref=spec['ref'],
    original_submission=artifact(folder/'submission.json'), original_result=artifact(folder/'submission-result.json'),
    complete_listing_pages=page, sc203_kernels=seen, original_save_calls=len(calls),
    fresh_quota_hours=quota, existing_sc203_gpu=statuses, new_jobs=0, metric_calls=0,
    original_collector_verified=True, authorizations_exact_once=True, watcher_restarts=0,
    diagnosis='Server explicitly rejected concurrency; zero identity and complete owner listing confirm no extension kernel was created. Preserve the failed request and conservative local reservation. Do not poll the empty ref or resubmit this folder. Other unique owners may proceed after their own bootstrap/assets/quota checks.',
    next='Prepare/launch independent original extension CPU owners and other accounts; retry this unexecuted source partition later via a distinct reconciled operation only when capacity is verified.')
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
(folder/'rejected-no-job.json').write_text(json.dumps(record, indent=2)+'\n')
(folder/'latest-status.json').write_text(json.dumps(dict(utc=utc(), ref=spec['ref'], status='REJECTED_NO_JOB', evidence=str(dest/'receipt.json')))+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — extension GPU capacity diagnosis\n\n- Item: extension-render-1 was rejected before job creation by the two-session account limit.\n- Evidence: `'+str(dest/'receipt.json')+'`; zero kernel ID/version, one SaveKernel, complete owner listing.\n- Attempts: one rejected request; no retry or kernel created.\n- Next alternative: preserve reservation and original request, run unique CPU/other-account owners; revisit this partition only with a distinct reconciled operation and verified capacity.\n- User decision: none for allowed alternatives; all FGD and provenance gates remain.\n')
progress('RESULT R/extension capacity diagnosis: REJECTED_NO_JOB; original collector verified and both fix entries exact-once; no new kernel or watcher restart. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 reconcile rejected extension GPU capacity', record['next'], [dest, folder/'rejected-no-job.json',folder/'latest-status.json','docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'],quota=quota,gpu_statuses=statuses,receipt=str(dest/'receipt.json'))),flush=True)
