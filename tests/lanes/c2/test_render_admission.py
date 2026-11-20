"""Metadata-only checks prevent premature or unmatched DEV_FIT renders."""
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/lanes/c2'))
from render_contract import MATCHED,validate_training,validate_dev


class RenderAdmission(unittest.TestCase):
    def fixture(self):
        recipe={key:1 for key in MATCHED}
        recipe.update(latent_source='oracle',steps=400,require_sources=64,no_x=False)
        train=dict(status='COMPLETE',recipe=recipe,code_commit='c'*40,
                   c3_data={'result_sha256':'a'*64})
        result=dict(status='COMPLETE',step=400,sources=64,latent_source='oracle',
                    no_x=False,allocated_gpus=2,checkpoint_sha256='b'*64)
        shared=dict(phase='full-E2',paired_owner='C4',code_commit='c'*40,
                    manifest_sha256='a'*64,recipe=copy.deepcopy(recipe))
        return train,result,shared

    def test_smoke_and_unfinished_checkpoint_rejected(self):
        train,result,shared=self.fixture();validate_training(train,result,shared)
        shared['phase']='smoke'
        with self.assertRaises(ValueError): validate_training(train,result,shared)
        shared['phase']='full-E2';result['status']='RESUME_REQUIRED'
        with self.assertRaises(ValueError): validate_training(train,result,shared)

    def test_pairing_and_checkpoint_identity(self):
        for target,key,value in [('result','step',399),('result','allocated_gpus',0),
                                 ('result','checkpoint_sha256',''),('shared','code_commit','d'*40),
                                 ('shared','manifest_sha256','d'*64)]:
            with self.subTest(key=key):
                train,result,shared=self.fixture()
                (result if target=='result' else shared)[key]=value
                with self.assertRaises(ValueError): validate_training(train,result,shared)
        train,result,shared=self.fixture();train['recipe']['lr']=0.00001
        with self.assertRaises(ValueError): validate_training(train,result,shared)
        train,result,shared=self.fixture();train['recipe']['no_x']=True
        with self.assertRaises(ValueError): validate_training(train,result,shared)

    def test_only_complete_devfit_waveforms(self):
        dev=dict(status='COMPLETE',campaign='v33',failures=[],split_lock_sha256='a'*64,
                 n_complete=1,n_requested=1,rows=[dict(split='DEV_FIT',inner_split='train')])
        validate_dev(dev,'a'*64)
        for change in [('n_requested',2),('status','PARTIAL_CHECKPOINT'),('failures',[{'error':'missing'}])]:
            changed=copy.deepcopy(dev);changed[change[0]]=change[1]
            with self.assertRaises(ValueError): validate_dev(changed,'a'*64)
        dev['rows'][0]['split']='DEV_GATE'
        with self.assertRaises(ValueError): validate_dev(dev,'a'*64)


if __name__=='__main__': unittest.main()
