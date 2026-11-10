"""Synthetic evidence for paired noise, exact bytes and sealed-Cv inheritance."""
import copy
import unittest
import numpy as np
import torch
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE, array_sha256, inherited_clean_rows, paired_conditions, render_fixed_arms


class FakeDecoder:
    training = False

    def __init__(self, signed_zero=False):
        self.calls = []
        self.signed_zero = signed_zero

    def decoder(self, z):
        return torch.zeros((1,2,z.shape[-1]*2),dtype=z.dtype,device=z.device)

    def __call__(self, z, condition, prompts, strength):
        self.calls.append((id(z),prompts,strength))
        if strength == 0:
            out = self.decoder(z)
            return -out if self.signed_zero else out
        return condition.clone()


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.ec = np.zeros((1,64,4),np.float32)
        self.x = np.linspace(-.3,.4,16,dtype=np.float32).reshape(1,2,8)
        self.c = np.full_like(self.x,.2)
        self.meta = [dict(id='source_deg'+str(i),source_id='source',role='fgd-dev',
            official_split='train',specifics=['volume'],prompt='Increase the volume') for i in range(1,8)]
        self.result = dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES',manifest_sha256='manifest',
            official_split='train',role='fgd-dev',selection=False,fresh_test_accessed=False,
            sources=1,samples=7,rows=[dict(sample_id=r['id'],source_id='source',role='fgd-dev',
                official_split='train',attributes=['volume'],clean_sha256='clean') for r in self.meta],
            clean_rows=[dict(source_id='source',official_split='train',audio_hashes={'clean':'clean','Cv':'cv'},
                scores={'Cv':{'ssim':.65,'visqol':{'value':4.2,'crops':[4.2]*3}}})])
        self.lock = dict(manifest_sha256='manifest',metric_binding='a'*64)

    def test_noise_is_sample_specific_and_partition_order_independent(self):
        first = paired_conditions(self.ec,self.x,self.c,'a',.3)
        other = paired_conditions(self.ec,self.x,self.c,'b',.3)
        again = paired_conditions(self.ec,self.x,self.c,'a',.3)
        self.assertTrue(np.array_equal(first[0],again[0]))
        self.assertEqual(first[2],again[2])
        self.assertNotEqual(first[2]['latent_noise_sha256'],other[2]['latent_noise_sha256'])
        self.assertNotEqual(first[2]['noise_condition_sha256'],other[2]['noise_condition_sha256'])
        self.assertNotEqual(NOISE_RECIPE['latent_domain'],NOISE_RECIPE['condition_domain'])

    def test_noise_matches_stereo_rms_and_handles_silence(self):
        _,conditions,receipt = paired_conditions(self.ec,self.x,self.c,'a',.3)
        self.assertAlmostEqual(receipt['input_rms'],receipt['noise_condition_rms'],places=7)
        self.assertIs(conditions['oracle'],self.x)
        self.assertIs(conditions['clean_condition'],self.c)
        _,silent,_ = paired_conditions(self.ec,np.zeros_like(self.x),self.c,'a',0.)
        self.assertEqual(np.count_nonzero(silent['noise_condition']),0)

    def test_no_input_mutation_or_silent_dtype_coercion(self):
        original = [array_sha256(x) for x in [self.ec,self.x,self.c]]
        paired_conditions(self.ec,self.x,self.c,'a',.3)
        self.assertEqual(original,[array_sha256(x) for x in [self.ec,self.x,self.c]])
        with self.assertRaisesRegex(ValueError,'float32'):
            paired_conditions(self.ec.astype('float64'),self.x,self.c,'a',.3)

    def test_invalid_sigma_shape_and_nonfinite_rejected(self):
        for sigma in [-1.,float('nan'),float('inf'),True]:
            with self.assertRaises(ValueError):paired_conditions(self.ec,self.x,self.c,'a',sigma)
        with self.assertRaises(ValueError):paired_conditions(self.ec,self.x[:,:,1:],self.c,'a',.3)
        self.x[0,0,0] = np.nan
        with self.assertRaises(ValueError):paired_conditions(self.ec,self.x,self.c,'a',.3)

    def test_all_arms_share_latent_and_unchanged_prompt(self):
        model = FakeDecoder()
        waves,receipt = render_fixed_arms(model,self.ec,self.x,self.c,'a','fixed prompt',.3,'cpu')
        self.assertEqual(set(waves),{'oracle','clean_condition','noise_condition'})
        self.assertEqual(len({row[0] for row in model.calls}),1)
        self.assertTrue(all(row[1]==['fixed prompt'] for row in model.calls[1:]))
        self.assertTrue(receipt['w0_bit_exact'])
        self.assertEqual(receipt['clean_codec_generation_calls'],0)
        self.assertEqual(receipt['metric_calls'],0)

    def test_signed_zero_fails_bit_exact_sanity(self):
        _,receipt = render_fixed_arms(FakeDecoder(signed_zero=True),self.ec,self.x,self.c,'a','fixed prompt',.3,'cpu')
        self.assertFalse(receipt['w0_bit_exact'])

    def test_training_mode_refuses_evaluation(self):
        model=FakeDecoder();model.training=True
        with self.assertRaisesRegex(ValueError,'eval'):
            render_fixed_arms(model,self.ec,self.x,self.c,'a','prompt',.3,'cpu')

    def test_inherits_original_cv_without_metric_callback(self):
        before=copy.deepcopy(self.result)
        rows,binding=inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')
        self.assertEqual(binding,'a'*64)
        self.assertEqual(rows[0]['scores']['Cv'],{'ssim':.65,'visqol':4.2})
        self.assertTrue(rows[0]['reused_sealed_reference'])
        self.assertEqual(rows[0]['new_clean_metric_calls'],0)
        self.assertEqual(self.result,before)

    def test_missing_duplicate_and_split_owners_rejected(self):
        with self.assertRaises(ValueError):inherited_clean_rows(self.meta,[],'manifest')
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            inherited_clean_rows(self.meta,[(self.result,self.lock)]*2,'manifest')
        self.result['rows'].pop();self.result['samples']-=1
        with self.assertRaisesRegex(ValueError,'whole source'):
            inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')

    def test_reference_identity_and_provenance_rejected(self):
        original=copy.deepcopy(self.result)
        self.result['clean_rows'][0]['audio_hashes']['clean']='changed'
        with self.assertRaisesRegex(ValueError,'identity'):inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')
        self.result=original
        self.meta[0]['official_split']='test'
        with self.assertRaisesRegex(ValueError,'train dev'):inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')

    def test_metric_recipe_and_finite_reference_required(self):
        self.lock['manifest_sha256']='changed'
        with self.assertRaisesRegex(ValueError,'manifest'):inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')
        self.lock['manifest_sha256']='manifest'
        self.result['clean_rows'][0]['scores']['Cv']['visqol']['value']=float('nan')
        with self.assertRaisesRegex(ValueError,'Nonfinite'):inherited_clean_rows(self.meta,[(self.result,self.lock)],'manifest')


if __name__ == '__main__':
    unittest.main(verbosity=2)
