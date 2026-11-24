"""Metadata corruption controls for the real GPU smoke result reader."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'scripts/lanes/c2'))
from verify_iad_training import verify_records


class TrainingVerifier(unittest.TestCase):
    def fixture(self):
        recipe=dict(steps=2,require_sources=1,probe_sources=1,accumulation=1,no_x=False,latent_source='oracle')
        gpu=dict(pass_=True,device_count=2,cuda_available=True,devices=['Tesla T4']*2);gpu['pass']=True
        before=dict(n_sources=1,mean_loss=2.0,rows=[dict(source_id='s',variant_id='v',
            start_sample=0,frames=96,loss=2.0,wave_l1=1.0,mrstft=1.0)])
        after=copy.deepcopy(before);after['mean_loss']=1.0;after['rows'][0].update(loss=1.0,wave_l1=0.5,mrstft=0.5)
        result=dict(status='COMPLETE',step=2,sources=1,allocated_gpus=2,no_x=False,latent_source='oracle',
            fixed_probe_before=before,fixed_probe_after=after,fixed_probe_loss_decreased=True,checkpoint_sha256='a'*64)
        history=[dict(step=step,loss=1.0,grad_norm=0.1,seconds=float(step),samples=[{'source_id':'s'}]) for step in (1,2)]
        return recipe,result,gpu,history,before,after

    def test_complete_log_and_probe_required(self):
        values=self.fixture();checked=verify_records(*values)
        self.assertTrue(checked['complete']);self.assertFalse(checked['train_200_step_smoke_complete'])
        values[3].pop()
        with self.assertRaises(ValueError): verify_records(*values)

    def test_actual_gpu_and_finite_loss_required(self):
        values=self.fixture();values[2]['device_count']=0
        with self.assertRaises(ValueError): verify_records(*values)
        values=self.fixture();values[3][0]['grad_norm']=float('nan')
        with self.assertRaises(ValueError): verify_records(*values)

    def test_changed_probe_window_rejected(self):
        values=self.fixture();values[5]['rows'][0]['start_sample']=2048
        with self.assertRaises(ValueError): verify_records(*values)
        values=self.fixture();values[1]['fixed_probe_loss_decreased']=False
        with self.assertRaises(ValueError): verify_records(*values)


if __name__=='__main__': unittest.main()
