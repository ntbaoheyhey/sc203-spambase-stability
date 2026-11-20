"""Kaggle-only metadata controls for own-checkpoint resume and unchanged budgets."""
import copy
import json
from pathlib import Path
import unittest

from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_resume import build_resume_plan, resume_spec

CHECKPOINT = str(Path('/')/'kaggle'/'input'/'own'/'latest.pt')

def fixture():
    delivery = json.loads(Path('outputs/lanes/c4/inputs/v33/dft0_full_e2_delivery.json').read_text())
    contract = delivery['training_contract']; recipe = copy.deepcopy(delivery['dft0_spec']['recipe'])
    recipe.update(manifest_sha256=contract['manifest_sha256'], split_lock_sha256=contract['split_lock_sha256'],
                  code_commit=contract['c2_commit'], architecture=dict(no_x=True, encoder_frozen=True, decoder_frozen=False))
    parent = dict(status='COMPLETE', private_verified=True, end_utc='synthetic',
        kernel_ref='hoangan269/sc203-c4-synthetic-parent', version=1, script_sha256='a'*64,
        source_hashes={'synthetic':'b'*64}, new_test_compute=False, timeout_s=contract['server_timeout_s'],
        training_contract=contract, authority=dict(phase='v33-pool-train', study='v33', split='POOL_TRAIN',
            official_split='train', arm='DFT0', bucket=contract['bucket'], training_contract_sha256=canonical_hash(contract)))
    result = dict(status='COMPLETE_C4_DFT0_SESSION', all_pass=True, training_complete=False,
        source_hashes=parent['source_hashes'], training_contract=contract,
        train_result=dict(status='RESUME_REQUIRED', no_x=True, step=150, sources=64, allocated_gpus=2,
                          checkpoint_sha256='c'*64, elapsed_training_seconds=900))
    source = dict(ref=parent['kernel_ref'], version=1, private=True, source_sha256='a'*64)
    return delivery, parent, result, recipe, source


class ResumeControls(unittest.TestCase):
    def test_exact_resume_changes_only_checkpoint_arguments(self):
        values = fixture(); before = copy.deepcopy(values)
        plan = build_resume_plan(*values)
        actual = resume_spec(values[0], plan, CHECKPOINT)
        expected = copy.deepcopy(values[0]['dft0_spec'])
        expected['recipe'].update(resume=CHECKPOINT, resume_sha256='c'*64)
        self.assertEqual(actual, expected); self.assertEqual(values, before)
        self.assertTrue(plan['preserves_parent_reservation'])

    def test_completed_smoke_cannot_warm_start_a_different_run(self):
        values = fixture(); values[2]['training_complete'] = True
        values[2]['train_result'].update(status='COMPLETE', step=400)
        with self.assertRaises(ValueError): build_resume_plan(*values)
        values = fixture(); values[1]['training_contract'] = copy.deepcopy(values[1]['training_contract'])
        values[1]['training_contract']['manifest_sha256'] = 'd'*64
        with self.assertRaises(ValueError): build_resume_plan(*values)

    def test_iad_checkpoint_and_wrong_source_count_rejected(self):
        for key, value in [('no_x',False), ('sources',8), ('allocated_gpus',1), ('step',400)]:
            values = fixture(); values[2]['train_result'][key] = value
            with self.assertRaises(ValueError): build_resume_plan(*values)

    def test_recipe_and_source_pins_cannot_change(self):
        for key, value in [('lr',1e-5), ('seed',0), ('manifest_sha256','d'*64), ('steps',800)]:
            values = fixture(); values[3][key] = value
            with self.assertRaises(ValueError): build_resume_plan(*values)
        for key, value in [('version',2), ('private',False), ('source_sha256','d'*64)]:
            values = fixture(); values[4][key] = value
            with self.assertRaises(ValueError): build_resume_plan(*values)

    def test_resume_budget_cannot_extend_or_drop_parent_charge(self):
        values = fixture(); plan = build_resume_plan(*values)
        for key, value in [('target_steps',800), ('preserves_parent_reservation',False),
                           ('training_contract_sha256','d'*64), ('checkpoint_sha256','bad')]:
            bad = copy.deepcopy(plan); bad[key] = value
            with self.assertRaises(ValueError): resume_spec(values[0], bad, CHECKPOINT)


if __name__ == '__main__':
    unittest.main()
