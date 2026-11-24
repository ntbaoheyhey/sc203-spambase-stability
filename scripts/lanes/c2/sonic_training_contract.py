"""Training contracts for the practical-latent decoder experiments."""
ROUND2_VARIANTS = {'prompt-vocal': ('labels', 'stem'), 'no-prompt': ('null', 'stem'),
                   'no-vocal': ('labels', 'null')}


def validate_round2_result(variant, result):
    if (result['status'] != 'COMPLETE' or result['step'] != 2000 or result['sources'] != 147
            or result['no_x'] or result['x_source'] != 'x' or result['latent_source'] != 'sonic'):
        raise ValueError(f'Expected a completed 2,000-step {variant} checkpoint on 147 TRAIN sources')
    arch = result['architecture']
    if (arch['trainable_parameters'] != 459812
            or (arch['prompt_mode'], arch['vocal_mode']) != ROUND2_VARIANTS[variant]):
        raise ValueError(f'The checkpoint architecture differs from {variant}')


def validate_shared(shared,release,smoke_recipe):
    if shared.get('phase')!='E3-round1' or shared.get('paired_owner')!='C4' or shared.get('design_round')!=1:
        raise ValueError('An explicit paired round-one E3 recipe is required')
    recipe=shared['recipe'];data=shared['c3_data']
    changed={'latent_source','steps','require_sources','run_gpu_hours','session_seconds'}
    if set(recipe)!=set(smoke_recipe)|{'latent_contract_sha256'}:
        raise ValueError('Unexpected E3 scientific arguments')
    for key,value in smoke_recipe.items():
        if key not in changed and recipe[key]!=value:
            raise ValueError('Round-one E3 changed a matched field: '+key)
    if (recipe['latent_source']!='sonic' or recipe['no_x'] or recipe['resume'] is not None
            or recipe['resume_sha256'] is not None or recipe['run_gpu_hours']!=20):
        raise ValueError('E3 must start fresh within its original twenty GPU-hour bucket')
    if not 0<recipe['session_seconds']<=shared['server_timeout_s']-180 or not 0<shared['server_timeout_s']<=36000:
        raise ValueError('E3 session must fit the round budget with checkpoint margin')
    if recipe['steps']<=0 or recipe['require_sources']<8:
        raise ValueError('Explicit positive training work and source panel required')
    if (data['split']!='POOL_TRAIN' or shared['manifest_sha256']!=data['result_sha256']
            or recipe['latent_contract_sha256']!=data['contract_sha256']):
        raise ValueError('E3 data and native latent contract differ')
    if (release['status']!='COMPLETE' or release['campaign']!='v33' or release['engine']!='SM5_PR5_FP32'
            or release['failures'] or release['remaining_ids']
            or release['split_lock_sha256']!=data['split_lock_sha256']
            or release['contract_sha256']!=data['contract_sha256']):
        raise ValueError('C3 must publish a complete, matching native latent release')
    items=release['items']
    if (not items or release['n_requested']!=release['n_complete'] or release['n_complete']!=len(items)
            or len({row['row_id'] for row in items})!=len(items)
            or len({str(row['source_id']) for row in items})!=recipe['require_sources']
            or any(row['split']!='POOL_TRAIN' for row in items)):
        raise ValueError('E3 source/variant membership is incomplete or protected')


def validate_consumer(job,result,shared):
    if (job['status']!='COMPLETE' or job['purpose']!='iad-consumer' or not job['private_verified']
            or job['c3_data']!=shared['c3_data'] or result['status']!='COMPLETE_IAD_NCT_CONSUMER'
            or not result['all_pass'] or result['real_data_model_calls']!=0
            or result['quality_metrics_computed']!=0):
        raise ValueError('The exact E3 release must pass a private Kaggle CPU consumer before GPU training')
    consumer=result['consumer']
    if (consumer['n_sources']!=shared['recipe']['require_sources']
            or consumer['n_rows']!=job['expected_rows']
            or len(consumer['rows'])!=consumer['n_rows'] or not consumer['paired_no_x_coordinates']
            or any(not row['C_X_hashes_verified'] for row in consumer['rows'])):
        raise ValueError('Consumer did not verify every native E3 item')


def validate_resume(previous,result,shared):
    if (previous['status']!='COMPLETE' or previous['purpose']!='iad-e3-train'
            or previous['code_commit']!=shared['code_commit']
            or previous['recipe']!=shared['recipe'] or previous['c3_data']!=shared['c3_data']):
        raise ValueError('Resume requires the same mounted terminal E3 experiment')
    if (result['status']!='RESUME_REQUIRED' or not 0<result['step']<shared['recipe']['steps']
            or result['latent_source']!='sonic' or result['no_x']
            or result['sources']!=shared['recipe']['require_sources'] or result['allocated_gpus']!=2):
        raise ValueError('Resume must continue a partial matched IAD checkpoint')
    digest=result['checkpoint_sha256']
    if len(digest)!=64 or set(digest)-set('0123456789abcdef'):
        raise ValueError('Resume requires a valid checkpoint hash')
    return dict(kernel_ref=previous['kernel_ref'],checkpoint_sha256=digest,step=result['step'])
