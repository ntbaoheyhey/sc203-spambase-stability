"""Bind oracle or Sonic DFT0 rendering to its completed matched experiment."""
import hashlib
import json

from src.lanes.c4.baselines.v33_contract import canonical_hash, digest, require, validate_fit


def experiment_settings(experiment):
    settings = {
        'full-E2': ('oracle', 'DFT0_ORACLE', 400, 64, 'c2e18eb14ba516ceff9942aa42082f7cf0e971a7'),
        'E3-round1': ('sonic', 'DFT0_SONIC', 2000, 147, 'dae668e5c6314fb41081e9305cefb302917c974b'),
    }
    require(experiment in settings, 'Only the locked full E2 or E3 round1 renderer')
    return settings[experiment]


def validate_render_contract(contract):
    require(contract.get('schema') == 'sc203-c4-dft0-render-v1', 'Unknown DFT0 render contract')
    latent, arm, steps, sources, code = experiment_settings(contract.get('experiment'))
    require(contract.get('latent_source') == latent and contract.get('arm') == arm,
            'Experiment, latent source and arm must agree')
    require(contract.get('split') == 'DEV_FIT' and contract.get('official_split') == 'train'
            and contract.get('gate_eligible') is False, 'Only exploratory DEV_FIT')
    require(contract.get('training_complete') is True and contract.get('parent_private') is True
            and contract.get('no_x') is True, 'A complete private no-X checkpoint is required')
    require(contract.get('training_steps') == steps and contract.get('training_sources') == sources,
            'Smoke or incomplete training cannot be rendered as the matched experiment')
    require(contract.get('strengths') == [1.0] and contract.get('input_x_to_model') is False,
            'DFT0 cannot consume X or sweep strengths')
    ref = contract.get('parent_ref', '')
    require(len(ref.split('/')) == 2 and ref.split('/')[1].startswith('sc203-c4-'),
            'Only an owned C4 parent checkpoint')
    require(type(contract.get('parent_version')) is int and contract['parent_version'] > 0,
            'A private parent version is required')
    require(contract.get('training_code_commit') == code
            and contract.get('render_code_commit') == 'dae668e5c6314fb41081e9305cefb302917c974b',
            'The matched training or tested renderer pin changed')
    for key in ['checkpoint_sha256', 'parent_source_sha256', 'parent_result_sha256',
                'parent_recipe_sha256', 'training_contract_sha256', 'dev_result_sha256',
                'membership_sha256', 'split_lock_sha256', 'input_manifest_sha256']:
        digest(contract.get(key, ''))
    if latent == 'sonic':
        for key in ['latent_result_sha256', 'latent_contract_sha256', 'native_input_binding_sha256']:
            digest(contract.get(key, ''))
    else:
        require(not any(key in contract for key in ['latent_result_sha256', 'latent_contract_sha256',
                                                    'native_input_binding_sha256']),
                'Oracle rendering cannot silently ignore Sonic input pins')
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
            and authority.get('arm') in {'DFT0_ORACLE', 'DFT0_SONIC'} and manifest.get('new_test_compute') is False,
            'DFT0 render authority must be exploratory DEV_FIT')
    contract = validate_render_contract(authority.get('render_contract', {}))
    require(authority['arm'] == contract['arm'], 'Authority arm differs from executable contract')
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
    latent, _, steps, sources, _ = experiment_settings(contract['experiment'])
    require(training['dft0_spec']['recipe']['steps'] == steps
            and training['dft0_spec']['recipe']['require_sources'] == sources
            and training['dft0_spec']['recipe']['no_x'] is True
            and training['dft0_spec']['recipe']['latent_source'] == latent, 'Wrong paired recipe')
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
    train_files = training['intake']['c2_files'] if latent == 'sonic' else training['c2_files']
    for name in ['iad/model.py', 'iad/checkpoint.py', 'iad/losses.py']:
        require(renderer['files'][name] == train_files[name], 'Trained decoder implementation changed')
    if latent == 'sonic':
        from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery
        validate_e3_delivery(training)
        native = renderer['native_inputs']
        require(native['schema'] == 'sc203-c4-e3-render-inputs-v1'
                and native['arm'] == 'DFT0_SONIC' and native['input_x_to_model'] is False,
                'Verified native no-X inputs required')
        require(canonical_hash(native) == contract['native_input_binding_sha256'], 'Native input binding changed')
        require(native['latent_result_sha256'] == contract['latent_result_sha256']
                and native['latent_contract_sha256'] == contract['latent_contract_sha256']
                == training['training_contract']['latent_contract_sha256'], 'Native latent release changed')
        require(native['waveform_result_sha256'] == contract['dev_result_sha256']
                and native['split_lock_sha256'] == contract['split_lock_sha256'], 'Native waveform/split differs')
        raw = renderer['latent_manifest_text']
        require(hashlib.sha256(raw.encode()).hexdigest() == contract['latent_result_sha256'], 'Latent manifest changed')
        result = json.loads(raw)
        require(result['status'] == 'COMPLETE' and result['n_complete'] == result['n_requested'] == 28
                and not result['failures'] and not result['remaining_ids'], 'Incomplete latent release')
        require(result['contract_sha256'] == contract['latent_contract_sha256']
                and result['split_lock_sha256'] == contract['split_lock_sha256'], 'Latent contract/split changed')
        require([r['row_id'] for r in result['items']] == native['row_ids'] == contract['row_ids'],
                'Native latent pair order changed')
        require([(r['row_id'], r['source_id'], r['record_sha256']) for r in result['items']]
                == [(r['row_id'], r['source_id'], r['record_sha256']) for r in native['row_bindings']],
                'Native record bindings changed')
        dev_sources = set(r['source_id'] for r in result['items'])
        require(dev_sources == set(contract['source_ids'])
                and not dev_sources.intersection(training['intake']['source_ids']), 'TRAIN/DEV source overlap')
        require(native['latent_source']['private'] is True and native['latent_source']['version'] == 1,
                'Private versioned latent source required')
    else:
        require('native_inputs' not in renderer and 'latent_manifest_text' not in renderer,
                'Oracle renderer cannot silently use native latent inputs')
    return contract
