"""Bind the historical codec owner receipt to live private identity, no resubmit."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from remote_v20c import Session

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/codec-score-dev-2'
dest = base/'v21/legacy-codec-owner-v1'
assert not dest.exists()
spec, saved = read(folder/'spec.json'), read(folder/'submission.json')
ref = saved['ref'].removeprefix('/code/')
assert ref == spec['ref'] and spec['account'] == 'lquangnhtt'
assert sha(spec['script']) == spec['script_sha256']
ledger = [json.loads(line) for line in subprocess.check_output(['git', 'show', 'HEAD:registry/v20-runs.jsonl'], text=True).splitlines()]
matches = [row for row in ledger if row['run_id'] == folder.name]
assert len(matches) == 1 and matches[0]['ref'] == ref and matches[0]['account'] == spec['account']
assert matches[0]['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
assert sha(matches[0]['evidence']['path']) == matches[0]['evidence']['sha256']
summary = folder/'summary-collection.json'
assert read(summary)['status'] == 'COMPLETE'
for pin in read(summary)['files']:
    assert sha(pin['path']) == pin['sha256']
progress('PRE-STEP R/legacy codec owner reconciliation: authority=AUTHORIZATION.md fix-1 and Phase R; duplicate check=committed historical run ledger and submission-result hash, original COMPLETE summary and all collected hashes; account=lquangnhtt, GPU=0. The stronger local observer preflight found submission.json untracked; reconcile its original live identity instead of creating another job.')
dest.mkdir()
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
session = None
try:
    session = Session(spec['account'], dest/'transport', {'GetKernel', 'GetKernelSessionStatus'}, read_only_account_lock=True)
    assert session.api.kernels_status(ref).status.name == 'COMPLETE'
    query = ApiGetKernelRequest(); query.user_name, query.kernel_slug = ref.split('/')
    with session.api.build_kaggle_client() as client:
        value = client.kernels.kernels_api_client.get_kernel(query)
    assert value.metadata.is_private and value.metadata.current_version_number == saved['version']
    assert hashlib.sha256(value.blob.source.encode()).hexdigest() == spec['script_sha256']
finally:
    if session: session.close()
record = dict(utc=utc(), status='ORIGINAL_LEGACY_CODEC_OWNER_RECONCILED', documents=docs,
    ref=ref, original_saved_kernel_id=saved['kernel_id'], version=saved['version'], private=True,
    script_sha256=spec['script_sha256'], historical_submission=matches[0],
    summary_collection=dict(path=str(summary), sha256=sha(summary), files_verified=len(read(summary)['files'])),
    new_jobs=0, metric_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
paths = [dest, folder/'submission.json', folder/'submission-result.json', folder/'submission-intent.json', summary]
paths += [pin['path'] for pin in read(summary)['files']]
progress('RESULT R/legacy owner reconciliation: live private version/source and original committed registry agree; complete original summary hashes pass; no new job. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 reconcile original legacy codec owner receipts',
    'Continue only the original dev2 metadata collection with the bounded observer; preserve all original scores and complete the descriptive codec report when every receipt is available.', paths)
print(json.dumps(dict(status=record['status'], evidence=str(dest/'receipt.json'))), flush=True)
