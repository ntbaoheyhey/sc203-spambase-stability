"""Kaggle CPU metadata checks protecting the actual full-E2 DFT0 render."""
import copy
import json
from pathlib import Path
import unittest

from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_render_contract import validate_render_contract, render_authority, validate_render_inputs, render_session_timeout


def fixture():
    root = Path('outputs/lanes/c4/inputs/v33')
    train = json.loads((root/'dft0_full_e2_delivery.json').read_text())
    renderer = json.loads((root/'dft0_renderer_delivery.json').read_text())
    fit = json.loads((root/'devfit_p001.json').read_text())
    contract = dict(schema='sc203-c4-dft0-render-v1', experiment='full-E2', latent_source='oracle',
        arm='DFT0_ORACLE', split='DEV_FIT', official_split='train', gate_eligible=False,
        training_complete=True, parent_private=True, no_x=True, training_steps=400, training_sources=64,
        strengths=[1.0], input_x_to_model=False, parent_ref='hoangan269/sc203-c4-synthetic-parent', parent_version=1,
        training_code_commit=train['c2_spec']['code_commit'], render_code_commit=renderer['c2_code_commit'],
        checkpoint_sha256='a'*64, parent_source_sha256='b'*64, parent_result_sha256='c'*64,
        parent_recipe_sha256='d'*64, training_contract_sha256=canonical_hash(train['training_contract']),
        dev_result_sha256=renderer['dev_result_sha256'], membership_sha256=renderer['membership_sha256'],
        split_lock_sha256=renderer['split_lock_sha256'], input_manifest_sha256=canonical_hash(fit),
        row_count=28, row_start=0, row_ids=renderer['row_ids'], source_ids=renderer['source_ids'],
        full_frames=1323000, score_support=[0,1320960])
    manifest = dict(new_test_compute=False, authority=dict(phase='v33-dft0-render',study='v33',
        split='DEV_FIT',official_split='train',arm='DFT0_ORACLE',render_contract=contract,
        render_contract_sha256=canonical_hash(contract)))
    return contract, train, renderer, fit, manifest


class RenderControls(unittest.TestCase):
    def test_real_pinned_deliveries_and_authority(self):
        c,t,r,f,m = fixture()
        self.assertEqual(validate_render_inputs(c,t,r,f),c)
        self.assertEqual(render_authority(m),c)
        from scripts.lanes.c4.guards import science_allowed
        self.assertTrue(science_allowed(m))

    def test_smoke_incomplete_and_iad_cannot_be_full_dft0(self):
        for key,value in [('training_steps',200),('training_sources',8),('training_complete',False),
                          ('no_x',False),('parent_private',False),('parent_ref','owner/sc203-c2-parent')]:
            c,*_=fixture();c[key]=value
            with self.assertRaises(ValueError):validate_render_contract(c)

    def test_protected_split_input_x_and_strength_sweep_rejected(self):
        for key,value in [('split','DEV_GATE'),('official_split','test'),('gate_eligible',True),
                          ('input_x_to_model',True),('strengths',[0,1]),('latent_source','sonic')]:
            c,*_=fixture();c[key]=value
            with self.assertRaises(ValueError):validate_render_contract(c)

    def test_coverage_source_and_geometry_cannot_change(self):
        for key,value in [('row_count',7),('row_start',1),('source_ids',['one']),('full_frames',1320960),
                          ('score_support',[0,1000]),('checkpoint_sha256','invalid')]:
            c,*_=fixture();c[key]=value
            with self.assertRaises(ValueError):validate_render_contract(c)
        c,t,r,f,_=fixture();r=copy.deepcopy(r);r['row_ids'].reverse()
        with self.assertRaises(ValueError):validate_render_inputs(c,t,r,f)

    def test_untested_source_and_changed_authority_rejected(self):
        c,t,r,f,m=fixture();r=copy.deepcopy(r);r['files']['iad/render.py']+='\n'
        with self.assertRaises(ValueError):validate_render_inputs(c,t,r,f)
        m['authority']['render_contract_sha256']='a'*64
        with self.assertRaises(ValueError):render_authority(m)

    def test_fixed_session_requires_sufficient_actual_quota(self):
        *_,m=fixture();m['timeout_s']=1800
        self.assertEqual(render_session_timeout(m,0.5),1800)
        with self.assertRaises(ValueError):render_session_timeout(m,0.49)
        m['timeout_s']=3600
        with self.assertRaises(ValueError):render_session_timeout(m,2)


if __name__ == '__main__':
    unittest.main()
