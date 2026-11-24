"""Submit only the prepared native-compatible owners using verified subset access."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import read, sha, reenter, utc

root = Path('outputs/v16_20261108T162135Z')
def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))

reenter()
preparation = pin(root / 'v22/native-train-jobs-v2/receipt.json')
prepared = read(preparation['path'])
assert prepared['status'] == 'PREPARED_NATIVE_COMPATIBLE_TRAIN_OWNERS'
union = pin(root / 'v22/train-cache-access-union-v1/lquangnhtt.json')
matches = [p for p in (root / 'v21/recipient-verification').glob('*/result.json')
    if read(p).get('account') == 'lquangnhtt'
    and read(p).get('status') == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    and read(p).get('plan', {}).get('sha256') == union['sha256']]
assert matches
verification = pin(sorted(matches)[-1])
refs = {item['ref']: item for item in read(verification['path'])['inputs']}
datasets = [p for p in (root / 'v22/binary-evidence-transport-v1/private-access').glob('*/result.json')
    if read(p).get('account') == 'lquangnhtt' and read(p).get('status') == 'VERIFIED_PRIVATE_ACCESS']
assert datasets
dataset_pin = pin(sorted(datasets)[-1])
helper = '.qa/v21/scripts/phase_r_operation.py'
subprocess.run(['python3', '-m', 'py_compile', helper], check=True)
for job in prepared['jobs']:
    folder = Path(job['folder'])
    if (folder / 'submission-intent.json').exists() or (folder / 'submission.json').exists():
        print(json.dumps(dict(job=folder.name, status='PRESERVE_ORIGINAL_IDENTITY')), flush=True)
        continue
    old = Path(job['prior_plan']['path']).parent
    if job['recovery']:
        assert read(old / 'metadata-collection.json')['status'] == 'ERROR'
        assert read(old / 'collected/train-audio/failure.json')['samples_completed'] == 0
    else:
        assert not (old / 'submission-intent.json').exists() and not (old / 'submission.json').exists()
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    pin(spec['script'])
    assert not spec['gpu'] and spec['account'] == 'lquangnhtt'
    assert set(spec['kernels']) == set(job['source_refs']) <= set(refs)
    assert read(dataset_pin['path'])['dataset'] in spec['datasets']
    assert inputs['offline_bootstrap']['account'] == 'lquangnhtt'
    assert not any(row['ref'] == spec['ref'] for row in read(root / 'v20b/kaggle-runs.json')['runs'])
    for ref in spec['kernels']:
        assert sha(refs[ref]['receipt']['path']) == refs[ref]['receipt']['sha256']
    binding = dict(utc=utc(), status='VERIFIED_NATIVE_TRAIN_SUBSET_ACCESS', preparation=preparation,
        original_union=union, original_verification=verification, original_binary_access=dataset_pin,
        subset=sorted(spec['kernels']), expected_kaggle_download_bytes=job['expected_kaggle_download_bytes'],
        mac_audio_download_bytes=0, recovery=job['recovery'], new_permission_writes=0)
    with (folder / 'access-binding.json').open('x') as stream:
        json.dump(binding, stream, indent=2)
        stream.write('\n')
    shutil.copyfile(__file__, folder / Path(__file__).name)
    run = subprocess.run(['python3', helper, 'submit', str(folder), '--next',
        'Preserve original cache jobs and blend collector; complete all 570 train sources, measure real cache I/O, then bind matched F0 budgets.'])
    print(json.dumps(dict(job=folder.name, returncode=run.returncode)), flush=True)
    if run.returncode:
        break
