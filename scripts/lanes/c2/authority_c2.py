"""Fail-closed C2 package admission before any scientific work is unlocked."""
import hashlib
from pathlib import Path
import subprocess

from account_pool_c2 import c2_guard
from dispatch_io_c2 import read_json

INFRASTRUCTURE = {'bootstrap', 'guard-tests', 'metadata-audit', 'design-power', 'iad-mechanics', 'iad-checkpoint'}
SCIENCE = {'iad-train'}
CONSUMER = {'iad-consumer'}
RENDER = {'iad-render'}
FULL_E2 = {'iad-e2-full'}
SONIC_TRAIN = {'iad-e3-train'}


def validate_iad_runtime(manifest, metadata):
    transport=manifest.get('runtime_transport','archive')
    if transport=='archive':
        assert metadata['dataset_sources']==[manifest['offline_wheels_ref']]
        assert manifest['offline_wheels_ref']=='sirvesta128/sc203-v25-offline-wheels-20261115'
    elif transport=='k0-individual-wheels':
        assert metadata['dataset_sources']==[], 'K0 wheel transport needs no private wheel dataset'
        bootstrap='scripts/lanes/c2/k0_wheel_runtime.py'
        assert manifest.get('runtime_bootstrap_path')==bootstrap
        assert any(pin['ref']==bootstrap for pin in manifest['inputs'])
        assert any(pin['ref']=='outputs/lanes/c2/v33_runtime.json' for pin in manifest['inputs'])
    else:
        raise AssertionError('Unrecognized IAD runtime transport')


def admission(root, folder, manifest):
    c2_guard(manifest['account'], manifest['kernel_ref'])
    assert manifest.get('lane') == 'C2', 'Explicit C2 ownership required'
    purpose = manifest.get('purpose')
    assert purpose in INFRASTRUCTURE | SCIENCE | CONSUMER | RENDER | FULL_E2 | SONIC_TRAIN, 'Unknown C2 run purpose'
    metadata = read_json(folder/'kernel-metadata.json')
    assert metadata['id'] == manifest['kernel_ref'] and metadata['is_private'] is True
    assert metadata['title'] == metadata['id'].split('/')[1], 'New-kernel title must equal exact slug; Kaggle derives initial ref from title'
    assert not metadata.get('competition_sources'), 'No official competition test input'
    assert all('test' not in ref.lower() for ref in metadata['kernel_sources']), 'No test kernels in C2 v33'
    if purpose in INFRASTRUCTURE:
        assert manifest.get('data_scope') == 'NONE', 'Infrastructure cannot expose audio outcomes'
        assert metadata['enable_gpu'] is False, 'Infrastructure packages are CPU only'
    elif purpose in CONSUMER:
        assert manifest.get('authority_path') == 'docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version'] >= 3
        assert manifest['data_scope'] == 'POOL_TRAIN' and metadata['enable_gpu'] is False
        assert manifest.get('real_data_model_calls') == 0
        assert manifest.get('quality_metrics_computed') == 0
        validate_iad_runtime(manifest,metadata)
        data=manifest['c3_data']
        assert data['split']=='POOL_TRAIN'
        assert data['kernel_ref'].startswith(tuple(a+'/' for a in c2_guard()['leases']['C3']))
        assert set(metadata['kernel_sources']) == {'aajayagh/sc203-v25-k0-stage-aajayagh-r1',data['kernel_ref']}
        c3=read_json(root/data['result_path'])
        assert hashlib.sha256((root/data['result_path']).read_bytes()).hexdigest()==data['result_sha256']
        assert c3['status']=='COMPLETE' and c3['engine']=='SM5_PR5_FP32'
        assert not c3['failures'] and not c3['remaining_ids']
        assert c3['n_complete']==c3['n_requested']==len(c3['items'])==manifest.get('expected_rows',8)
        assert len({item['source_id'] for item in c3['items']})==manifest.get('expected_sources',8)
        assert c3['split_lock_sha256']==data['split_lock_sha256']
        assert c3['contract_sha256']==data['contract_sha256']
        assert all(item['split']=='POOL_TRAIN' for item in c3['items'])
        if manifest.get('shared_recipe_path'):
            from sonic_training_contract import validate_shared
            shared=read_json(root/manifest['shared_recipe_path'])
            smoke=read_json(root/'outputs/lanes/c2/shared_smoke_recipe_v33.json')
            validate_shared(shared,c3,smoke['recipe'])
            assert shared['c3_data']==data and shared['recipe']['require_sources']==manifest['expected_sources']
        else:
            assert c3['n_complete']==8 and not data.get('mounted_result_sha256')
        if data.get('mounted_result_sha256'):
            from bind_latent_release import validate_projection
            mounted_path=root/data['mounted_result_path']
            assert hashlib.sha256(mounted_path.read_bytes()).hexdigest()==data['mounted_result_sha256']
            validate_projection(c3,read_json(mounted_path))
    elif purpose in RENDER:
        assert manifest.get('authority_path')=='docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version']>=3 and manifest['data_scope']=='DEV_FIT'
        assert metadata['enable_gpu'] is True and manifest['budget_bucket']=='render_eval'
        validate_iad_runtime(manifest,metadata)
        from render_contract import validate_training,validate_dev
        train=read_json(root/manifest['training_manifest_path'])
        result=read_json(root/manifest['training_result_path'])
        shared=read_json(root/manifest['shared_recipe_path'])
        validate_training(train,result,shared)
        validate_dev(read_json(root/manifest['dev_result_path']),train['c3_data']['split_lock_sha256'])
        c3_accounts=c2_guard()['leases']['C3']
        assert manifest['dev_ref'].startswith(tuple(account+'/' for account in c3_accounts))
        expected={'aajayagh/sc203-v25-k0-stage-aajayagh-r1',train['kernel_ref'],
                  train['c3_data']['kernel_ref'],manifest['dev_ref']}
        if manifest.get('latent_ref'):
            assert manifest['latent_ref'].startswith(tuple(account+'/' for account in c3_accounts))
            expected.add(manifest['latent_ref'])
        assert set(metadata['kernel_sources'])==expected
        assert manifest['budget_policy_path']=='outputs/lanes/c2/v33_budget.json'
        from budget_c2 import admission as budget_admission
        budget_admission(root,root/folder,manifest,read_json(root/manifest['budget_policy_path']))
    elif purpose in SONIC_TRAIN:
        assert manifest.get('authority_path')=='docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version']>=3 and metadata['enable_gpu'] is True
        assert manifest['data_scope']=='POOL_TRAIN' and manifest['budget_bucket']=='E3_round1'
        assert manifest['design_round']==1
        validate_iad_runtime(manifest,metadata)
        from sonic_training_contract import validate_shared,validate_resume,validate_consumer
        from frozen_training import read_spec
        shared=read_json(root/manifest['shared_recipe_path']);data=manifest['c3_data']
        release=read_json(root/data['result_path'])
        validate_shared(shared,release,read_json(root/manifest['smoke_recipe_path'])['recipe'])
        if data.get('mounted_result_sha256'):
            from bind_latent_release import validate_projection
            mounted_path=root/data['mounted_result_path']
            assert hashlib.sha256(mounted_path.read_bytes()).hexdigest()==data['mounted_result_sha256']
            validate_projection(release,read_json(mounted_path))
        assert hashlib.sha256((root/data['result_path']).read_bytes()).hexdigest()==data['result_sha256']
        assert manifest['recipe']==shared['recipe'] and data==shared['c3_data']
        assert manifest['code_commit']==shared['code_commit'] and manifest['timeout_s']==shared['server_timeout_s']
        consumer=read_json(root/manifest['consumer_manifest_path'])
        consumer_result=read_json(root/manifest['consumer_result_path'])
        validate_consumer(consumer,consumer_result,shared)
        _,spec=read_spec((folder/'run.py').read_text())
        assert spec['recipe']==shared['recipe'] and spec['c3_data']==data and spec['code_commit']==shared['code_commit']
        proof=read_json(root/manifest['nct_proof_path'])
        assert proof['status']=='VERIFIED_IAD_NCT_CONSUMER' and proof['tests_passed']==12
        for relative,value in proof['source_hashes'].items():
            assert hashlib.sha256((root/relative).read_bytes()).hexdigest()==value
            assert hashlib.sha256(subprocess.check_output(['git','show',shared['code_commit']+':'+relative],cwd=root)).hexdigest()==value
        assert data['kernel_ref'].startswith(tuple(account+'/' for account in c2_guard()['leases']['C3']))
        expected={'aajayagh/sc203-v25-k0-stage-aajayagh-r1',data['kernel_ref']}
        resume=manifest.get('resume_from')
        if resume:
            previous=read_json(root/manifest['resume_manifest_path'])
            prior_result=read_json(root/manifest['resume_result_path'])
            assert validate_resume(previous,prior_result,shared)==resume
            assert resume['kernel_ref'].startswith(tuple(account+'/sc203-c2-' for account in c2_guard()['leases']['C2']))
            expected.add(resume['kernel_ref'])
        assert spec.get('resume')==resume and set(metadata['kernel_sources'])==expected
        assert manifest['budget_policy_path']=='outputs/lanes/c2/v33_budget.json'
        from budget_c2 import admission as budget_admission
        budget_admission(root,root/folder,manifest,read_json(root/manifest['budget_policy_path']))
    elif purpose in FULL_E2:
        assert manifest.get('authority_path')=='docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version']>=3 and metadata['enable_gpu'] is True
        assert manifest['data_scope']=='POOL_TRAIN' and manifest['budget_bucket']=='E2b'
        assert manifest['design_round']==1 and manifest['recipe']['no_x'] is False
        validate_iad_runtime(manifest,metadata)
        from frozen_training import derive_e2
        base=root/manifest['frozen_base_script_path']
        assert hashlib.sha256(base.read_bytes()).hexdigest()==manifest['frozen_base_script_sha256']
        shared=read_json(root/manifest['shared_recipe_path'])
        expected,spec=derive_e2(base.read_text(),shared)
        assert (folder/'run.py').read_text()==expected
        assert spec['recipe']==manifest['recipe'] and spec['c3_data']==manifest['c3_data']
        assert manifest['timeout_s']==shared['server_timeout_s']
        assert manifest['code_commit']==shared['code_commit']
        smoke=read_json(root/manifest['smoke_proof_path'])
        assert smoke['train_200_step_smoke_complete'] and smoke['code_commit']==manifest['code_commit']
        proof=read_json(root/manifest['mechanics_proof_path'])
        assert proof['status']=='VERIFIED_IAD_MECHANICS' and proof['full_vae']['pass_']
        for path,value in manifest['science_source_hashes'].items():
            assert proof['source_hashes'][path]==value
            assert hashlib.sha256(subprocess.check_output(['git','show',manifest['code_commit']+':'+path],cwd=root)).hexdigest()==value
        data=manifest['c3_data'];c3=read_json(root/data['result_path'])
        assert hashlib.sha256((root/data['result_path']).read_bytes()).hexdigest()==data['result_sha256']
        assert c3['status']=='COMPLETE' and not c3['failures']
        assert c3['n_complete']==c3['n_requested']==len(c3['rows'])
        assert len({row['source_id'] for row in c3['rows']})==manifest['recipe']['require_sources']
        assert c3['split_lock_sha256']==data['split_lock_sha256']
        assert all(row['split']=='POOL_TRAIN' and row['inner_split']=='train' for row in c3['rows'])
        assert data['kernel_ref'].startswith(tuple(account+'/' for account in c2_guard()['leases']['C3']))
        assert set(metadata['kernel_sources'])=={'aajayagh/sc203-v25-k0-stage-aajayagh-r1',data['kernel_ref']}
        assert manifest['budget_policy_path']=='outputs/lanes/c2/v33_budget.json'
        from budget_c2 import admission as budget_admission
        budget_admission(root,root/folder,manifest,read_json(root/manifest['budget_policy_path']))
    else:
        assert manifest.get('authority_path') == 'docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version'] >= 3, 'v33 lease required'
        assert manifest['data_scope'] == 'POOL_TRAIN', 'Training uses POOL_TRAIN only'
        assert metadata['enable_gpu'] is True
        validate_iad_runtime(manifest,metadata)
        assert manifest['c3_data']['split'] == 'POOL_TRAIN'
        assert manifest['c3_data']['kernel_ref'].startswith(tuple(a+'/' for a in c2_guard()['leases']['C3']))
        assert set(metadata['kernel_sources']) == {
            'aajayagh/sc203-v25-k0-stage-aajayagh-r1', manifest['c3_data']['kernel_ref']}
        assert manifest['recipe']['lr'] == 1e-4, 'Locked common LR; change both arms prospectively'
        assert manifest['recipe']['precision'] == 'fp32'
        assert manifest['recipe']['latent_source'] == 'oracle', 'Sonic latent contract not yet admitted'
        assert manifest['recipe']['steps'] == 200 and manifest['recipe']['require_sources'] == 8, 'Only real smoke currently admitted'
        assert manifest['recipe']['no_x'] is False, 'C4 owns the paired DFT0 allocation'
        c3 = read_json(root/manifest['c3_data']['result_path'])
        assert hashlib.sha256((root/manifest['c3_data']['result_path']).read_bytes()).hexdigest() == manifest['c3_data']['result_sha256']
        assert c3['status'] == 'COMPLETE' and c3['n_complete'] == c3['n_requested'] == len(c3['rows']) == 8
        assert not c3['failures'] and len({r['source_id'] for r in c3['rows']}) == 8
        assert c3['split_lock_sha256'] == manifest['c3_data']['split_lock_sha256']
        assert all(r['split'] == 'POOL_TRAIN' and r['inner_split'] == 'train' for r in c3['rows'])
        proof = read_json(root/manifest['mechanics_proof_path'])
        assert proof['status'] == 'VERIFIED_IAD_MECHANICS' and proof['full_vae']['pass_']
        for path in ['src/lanes/c2/iad/'+name for name in ('model.py','data.py','losses.py','train.py','checkpoint.py')]:
            assert hashlib.sha256((root/path).read_bytes()).hexdigest() == proof['source_hashes'][path], 'Training mechanics changed after verification'
        assert manifest['budget_policy_path'] == 'outputs/lanes/c2/v33_budget.json'
        assert any(p['ref'] == manifest['budget_policy_path'] for p in manifest['inputs'])
        from budget_c2 import admission as budget_admission
        budget_admission(root, root/folder, manifest, read_json(root/manifest['budget_policy_path']))
    if manifest['purpose'] == 'iad-checkpoint':
        assert manifest.get('authority_path')=='docs/lanes/c2/REQUEST_C2_v33.md'
        assert c2_guard()['version']>=3
        validate_iad_runtime(manifest,metadata)
        assert manifest['real_data_model_calls']==manifest['quality_metrics_computed']==0
        training=read_json(root/manifest['training_manifest_path'])
        proof=read_json(root/manifest['smoke_proof_path'])
        assert training['status']=='COMPLETE' and training['kernel_ref']==manifest['training_ref']
        assert training['account']==manifest['account'] and training['data_scope']=='POOL_TRAIN'
        assert proof['train_200_step_smoke_complete'] and proof['kernel_ref']==training['kernel_ref']
        assert proof['checkpoint_sha256']==manifest['checkpoint_sha256']
        assert set(metadata['kernel_sources'])=={'aajayagh/sc203-v25-k0-stage-aajayagh-r1',training['kernel_ref']}
    if manifest['purpose'] == 'iad-mechanics':
        assert manifest.get('synthetic_only') is True, 'Mechanics must not read scientific waveforms'
        assert manifest.get('authority_path') == 'docs/lanes/c2/REQUEST_C2_v33.md'
        assert metadata['kernel_sources'] == ['aajayagh/sc203-v25-k0-stage-aajayagh-r1']
        assert metadata['dataset_sources'] in ([], ['sirvesta128/sc203-v25-offline-wheels-20261115']), 'Only pinned runtime/model assets for mechanics'
        assert any(p['ref'] == manifest['authority_path'] for p in manifest['inputs'])
    if manifest['purpose'] == 'design-power':
        assert not metadata['dataset_sources'] and not metadata['kernel_sources'], 'Synthetic power has no data mounts'
        assert metadata.get('enable_internet') is False, 'Synthetic power is offline'
        assert manifest.get('synthetic_only') is True, 'Power must not use observed outcome data'
        assert manifest.get('design_plan_path') == 'docs/lanes/c2/POWER_PLAN.md'
        assert any(p['ref'] == manifest['design_plan_path'] for p in manifest['inputs']), 'Commit/pin prospective power plan'
    for pin in manifest.get('inputs', []):
        relative = Path(pin['ref'])
        assert not relative.is_absolute() and '..' not in relative.parts
        raw = (root/relative).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['sha256'], 'Pinned input changed'
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(relative)], cwd=root) == raw, 'Input must be committed'
    # Never allow another admission on an account with unresolved save intent.
    for path in (root/'outputs/lanes/c2/jobs').glob('*/manifest.json'):
        row = read_json(path)
        if row.get('account') == manifest['account']:
            assert row['status'] != 'SUBMITTING', 'Uncertain save holds account admission'

