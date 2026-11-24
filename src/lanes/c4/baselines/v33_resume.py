"""Metadata-only binding for an exact continuation of an unfinished C4 run."""
import copy
from pathlib import PurePosixPath

from src.lanes.c4.baselines.v33_contract import canonical_hash, digest, require
from src.lanes.c4.baselines.v33_training import training_authority


def build_resume_plan(delivery, parent, result, recipe, source):
    """A completed smoke or an IAD checkpoint is never a continuation input."""
    contract = training_authority(parent)
    require(contract == delivery['training_contract'], 'Resume training contract changed')
    require(parent.get('status') == 'COMPLETE' and parent.get('private_verified') is True
            and parent.get('end_utc'), 'Collect and verify the parent session first')
    require(source == dict(ref=parent['kernel_ref'], version=parent['version'], private=True,
                           source_sha256=parent['script_sha256']), 'Resume source/version changed')
    require(source['ref'].split('/')[1].startswith('sc203-c4-'), 'Only C4 checkpoint parents')
    require(result.get('all_pass') is True and result.get('training_complete') is False
            and result.get('status') == 'COMPLETE_C4_DFT0_SESSION'
            and result.get('training_contract') == contract
            and result.get('source_hashes') == parent['source_hashes'], 'Parent result binding changed')
    child = result['train_result']; expected = delivery['dft0_spec']['recipe']
    require(child.get('status') == 'RESUME_REQUIRED' and child.get('no_x') is True,
            'Only unfinished DFT0 can resume')
    require(type(child.get('step')) is int and 0 <= child['step'] < expected['steps']
            and child.get('sources') == expected['require_sources']
            and child.get('allocated_gpus') == contract['allocated_gpus'], 'Parent progress differs')
    for key, value in expected.items():
        if key not in {'resume', 'resume_sha256', 'session_seconds'}:
            require(recipe.get(key) == value, 'Checkpoint recipe changed: '+key)
    require(recipe.get('manifest_sha256') == contract['manifest_sha256']
            and recipe.get('split_lock_sha256') == contract['split_lock_sha256']
            and recipe.get('code_commit') == contract['c2_commit'], 'Checkpoint data/code changed')
    require(recipe.get('architecture', {}).get('no_x') is True
            and recipe['architecture'].get('decoder_frozen') is False
            and recipe['architecture'].get('encoder_frozen') is True, 'Not a DFT0 decoder checkpoint')
    digest(child['checkpoint_sha256'])
    prefix = PurePosixPath(delivery['dft0_spec']['output_name'])
    require(not prefix.is_absolute() and '..' not in prefix.parts
            and str(prefix).startswith('c4-'), 'Invalid checkpoint directory')
    plan = dict(schema='sc203-c4-exact-resume-v1', source=copy.deepcopy(source),
                training_contract_sha256=canonical_hash(contract),
                checkpoint_path=str(prefix/'latest.pt'), checkpoint_sha256=child['checkpoint_sha256'],
                completed_steps=child['step'], target_steps=expected['steps'],
                checkpoint_recipe_sha256=canonical_hash(recipe),
                parent_result_sha256=canonical_hash(result),
                previous_training_seconds=child['elapsed_training_seconds'],
                preserves_parent_reservation=True, resume_changes=['resume', 'resume_sha256'])
    return plan


def resume_spec(delivery, plan, checkpoint_path):
    require(plan.get('schema') == 'sc203-c4-exact-resume-v1'
            and plan.get('training_contract_sha256') == canonical_hash(delivery['training_contract'])
            and plan.get('preserves_parent_reservation') is True,
            'Resume plan is not bound to this exact run')
    require(plan.get('resume_changes') == ['resume', 'resume_sha256'], 'Unexpected resume changes')
    require(0 <= plan['completed_steps'] < plan['target_steps']
            == delivery['dft0_spec']['recipe']['steps'], 'Resume cannot extend the step budget')
    digest(plan['checkpoint_sha256'])
    result = copy.deepcopy(delivery['dft0_spec'])
    require(result['recipe']['resume'] is None and result['recipe']['resume_sha256'] is None,
            'Delivery must preserve the original fresh paired recipe')
    result['recipe']['resume'] = str(checkpoint_path)
    result['recipe']['resume_sha256'] = plan['checkpoint_sha256']
    return result
