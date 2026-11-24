"""Reuse original recipient-access evidence; no API, model or metric calls."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, read, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
plan = base / 'v23/native-dev-io-preparation-v1/access-plan.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(plan)]) == plan.read_bytes()
job, = read(plan)['jobs']
assert job['account'] == 'lquangnhtt'
folder = Path(job['folder'])
assert not (folder / 'submission-intent.json').exists()
progress('PRE-STEP v23/native-dev original access evidence: authority=W.6/F0 and 5b; duplicate check=unsubmitted immutable I/O bundle, existing recipient receipts and original source identities; account=lquangnhtt/quota=0 GPU. Reuse proven private inputs without duplicate calls. Correction: original Pareto collector remains active and is preserved; its serialized peer status reads cover monitoring.')
dest = base / 'v23/native-dev-access-reuse' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
matches = {}
for rp in sorted((base / 'v21/recipient-verification').glob('*/result.json')):
    r = read(rp)
    if r.get('account') != job['account']:
        continue
    for item in r.get('inputs', []):
        if item['ref'] not in job['source_refs']:
            continue
        pin = item['receipt']
        if sha(pin['path']) != pin['sha256']:
            raise ValueError('Changed original recipient evidence')
        evidence = read(pin['path'])
        if not evidence.get('private') or evidence.get('version') != 1:
            continue
        source_pin = evidence['original_submission']
        assert sha(source_pin['path']) == source_pin['sha256']
        identity = read(source_pin['path'])
        assert identity['ref'].removeprefix('/code/') == item['ref'] and identity['version'] == 1
        collection = evidence['collection']
        assert sha(collection['path']) == collection['sha256']
        matches[item['ref']] = dict(parent_receipt=dict(path=str(rp), sha256=sha(rp)),
                                   original_recipient_receipt=pin, original_submission=source_pin,
                                   private=True, version=1, remote_byte_verification='Required in new Kaggle I/O worker')
missing = sorted(set(job['source_refs']) - set(matches))
record = dict(utc=utc(), documents=docs, account=job['account'],
              status='PASS_REUSED_ORIGINAL_PRIVATE_INPUT_ACCESS' if not missing else 'MISSING_ORIGINAL_ACCESS_EVIDENCE',
              plan=dict(path=str(plan), sha256=sha(plan)), inputs=matches, missing=missing,
              remote_calls=0, jobs=0, metrics=0, gpu_hours=0,
              datasets=job['datasets'], dataset_check='Unchanged owner-local inputs from original passing evaluator/bootstrap')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/native-dev access evidence: ' + record['status'] + '; missing=' + json.dumps(missing) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile original native-dev private access receipts',
           'Submit unique native-dev I/O job only if all original private input receipts are verified; collect original sampler report when account lock is available. Preserve original CPU pilots and Pareto collector; F1/F2 remain gated.', [dest])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'), missing=missing)))
