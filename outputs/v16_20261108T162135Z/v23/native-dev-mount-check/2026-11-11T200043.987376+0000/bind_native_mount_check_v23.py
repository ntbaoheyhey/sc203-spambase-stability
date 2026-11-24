"""Use the prepared Kaggle I/O diagnostic to verify the original mounted bytes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, read, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b/f0-dev-io-v23'
assert not (folder / 'submission-intent.json').exists()
assert not (folder / 'submission.json').exists()
assert not any(row['folder'] == str(folder) for row in read(base / 'v20b/kaggle-runs.json')['runs'])
paths = [folder / n for n in ('spec.json', 'inputs.json', 'run.py')]
original = base / 'v23/native-dev-access-reuse/2026-11-11T194102.018748+0000/receipt.json'
grant = base / 'v21/private-grants/2026-11-11T194539.369498+0000/result.json'
own = base / 'v20b/baseline-gen-dev-pilot/submission-result.json'
paths += [original, grant, own]
for path in paths:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
access, permission, own_result = read(original), read(grant), read(own)
spec, inputs = read(folder / 'spec.json'), read(folder / 'inputs.json')
assert not spec['gpu'] and spec['account'] == 'lquangnhtt' and spec['timeout_s'] == 10800
assert inputs['model_calls'] == inputs['metric_calls'] == inputs['training_steps'] == 0
assert inputs['fresh_test'] is inputs['selection'] is False
assert permission['status'] == 'PRIVATE_VIEWERS_VERIFIED' and permission['kernel']['private']
assert permission['recipients'] == [spec['account']] and permission['version'] == 1
assert own_result['status'] == 'SUBMITTED_VERIFIED_PRIVATE_T4'
assert own_result['ref'].startswith(spec['account'] + '/')
assert set(access['missing']) == {permission['ref'], own_result['ref']}
assert set(access['inputs']) | set(access['missing']) == set(spec['kernels'])
for item in access['inputs'].values():
    pin = item['original_recipient_receipt']
    assert sha(pin['path']) == pin['sha256']
for key in ('before', 'after', 'original_submission'):
    assert sha(permission[key]['path']) == permission[key]['sha256']
assert all(ref.startswith(spec['account'] + '/') for ref in spec['datasets'])
progress('PRE-STEP v23/native-dev mounted verification binding: authority=W.6, 5e CPU alternatives and amendment-2; duplicate check=unsubmitted immutable native-I/O spec, no registry owner; account=lquangnhtt CPU/quota=0 GPU. Eight original recipient receipts retained; remaining sources have original same-owner private identity or verified private viewer grant. Verify recipient mount and every byte inside the already-prepared CPU diagnostic before any later scientific use. No recipient-readback claim is made for the two missing API receipts.')
dest = base / 'v23/native-dev-mount-check' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
record = dict(utc=utc(), status='PREPARED_ORIGINAL_MOUNT_VERIFICATION_ONLY', documents=documents,
              folder=str(folder), evidence={str(p): sha(p) for p in paths},
              original_recipient_refs=sorted(access['inputs']),
              own_private_source=own_result['ref'], private_granted_source=permission['ref'],
              recipient_readback_for_two_sources='Pending inside Kaggle mounted-byte diagnostic; not inferred from IAM',
              source_pins_and_scientific_guards_unchanged=True, expected_tests=inputs['expected_tests'],
              new_jobs=0, metric_calls=0, model_calls=0, gpu_hours=0, mac_audio_bytes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/native-dev CPU mount verifier ready; original preparation unchanged; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind original native-dev mounted verification',
           'Submit f0-dev-io-v23 once as the private CPU mounted-byte verifier. SaveKernel rejects inaccessible sources; worker verifies pinned hashes before audio reads and calls no model or metric. Preserve original collectors and CPU training.', [dest])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder))), flush=True)
