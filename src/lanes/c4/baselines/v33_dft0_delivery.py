"""Bind an unchanged C2 worker/package to C4's no-X and output-only variant."""
import copy
import hashlib
import json
from pathlib import PurePosixPath

from src.lanes.c4.baselines.dft0_command import derive_dft0
from src.lanes.c4.baselines.v33_contract import require
from src.lanes.c4.baselines.v33_training import validate_training

VALUES = ('latent_source', 'steps', 'frames', 'halo_frames', 'width', 'accumulation',
          'lr', 'seed', 'precision', 'save_every', 'session_seconds', 'run_gpu_hours',
          'require_sources', 'probe_sources')
FLAGS = ('no_x', 'gradient_checkpointing', 'disable_cudnn')


def argv_from_spec(spec):
    """Canonical explicit argv; three mount paths are resolved by unchanged C2 code."""
    require(spec.get('mode') == 'train', 'A C2 training package is required')
    recipe = spec['recipe']
    values = VALUES + (('latent_contract_sha256',) if recipe.get('latent_source') == 'sonic' else ())
    require(set(recipe) == set(values+FLAGS+('resume', 'resume_sha256')),
            'C2 recipe fields changed; review prospectively')
    require(recipe['resume'] is None and recipe['resume_sha256'] is None,
            'Fresh paired recipe required; never import an IAD checkpoint')
    data = spec['c3_data']
    require(data['split'] == 'POOL_TRAIN', 'Only C3 POOL_TRAIN input')
    tokens = ['--manifest', 'C3_MANIFEST_BY_SHA256', '--manifest-sha256', data['result_sha256'],
              '--split-lock-sha256', data['split_lock_sha256'], '--data-root', 'C3_MANIFEST_PARENT',
              '--vae-dir', 'PINNED_VAE_DIRECTORY', '--output', spec['output_name'],
              '--code-commit', spec['code_commit']]
    for field in values:
        if recipe[field] is not None:
            tokens += ['--'+field.replace('_','-'), str(recipe[field])]
    for field in FLAGS:
        require(type(recipe[field]) is bool, 'Explicit boolean C2 flags required')
        if recipe[field]:
            tokens.append('--'+field.replace('_','-'))
    return tokens


def derive_spec(original, output):
    require(original['recipe']['no_x'] is False, 'Original C2 arm must use X')
    result = copy.deepcopy(original)
    result['recipe']['no_x'] = True
    result['output_name'] = output
    # Canonical argv ordering is immaterial to the worker Namespace; compare maps.
    from src.lanes.c4.baselines.dft0_command import parse_options
    require(parse_options(argv_from_spec(result)) == parse_options(
        derive_dft0(argv_from_spec(original), output=output)), 'Changed matched recipe')
    return result


def validate_delivery(delivery):
    if delivery.get('schema') == 'sc203-c4-dft0-e3-v1':
        from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery
        return validate_e3_delivery(delivery)
    contract = validate_training(delivery['training_contract'])
    original, derived = delivery['c2_spec'], delivery['dft0_spec']
    require(derive_spec(original, derived['output_name']) == derived,
            'C4 may only change no_x and output_name')
    require(contract['iad_argv'] == argv_from_spec(original)
            and contract['dft0_argv'] == derive_dft0(contract['iad_argv'], output=derived['output_name']),
            'Delivery argv and executable C2 spec differ')
    require(original['code_commit'] == contract['c2_commit'], 'Delivery C2 commit differs')
    expected_files = {'test_iad.py'}
    for name, expected in contract['c2_file_hashes'].items():
        path = PurePosixPath(name)
        require(len(path.parts) == 5, 'Only the reviewed flat IAD package is supported')
        embedded = 'iad/'+path.name; expected_files.add(embedded)
        raw = delivery['c2_files'][embedded].encode()
        require(hashlib.sha256(raw).hexdigest() == expected == original['embedded_hashes'][embedded],
                'C2 source bytes or package binding changed')
    require(set(delivery['c2_files']) == expected_files
            and set(original['embedded_hashes']) == expected_files, 'Unexpected embedded C2 code')
    test_hash = hashlib.sha256(delivery['c2_files']['test_iad.py'].encode()).hexdigest()
    require(test_hash == original['embedded_hashes']['test_iad.py'], 'Mechanics tests changed')
    worker_hash = hashlib.sha256(delivery['c2_worker_source'].encode()).hexdigest()
    require(worker_hash == delivery['c2_worker_sha256'], 'C2 worker changed')
    raw = delivery['mechanics_result_text']
    require(hashlib.sha256(raw.encode()).hexdigest() == contract['mechanics_result_sha256'],
            'Mechanics result changed')
    proof = json.loads(raw)
    require(proof.get('status') == 'COMPLETE_IAD_MECHANICS' and proof.get('all_pass') is True
            and proof['full_vae']['pass_'] is True and all(row['pass'] is True for row in proof['tests']),
            'C2 mechanics must pass before training')
    tested = delivery['mechanics_source_hashes']
    require(all(tested.get(p) == h for p,h in contract['c2_file_hashes'].items())
            and tested.get('scripts/lanes/c2/iad_worker.py') == worker_hash
            and tested.get('tests/lanes/c2/test_iad.py') == test_hash,
            'Mechanics did not cover the delivered C2 code')
    return delivery
