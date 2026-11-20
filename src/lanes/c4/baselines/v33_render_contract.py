"""Bind DFT0_ORACLE rendering to completed full E2 and fixed DEV_FIT coverage."""
import hashlib
import json

from src.lanes.c4.baselines.v33_contract import canonical_hash, digest, require, validate_fit


def validate_render_contract(contract):
    require(contract.get('schema') == 'sc203-c4-dft0-render-v1', 'Unknown DFT0 render contract')
    require(contract.get('experiment') == 'full-E2' and contract.get('latent_source') == 'oracle'
            and contract.get('arm') == 'DFT0_ORACLE', 'Only the locked full E2 oracle renderer')
    require(contract.get('split') == 'DEV_FIT' and contract.get('official_split') == 'train'
            and contract.get('gate_eligible') is False, 'Only exploratory DEV_FIT')
    require(contract.get('training_complete') is True and contract.get('parent_private') is True
            and contract.get('no_x') is True, 'A complete private no-X checkpoint is required')
    require(contract.get('training_steps') == 400 and contract.get('training_sources') == 64,
            'Smoke or incomplete training cannot be rendered as full E2')
    require(contract.get('strengths') == [1.0] and contract.get('input_x_to_model') is False,
            'DFT0 cannot consume X or sweep strengths')
    ref = contract.get('parent_ref', '')
    require(len(ref.split('/')) == 2 and ref.split('/')[1].startswith('sc203-c4-'),
            'Only an owned C4 parent checkpoint')
    require(type(contract.get('parent_version')) is int and contract['parent_version'] > 0,
            'A private parent version is required')
    require(contract.get('training_code_commit') == 'c2e18eb14ba516ceff9942aa42082f7cf0e971a7'
            and contract.get('render_code_commit') == 'dae668e5c6314fb41081e9305cefb302917c974b',
            'The matched training or tested renderer pin changed')
    for key in ['checkpoint_sha256', 'parent_source_sha256', 'parent_result_sha256',
                'parent_recipe_sha256', 'training_contract_sha256', 'dev_result_sha256',
                'membership_sha256', 'split_lock_sha256', 'input_manifest_sha256']:
        digest(contract.get(key, ''))
    require(contract.get('row_count') == 28 and contract.get('row_start') == 0
            and len(contract.get('row_ids', [])) == len(set(contract.get('row_ids', []))) == 28
            and len(contract.get('source_ids', [])) == len(set(contract.get('source_ids', []))) == 4,
            'Render the predeclared complete 28-pair cohort')
    require(contract.get('full_frames') == 1323000 and contract.get('score_support') == [0, 1320960],
            'Native inference and scoring geometry changed')
    return contract


def render_authority(manifest):
    authority = manifest.get('authority', {})
    require(authority.get('phase') == 'v33-dft0-render' and authority.get('study') == 'v33'
            and authority.get('split') == 'DEV_FIT' and authority.get('official_split') == 'train'
            and authority.get('arm') == 'DFT0_ORACLE' and manifest.get('new_test_compute') is False,
            'DFT0 render authority must be exploratory DEV_FIT')
    contract = validate_render_contract(authority.get('render_contract', {}))
    require(authority.get('render_contract_sha256') == canonical_hash(contract),
            'Render authority binding changed')
    return contract


def render_session_timeout(manifest, available_quota_hours):
    render_authority(manifest)
    require(manifest.get('timeout_s') == 1800, 'The fixed 28-pair render requests 1800 seconds')
    require(available_quota_hours >= 0.5, 'Insufficient quota for the complete render session')
    return 1800


def validate_render_inputs(contract, training, renderer, fit):
    validate_render_contract(contract)
    validate_fit(fit)
    require(canonical_hash(fit) == contract['input_manifest_sha256'], 'DEV_FIT input contract changed')
    require([r['pair_id'] for r in fit['rows']] == contract['row_ids'] == renderer['row_ids'],
            'DEV_FIT pair order changed')
    require(list(dict.fromkeys(r['source_id'] for r in fit['rows']))
            == contract['source_ids'] == renderer['source_ids'], 'DEV_FIT source coverage changed')
    require(canonical_hash(training['training_contract']) == contract['training_contract_sha256']
            and training['c2_spec']['code_commit'] == contract['training_code_commit'],
            'Training contract differs from the paired run')
    require(training['dft0_spec']['recipe']['steps'] == 400
            and training['dft0_spec']['recipe']['require_sources'] == 64
            and training['dft0_spec']['recipe']['no_x'] is True
            and training['dft0_spec']['recipe']['latent_source'] == 'oracle', 'Wrong paired recipe')
    require(renderer['c2_code_commit'] == contract['render_code_commit']
            and renderer['dev_result_sha256'] == contract['dev_result_sha256']
            and renderer['membership_sha256'] == contract['membership_sha256']
            and renderer['split_lock_sha256'] == contract['split_lock_sha256'], 'Render delivery differs')
    proof = renderer['c2_proof']
    require(proof['tests_passed'] == 12 and proof['code_commit'] == contract['render_code_commit'],
            'C2 renderer mechanics proof is missing')
    require(hashlib.sha256(renderer['c2_consumer_result_text'].encode()).hexdigest()
            == proof['result_sha256'], 'C2 renderer result changed')
    for name, body in renderer['files'].items():
        path = 'src/lanes/c2/'+name if name.startswith('iad/') else 'tests/lanes/c2/'+name
        require(hashlib.sha256(body.encode()).hexdigest() == renderer['file_hashes'][name]
                == proof['source_hashes'][path], 'C2 render source changed')
    for name in ['iad/model.py', 'iad/checkpoint.py', 'iad/losses.py']:
        require(renderer['files'][name] == training['c2_files'][name], 'Trained decoder implementation changed')
    return contract
