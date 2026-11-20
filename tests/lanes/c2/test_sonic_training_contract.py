"""Metadata controls preventing partial NCT releases and cross-experiment resume."""
import copy
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/lanes/c2'))
from sonic_training_contract import validate_shared,validate_resume,validate_consumer


class SonicContract(unittest.TestCase):
    def setUp(self):
        self.smoke=json.loads((ROOT/'outputs/lanes/c2/shared_smoke_recipe_v33.json').read_text())['recipe']
        self.release=json.loads((ROOT/'outputs/lanes/c2/c3_latent8_v33/result.json').read_text())
        recipe=copy.deepcopy(self.smoke)
        recipe.update(latent_source='sonic',run_gpu_hours=20,
            latent_contract_sha256=self.release['contract_sha256'])
        self.shared=dict(phase='E3-round1',paired_owner='C4',design_round=1,code_commit='c'*40,
            recipe=recipe,server_timeout_s=7200,manifest_sha256='a'*64,
            c3_data=dict(split='POOL_TRAIN',result_sha256='a'*64,
                split_lock_sha256=self.release['split_lock_sha256'],contract_sha256=self.release['contract_sha256']))

    def test_complete_native_release_required(self):
        validate_shared(self.shared,self.release,self.smoke)
        self.release['status']='PARTIAL_CHECKPOINT'
        with self.assertRaises(ValueError):validate_shared(self.shared,self.release,self.smoke)
        self.release['status']='COMPLETE';self.release['items'][0]['split']='DEV_GATE'
        with self.assertRaises(ValueError):validate_shared(self.shared,self.release,self.smoke)

    def test_no_recipe_drift_warm_start_or_budget_extension(self):
        for key,value in [('lr',1e-5),('resume','smoke.pt'),('run_gpu_hours',21),('no_x',True)]:
            shared=copy.deepcopy(self.shared);shared['recipe'][key]=value
            with self.subTest(field=key),self.assertRaises(ValueError):validate_shared(shared,self.release,self.smoke)

    def test_resume_keeps_data_code_and_target_step(self):
        previous=dict(status='COMPLETE',purpose='iad-e3-train',code_commit=self.shared['code_commit'],
            recipe=copy.deepcopy(self.shared['recipe']),c3_data=copy.deepcopy(self.shared['c3_data']),
            kernel_ref='hngnguynqucc/sc203-c2-iad-e3-r1')
        result=dict(status='RESUME_REQUIRED',step=100,latent_source='sonic',no_x=False,
            sources=8,allocated_gpus=2,checkpoint_sha256='b'*64)
        self.assertEqual(validate_resume(previous,result,self.shared)['step'],100)
        previous['recipe']['steps']+=1
        with self.assertRaises(ValueError):validate_resume(previous,result,self.shared)
        previous['recipe']['steps']-=1;result['step']=self.shared['recipe']['steps']
        with self.assertRaises(ValueError):validate_resume(previous,result,self.shared)

    def test_gpu_requires_complete_consumer_of_same_release(self):
        job=dict(status='COMPLETE',purpose='iad-consumer',private_verified=True,
            c3_data=copy.deepcopy(self.shared['c3_data']),expected_rows=8)
        result=dict(status='COMPLETE_IAD_NCT_CONSUMER',all_pass=True,real_data_model_calls=0,
            quality_metrics_computed=0,consumer=dict(n_sources=8,n_rows=8,
                rows=[dict(C_X_hashes_verified=True) for _ in range(8)],paired_no_x_coordinates=True))
        validate_consumer(job,result,self.shared)
        job['c3_data']['result_sha256']='f'*64
        with self.assertRaises(ValueError):validate_consumer(job,result,self.shared)
        job['c3_data']=copy.deepcopy(self.shared['c3_data']);result['consumer']['rows'].pop()
        with self.assertRaises(ValueError):validate_consumer(job,result,self.shared)


if __name__=='__main__':unittest.main()
