"""Kaggle-only K7 geometry/energy/restore fixtures without project audio."""
from pathlib import Path
import sys
import types
import unittest
from stitch_adapter import true_starts,equal_power_stitch,infer_geometry


class StitchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        import torch
        torch.set_num_threads(2)

    def test_true_starts_stop_at_full_coverage(self):
        self.assertEqual(true_starts(3969000,441000),[0,882000,1764000,2646000])
        self.assertEqual(true_starts(1323000,441000),[0])

    def test_overlap_variants_have_expected_starts(self):
        self.assertEqual(true_starts(3969000,220500),[0,1102500,2205000,3307500])
        self.assertEqual(true_starts(3969000,661500),[0,661500,1323000,1984500,2646000])

    def test_equal_power_correlated_constants_show_gain(self):
        import torch
        a=torch.ones((1,2,101));out=equal_power_stitch([a,a],[0,50],151)
        self.assertAlmostEqual(float(out[0,0,75]),2**.5,places=6)
        self.assertEqual(float(out[0,0,0]),1.);self.assertEqual(float(out[0,0,-1]),1.)

    def test_equal_power_orthogonal_channels_preserve_energy(self):
        import torch
        a=torch.zeros((1,2,101));b=a.clone();a[:,0]=1.;b[:,1]=1.
        out=equal_power_stitch([a,b],[0,50],151)
        self.assertTrue(torch.allclose(out.square().sum(1),torch.ones((1,151)),atol=2e-6,rtol=0))

    def test_missing_tail_stays_zero_without_origin_shift(self):
        import torch
        a=torch.ones((1,2,99));out=equal_power_stitch([a,a],[0,50],151)
        self.assertTrue(torch.equal(out[...,149:],torch.zeros((1,2,2))))
        self.assertEqual(float(out[0,0,148]),1.)

    def fake(self,variant,fail=False):
        import torch
        from unittest.mock import patch
        seen=[];old_starts=lambda length,skip_redundant=True:true_starts(length,441000)
        core=types.ModuleType('core');core.chunk_starts=old_starts;core.OVERLAP=441000;core.CHUNK=1323000
        def flow(*args,**kwargs):seen.append(kwargs['audiocond_latents'])
        class Engine:
            model=types.SimpleNamespace(inference_flow=flow)
            def load(self):pass
            def infer(self,audio,item,config,chunk_directory):
                if fail:raise RuntimeError('injected')
                starts=core.chunk_starts(audio.shape[-1],True)
                for _ in starts:self.model.inference_flow(audiocond_latents='carry')
                return audio,dict(starts=starts,n_chunks=len(starts))
        config=types.SimpleNamespace(skip_redundant=True,stitch='fix',steps=10,guidance=1,solver='Euler',amp=False,vae_fp16=False,vae_mode='mode')
        engine=Engine()
        with patch.dict(sys.modules,{'core':core}):
            if fail:
                with self.assertRaises(RuntimeError):infer_geometry(engine,torch.empty(2,3969000),{},config,variant)
            else:infer_geometry(engine,torch.empty(2,3969000),{},config,variant)
        self.assertIs(core.chunk_starts,old_starts);self.assertIs(engine.model.inference_flow,flow)
        self.assertFalse(hasattr(core,'_v26_k7_active'))
        return seen

    def test_carry_off_overrides_every_call_and_restores(self):
        self.assertEqual(self.fake('N10'),[None]*4)

    def test_carry_on_keeps_existing_condition(self):
        self.assertEqual(self.fake('L15'),['carry']*5)

    def test_inference_exception_restores_hooks(self):
        self.fake('N10',fail=True)


if __name__=='__main__':unittest.main()
