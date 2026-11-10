"""Reconcile successful submission before a local append-only registry collision."""
import json
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from kaggle_job import registry
from common import artifact

docs = reenter()
progress('PRE-STEP 5e/local submission registry repair: authority=AUTHORIZATION.md fix-1 and fix-3; duplicate check=successful private kernel identity and single SaveKernel transport, original local failure retained; account=none/GPU=0. Do not submit dev1 again. Append a distinct operation ID and repair only local helper imports/registry naming for remaining first submissions.')
base = Path('outputs/v16_20261108T162135Z/v20b')
folder = base/'baseline-gen-dev1-assets'
result_path = folder/'submission-result-after-local-lock.json'
result, saved = read(result_path), read(folder/'submission.json')
assert result['status'] == 'SUBMITTED_VERIFIED_PRIVATE_T4'
assert saved['version'] == 1 and not saved['error']
assert result['ref'] == saved['ref'].removeprefix('/code/')
transport = [read(p) for p in (folder/'submission-transport').glob('http-*.json')]
calls = [row for row in transport if row['endpoint'].endswith('SaveKernel')]
assert len(calls) == 1 and calls[0]['http_status'] == 200
old_rows = [json.loads(line) for line in Path('registry/v20-runs.jsonl').read_text().splitlines() if line.strip()]
assert len([r for r in old_rows if r['run_id'] == folder.name]) == 1
assert not any(r['run_id'] == folder.name+'-after-local-lock' for r in old_rows)
registry(dict(run_id=folder.name+'-after-local-lock', utc=utc(), kind='gpu_kaggle',
              account=read(folder/'spec.json')['account'], ref=result['ref'],
              status=result['status'], gpu_ledger='registry/v20-gpu-ledger.jsonl',
              evidence=artifact(result_path), reconciliation='Local registry append failed after successful verified submission; no new remote call'))
dest = base.parent/'v21/baseline-local-registry-repair-v1'
dest.mkdir(exist_ok=False)
for name in ['submit_gpu_after_local_lock.py', 'dispatch_baselines_after_upload.py', 'reconcile_baseline_registry_2128.py']:
    shutil.copyfile(Path('.qa/v21/scripts')/name, dest/name)
evidence = dict(utc=utc(), status='SUBMITTED_KERNEL_RECONCILED_NO_RESUBMISSION', reentry_documents=docs,
    original_failure=artifact(folder/'submission-result.json'), submitted_result=artifact(result_path),
    submission=artifact(folder/'submission.json'), successful_save_calls=len(calls),
    diagnosis='The original local lock failure already occupied run_id. The sole real submit succeeded and was verified private before the local registry uniqueness assertion. Preserve both receipts, append a distinct operation entry, and fix helper module lookup and operation naming for the remaining owners.',
    registry_entry_id=folder.name+'-after-local-lock', repaired_helper=artifact(dest/'submit_gpu_after_local_lock.py'),
    new_remote_calls=0, new_reservations=0, metric_calls=0)
(dest/'evidence.json').write_text(json.dumps(evidence, indent=2)+'\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+utc()+' — resolved local baseline registry collision\n\n'
        '- Item: dev1 first real submission succeeded, then local registry append found the earlier lock-failure operation ID.\n'
        '- Evidence: `'+str(dest/'evidence.json')+'`; one successful SaveKernel, version 1, private T4 verified.\n'
        '- Attempts: one remote submission, no retry; original failed local receipt preserved.\n'
        '- Next alternative: reconcile the successful original job, append a distinct registry operation ID, and use that local naming repair for remaining first submissions.\n'
        '- User decision: none; local tooling repair under fix-1.\n')
progress('RESULT 5e/local registry repair: sole successful dev1 kernel retained; appended success record without changing failure evidence or quota reservation. Evidence='+str(dest/'evidence.json'))
checkpoint('v21 reconcile successful baseline submit after local registry collision',
    'Continue first submissions of baseline dev2/dev3/dev4 only; poll the already-created dev1 kernel, then verify the original private metric cache.',
    [dest, 'registry/v20-runs.jsonl', 'docs/v21/BLOCKED.md'])
print(json.dumps(evidence))
