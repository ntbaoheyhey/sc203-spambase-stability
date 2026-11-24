"""Metadata gates for a real DEV_FIT render after a paired training recipe is fixed."""
MATCHED=('latent_source','steps','frames','halo_frames','width','accumulation','lr','seed',
         'precision','gradient_checkpointing','disable_cudnn','save_every','require_sources','probe_sources')


def validate_training(training,result,shared):
    if training['status']!='COMPLETE' or result['status']!='COMPLETE':
        raise ValueError('A complete private training output is required for rendering')
    if shared.get('phase') not in ('full-E2','E3-round1','E3-round2'):
        raise ValueError('Smoke is not a locked full E2/E3 experiment')
    if shared.get('paired_owner')!='C4' or training['recipe']['no_x']:
        raise ValueError('C2 renders IAD; C4 owns the paired full-decoder baseline')
    expected_source='oracle' if shared['phase']=='full-E2' else 'sonic'
    if shared['recipe']['latent_source']!=expected_source:
        raise ValueError('Experiment phase and latent source disagree')
    if (training['code_commit']!=shared['code_commit']
            or training['c3_data']['result_sha256']!=shared['manifest_sha256']):
        raise ValueError('Checkpoint training differs from the paired code/data recipe')
    for key in MATCHED:
        if training['recipe'][key]!=shared['recipe'][key]:
            raise ValueError('Unmatched training field: '+key)
    if (result['step']!=shared['recipe']['steps']
            or result['sources']!=shared['recipe']['require_sources']
            or result['latent_source']!=shared['recipe']['latent_source']
            or result['no_x'] or result['allocated_gpus']!=2):
        raise ValueError('Training result does not satisfy the declared experiment')
    checkpoint=result['checkpoint_sha256']
    if len(checkpoint)!=64 or set(checkpoint)-set('0123456789abcdef'):
        raise ValueError('A byte-bound checkpoint is required')


def validate_dev(dev,split_lock):
    if (dev['status']!='COMPLETE' or dev['campaign']!='v33' or dev['failures']
            or dev['split_lock_sha256']!=split_lock
            or dev['n_complete']!=dev['n_requested'] or dev['n_complete']!=len(dev['rows'])):
        raise ValueError('DEV_FIT waveform stage is incomplete or has another split lock')
    if not dev['rows'] or any(row['split']!='DEV_FIT' or row['inner_split']!='train' for row in dev['rows']):
        raise ValueError('C2 cannot render a protected split')
