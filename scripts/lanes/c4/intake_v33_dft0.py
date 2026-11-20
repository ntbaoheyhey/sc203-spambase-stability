"""Read an immutable C2 smoke delivery and its private remote mechanics evidence.

Only code and small JSON metadata are handled on the Mac. No model, waveform,
checkpoint, or numerical test is executed or downloaded by this intake.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from account_pool_c4 import metadata
from guards import check_local, ROOT
from kaggle_access import authenticate, output_pages
from src.lanes.c4.baselines.dft0_command import derive_dft0, parse_options
from src.lanes.c4.baselines.v33_dft0_delivery import (
    argv_from_spec, derive_spec, validate_delivery)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_bytes(commit, name):
    return subprocess.check_output(['git', 'show', commit+':'+name], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c2-delivery-commit', required=True)
    parser.add_argument('--c2-ack', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check_local(ROOT)
    assert args.output.parent == Path('outputs/lanes/c4/inputs/v33')
    assert not args.output.exists(), 'Keep immutable intake evidence'
    delivery_commit = args.c2_delivery_commit
    assert len(delivery_commit) == 40
    remote_head = subprocess.check_output(
        ['git', 'ls-remote', 'origin', 'refs/heads/lane/c2-method-b'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', delivery_commit, remote_head], check=True)
    recipe_path = 'outputs/lanes/c2/shared_smoke_recipe_v33.json'
    official_raw = git_bytes(delivery_commit, recipe_path)
    official = json.loads(official_raw)
    assert official['status'] == 'PROSPECTIVE_MATCHED_SMOKE'
    code_commit = official['code_commit']
    source_bytes = {p: git_bytes(code_commit, p) for p in official['source_hashes']}
    assert all(sha(raw) == official['source_hashes'][p] for p, raw in source_bytes.items())
    runtime = json.loads(source_bytes['outputs/lanes/c2/v33_runtime.json'])
    assert runtime == official['wheel_archive']
    files = {'iad/'+Path(p).name: raw.decode() for p, raw in source_bytes.items()
             if p.startswith('src/lanes/c2/iad/')}
    files['test_iad.py'] = source_bytes['tests/lanes/c2/test_iad.py'].decode()
    original = dict(mode='train', output_name='iad-train', runtime=runtime,
                    code_commit=code_commit, recipe=official['recipe'], c3_data=official['c3_data'],
                    embedded_hashes={p: sha(raw.encode()) for p, raw in files.items()})
    iad_argv = argv_from_spec(original)
    template = list(official['iad_argv_template'])
    assert template[:3] == ['python', '-m', 'iad.train']
    substitutions = {'{C3_ROOT}/result.json': 'C3_MANIFEST_BY_SHA256',
                     '{C3_ROOT}': 'C3_MANIFEST_PARENT', '{VAE_DIR}': 'PINNED_VAE_DIRECTORY',
                     '{OUTPUT}': original['output_name']}
    assert parse_options([substitutions.get(v, v) for v in template[3:]]) == parse_options(iad_argv)
    derived = derive_spec(original, 'c4-v33-dft0-e2a')
    proof = json.loads(git_bytes(delivery_commit, 'outputs/lanes/c2/iad_mechanics_verified_v33.json'))
    manifest = json.loads(git_bytes(delivery_commit,
        'outputs/lanes/c2/jobs/c2-iad-mechanics-r2/manifest.json'))
    assert proof['source_commit'] == code_commit and proof['source_hashes'] == official['source_hashes']
    expected_result = git_bytes(delivery_commit, proof['result_path'])
    assert sha(expected_result) == proof['result_sha256'] == official['mechanics_result_sha256']
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == proof['version']
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', proof['kernel_ref'])
    assert observed['private'] and observed['version'] == proof['version']
    assert observed['source_sha256'] == manifest['script_sha256']
    remote_script = git_bytes(delivery_commit, 'outputs/lanes/c2/jobs/c2-iad-mechanics-r2/run.py')
    assert sha(remote_script) == observed['source_sha256']
    import requests
    found = []
    for page in output_pages(api, proof['kernel_ref']):
        for entry in page.files:
            if entry.file_name == 'iad-mechanics/result.json':
                try:
                    with requests.get(entry.url, timeout=60, stream=True) as response:
                        response.raise_for_status()
                        payload = bytearray()
                        for chunk in response.iter_content(65536):
                            payload.extend(chunk)
                            assert len(payload) < 5000000, 'Expected only a small result receipt'
                except requests.RequestException as error:
                    raise RuntimeError('C2 result metadata read failed: '+type(error).__name__) from None
                found.append(bytes(payload))
    assert found == [expected_result], 'Independent remote C2 mechanics result mismatch'
    stage_path = Path('outputs/lanes/c4/jobs/c4-v33-stage8-verify-r2/collected/c4-v33-stage8-verify/result.json')
    stage = json.loads(stage_path.read_text())
    stage_proof_path = Path('outputs/lanes/c4/provenance/c4-v33-stage8-verify-r2_verified.json')
    stage_proof = json.loads(stage_proof_path.read_text())
    assert stage['all_pass'] and stage_proof['all_pass'] and stage_proof['private_verified']
    assert sha(stage_path.read_bytes()) == stage_proof['result_sha256']
    assert stage['binding']['result_sha256'] == original['c3_data']['result_sha256']
    assert stage['binding']['split_lock_sha256'] == original['c3_data']['split_lock_sha256']
    kernels = ['aajayagh/sc203-v25-k0-stage-aajayagh-r1', original['c3_data']['kernel_ref']]
    kernel_pins = [metadata(authenticate(ref.split('/')[0]), 'kernel', ref) for ref in kernels]
    assert all(row['private'] for row in kernel_pins)
    stage_pin = next(row for row in kernel_pins if row['ref'] == stage['binding']['source']['ref'])
    assert all(stage_pin[k] == v for k, v in stage['binding']['source'].items())
    dataset = metadata(authenticate(runtime['dataset_ref'].split('/')[0]), 'dataset', runtime['dataset_ref'])
    assert dataset['private']
    contract = dict(schema='sc203-c4-training-v1', study='v33', split='POOL_TRAIN',
        official_split='train', bucket='E2a', allocated_gpus=official['allocated_gpus'],
        c2_commit=code_commit, c3_commit=stage['binding']['pool_commit'],
        manifest_sha256=original['c3_data']['result_sha256'],
        split_lock_sha256=original['c3_data']['split_lock_sha256'],
        mechanics_result_sha256=proof['result_sha256'], c2_ack_message=args.c2_ack,
        c2_file_hashes={p: h for p, h in official['source_hashes'].items() if p.startswith('src/lanes/c2/iad/')},
        iad_argv=iad_argv, dft0_argv=derive_dft0(iad_argv, output=derived['output_name']),
        server_timeout_s=official['server_timeout_s'],
        setup_allowance_s=official['server_timeout_s']-original['recipe']['session_seconds'])
    delivery = dict(schema='sc203-c4-dft0-delivery-v1', utc=datetime.now(timezone.utc).isoformat(),
        c2_delivery_commit=delivery_commit, c2_remote_head_at_read=remote_head,
        c2_official_recipe_path=recipe_path, c2_official_recipe_sha256=sha(official_raw),
        c2_spec=original, dft0_spec=derived, c2_files=files,
        c2_worker_source=source_bytes['scripts/lanes/c2/iad_worker.py'].decode(),
        c2_worker_sha256=official['source_hashes']['scripts/lanes/c2/iad_worker.py'],
        mechanics_result_text=expected_result.decode(), mechanics_source_hashes=proof['source_hashes'],
        mechanics_remote_verification=dict(**observed, result_sha256=sha(found[0]), independent_readback=True),
        training_contract=contract, stage8_binding=stage['binding'],
        stage8_proof=dict(path=str(stage_proof_path), sha256=sha(stage_proof_path.read_bytes())),
        kernel_sources=kernels, kernel_source_pins=kernel_pins,
        dataset_sources=[runtime['dataset_ref']], dataset_source_pins=[dataset],
        local_audio_reads=0, local_model_calls=0, scientific_quality_evaluated=False)
    validate_delivery(delivery)
    args.output.write_text(json.dumps(delivery, indent=2, allow_nan=False)+'\n')
    print(json.dumps(dict(path=str(args.output), sha256=sha(args.output.read_bytes()),
        c2_commit=code_commit, remote_mechanics_verified=True,
        reserved_gpu_hours=contract['server_timeout_s']*contract['allocated_gpus']/3600)))


if __name__ == '__main__':
    main()
