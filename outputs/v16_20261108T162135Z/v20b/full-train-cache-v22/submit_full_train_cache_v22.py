"""Verify original private bindings and first-submit the full-cache CPU audit."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    folder = root / 'v20b/full-train-cache-v22'
    spec = read(pin(folder / 'spec.json')['path'])
    inputs = read(pin(folder / 'inputs.json')['path'])
    assert not (folder / 'submission-intent.json').exists()
    assert not (folder / 'submission.json').exists()
    assert not spec['gpu'] and spec['account'] == 'lquangnhtt'
    prepared = pin(root / 'v22/full-cache-launch-binding-v1/receipt.json')
    preparation = read(prepared['path'])
    assert preparation['status'] == 'BOUND_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
    assert preparation['sources'] == 570 and preparation['samples'] == 3990
    assert spec['timeout_s'] == preparation['timeout_seconds'] == 6720
    plan = preparation['access_plan']
    assert pin(plan['path']) == plan
    verified_path = root / 'v21/recipient-verification/2026-11-11T143022.070202+0000/result.json'
    verified_pin = pin(verified_path)
    verified = read(verified_path)
    assert verified['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert verified['plan'] == plan and verified['account'] == spec['account']
    assert len(verified['inputs']) == 42
    assert {row['ref'] for row in verified['inputs']} == set(spec['kernels'])
    for row in verified['inputs']:
        assert pin(row['receipt']['path']) == row['receipt']
    prior = root / 'v20b/f0-cache-io-r1-v22'
    prior_spec = read(pin(prior / 'spec.json')['path'])
    prior_inputs = read(pin(prior / 'inputs.json')['path'])
    assert spec['datasets'] == prior_spec['datasets']
    for key in ('offline_bootstrap', 'model_files', 'gate_archive', 'gate_members'):
        assert inputs[key] == prior_inputs[key]
    assert read(pin(prior / 'collected/f0-cache-io/result.json')['path'])['status'] == 'PASS_ORIGINAL_TRAIN_CACHE_CPU_IO_PROFILE'
    assert not any(row['ref'] == spec['ref'] for row in read(root / 'v20b/kaggle-runs.json')['runs'])
    for owner in preparation['original_owners']:
        for key in ('audio_collection', 'ec_collection', 'audio_submission', 'ec_submission', 'result'):
            assert pin(owner[key]['path']) == owner[key]
    progress('PRE-STEP v22/full-cache verified private binding: authority=v22 section 2, amendment-2, sections 5b/5e; duplicate check=absent sole submission intent/ref and 42 original COMPLETE owner receipts; account=lquangnhtt CPU/GPU=0. Recipient listing pins PASS and datasets/runtime equal the passing original CPU I/O job. No encoding, metric, audio download or training.')
    receipt = folder / 'launch-access-binding.json'
    assert not receipt.exists()
    receipt.write_text(json.dumps(dict(utc=utc(), status='PASS_ORIGINAL_FULL_CACHE_LAUNCH_BINDINGS',
        preparation=prepared, recipient_verification=verified_pin, original_io_profile=preparation['original_io_profile'],
        source_owners=42, train_sources=570, samples=3990, gpu_hours=0,
        metrics=0, new_permission_writes=0), indent=2) + '\n')
    script = folder / Path(__file__).name
    shutil.copyfile(__file__, script)
    next_action = 'Collect full-train-cache-v22 once and bind matched F0 budgets from actual full-cache timings; diagnose sparse blend bootstrap separately. No F0 training before complete feasibility.'
    progress('RESULT v22/full-cache private launch binding PASS; evidence=' + str(receipt))
    checkpoint('v22 verify full-cache launch access', next_action, [receipt, script])
    helper = '.qa/v21/scripts/phase_r_operation.py'
    subprocess.run(['python3', '-m', 'py_compile', helper], check=True)
    subprocess.run(['python3', helper, 'submit', str(folder), '--next', next_action], check=True)


if __name__ == '__main__':
    main()
