"""Use original owner-private source receipts for the unique CPU I/O profile."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    base = Path('outputs/v16_20261108T162135Z/v20b')
    folder = base / 'f0-cache-io-r1-v22'
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    assert not (folder / 'submission-intent.json').exists() and not (folder / 'submission.json').exists()
    assert not spec['gpu'] and spec['account'] == 'lquangnhtt' and spec['timeout_s'] == 1800
    preparation = pin(base.parent / 'v22/cache-io-owner-recovery-v2/receipt.json')
    assert read(preparation['path'])['tests'] == 31
    originals = []
    for name in ('train-audio-p21-v22', 'train-ec-p21-r1-v22'):
        source = base / name
        owner = read(pin(source / 'spec.json')['path'])
        identity = pin(source / 'submission.json')
        submitted_path = source / 'submission-result.json'
        if name == 'train-ec-p21-r1-v22':
            prior_local = read(submitted_path)
            assert prior_local['error_type'] == 'BlockingIOError' and prior_local['http_status'] is None
            submitted_path = source / 'submission-result-first-remote.json'
        submitted = pin(submitted_path)
        receipt = pin(source / 'metadata-collection.json')
        assert owner['account'] == spec['account']
        assert read(submitted['path'])['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
        assert read(identity['path'])['ref'].removeprefix('/code/') in spec['kernels']
        assert read(receipt['path'])['status'] == 'COMPLETE'
        assert all(sha(p['path']) == p['sha256'] for p in read(receipt['path'])['files'])
        boot = pin(source / 'collected/offline-bootstrap/result.json')
        assert read(boot['path'])['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
        originals.append(dict(submission=identity, private_readback=submitted, collection=receipt, bootstrap=boot))
    prior = read(base / 'train-ec-p21-r1-v22/spec.json')
    prior_inputs = read(base / 'train-ec-p21-r1-v22/inputs.json')
    assert spec['datasets'] == prior['datasets']
    assert inputs['model_files'] == prior_inputs['model_files']
    assert inputs['offline_bootstrap'] == prior_inputs['offline_bootstrap']
    assert inputs['gate_archive'] == prior_inputs['gate_archive']
    assert inputs['gate_members'] == prior_inputs['gate_members']
    assert not any(r['ref'] == spec['ref'] for r in read(base / 'kaggle-runs.json')['runs'])
    binding = folder / 'owner-access-binding.json'
    assert not binding.exists()
    progress('PRE-STEP v22/cache-I/O owner binding: authority=v22 F0 and private original-cache reuse; duplicate check=absent intent/ref and committed original p21 receipts; account=lquangnhtt CPU/GPU=0. Both private kernels belong to this account, have complete original collections and passing pinned bootstrap. Reuse the identical successfully mounted datasets/model/evidence pins; no permission change or transfer.')
    binding.write_text(json.dumps(dict(utc=utc(), status='VERIFIED_ORIGINAL_OWNER_PRIVATE_INPUTS',
        preparation=preparation, originals=originals, datasets=spec['datasets'],
        model_files=inputs['model_files'], new_permission_writes=0, metric_calls=0), indent=2) + '\n')
    shutil.copyfile(__file__, folder / Path(__file__).name)
    checkpoint('v22 bind original private cache I/O inputs',
        'Submit the uniquely bound CPU cache-I/O profile once, then collect original train caches and complete matched F0 feasibility.',
        [binding, folder / Path(__file__).name])
    helper = '.qa/v21/scripts/phase_r_operation.py'
    subprocess.run(['python3', '-m', 'py_compile', helper], check=True)
    subprocess.run(['python3', helper, 'submit', str(folder), '--next',
        'Collect the original CPU cache-I/O profile and train EC owners; no duplicate encoding or metrics. Complete 570-source cache and measured common budget before F0.'], check=True)


if __name__ == '__main__':
    main()
