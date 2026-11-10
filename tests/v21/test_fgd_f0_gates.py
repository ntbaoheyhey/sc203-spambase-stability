"""Planted F0 threshold effects and complete-source ownership tests."""
import copy
import unittest
from sonic_panel.fgd_f0_gates import ARMS, CONTRACT, analyze_f0, gate_verdict, run_f0_gate, source_estimate, validate_support


class F0GateTests(unittest.TestCase):
    def setUp(self):
        sources = [str(i) for i in range(64)]
        self.manifest = dict(role='fgd-dev', sources=64, rows=[dict(
            id=s+'_deg'+str(i), source_id=s, official_split='train', role='fgd-dev',
            specifics=['volume'], prompt='Increase the volume') for s in sources for i in range(1, 8)])
        self.result = dict(status='COMPLETE_F0_ORACLE_DEV', official_split='train', role='fgd-dev',
            selection=False, fresh_test_accessed=False, manifest_sha256='manifest', contract=copy.deepcopy(CONTRACT),
            metric_binding='a'*64, checkpoint_sha256='b'*64, sigma_receipt_sha256='c'*64,
            phase_r_analysis_sha256='d'*64, evaluation_spec_sha256='e'*64, sources=64, samples=448,
            clean_rows=[dict(source_id=s, official_split='train', clean_sha256='clean-'+s,
                scores={'Cv':dict(ssim=.6, visqol=4.)}) for s in sources], rows=[])
        for meta in self.manifest['rows']:
            self.result['rows'].append(dict(sample_id=meta['id'], source_id=meta['source_id'],
                official_split='train', role='fgd-dev', attributes=meta['specifics'], prompt=meta['prompt'],
                clean_sha256='clean-'+meta['source_id'], training_target='C', checkpoint_selected_on_dev=False,
                shared_perturbed_latent=True, noise_rms_matched_to_X=True, w0_bit_exact=True,
                scores={arm:dict(ssim=value, visqol=4.) for arm,value in
                        [('oracle',.7), ('clean_condition',.91), ('noise_condition',.6)]}))

    def analyze(self):
        return analyze_f0(self.manifest, [self.result], 'manifest')

    def test_planted_complete_pass(self):
        result = self.analyze()
        self.assertEqual((result['f0_1'], result['f0_2'], result['f1_allowed']), ('PASS','PASS',True))
        self.assertAlmostEqual(result['paired_delta_vs_cv']['oracle']['ssim']['mean'], .1)

    def test_inclusive_point_thresholds_and_strict_ci(self):
        args = [dict(mean=.05, ci_low=.001), dict(mean=0.), dict(mean=.9), dict(mean=-.01), True]
        self.assertTrue(gate_verdict(*args)['f1_allowed'])
        args[0]['ci_low'] = 0.
        self.assertFalse(gate_verdict(*args)['f1_allowed'])

    def test_each_required_threshold_can_close_its_gate(self):
        cases = [(0,'mean',.049), (0,'ci_low',-.001), (1,'mean',-.001), (2,'mean',.899), (3,'mean',-.011)]
        for index, field, value in cases:
            args = [dict(mean=.05,ci_low=.001),dict(mean=0.),dict(mean=.9),dict(mean=-.01),True]
            args[index][field] = value
            self.assertFalse(gate_verdict(*args)['f1_allowed'])
        self.assertFalse(gate_verdict(dict(mean=.1,ci_low=.01),dict(mean=0.),dict(mean=.91),dict(mean=0.),False)['f1_allowed'])

    def test_failed_exact_off_is_scientific_sanity_failure(self):
        self.result['rows'][0]['w0_bit_exact'] = False
        result = self.analyze()
        self.assertEqual((result['f0_1'], result['f0_2'], result['f1_allowed']), ('PASS','FAIL',False))

    def test_missing_variant_rejected_before_aggregation(self):
        self.result['rows'].pop()
        self.result['samples'] -= 1
        with self.assertRaisesRegex(ValueError, 'Complete manifest'):
            self.analyze()

    def test_overlapping_owners_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            validate_support(self.manifest, [self.result, copy.deepcopy(self.result)], 'manifest')

    def test_test_data_and_wrong_role_rejected(self):
        self.manifest['rows'][0]['official_split'] = 'test'
        with self.assertRaisesRegex(ValueError, 'train-only'):
            self.analyze()

    def test_sanity_arm_and_prompt_must_be_present_and_fixed(self):
        original = copy.deepcopy(self.result)
        self.result['rows'][0]['scores'].pop('noise_condition')
        with self.assertRaisesRegex(ValueError, 'arm'):
            self.analyze()
        self.result = original
        self.result['rows'][0]['prompt'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'Prompt changed'):
            self.analyze()

    def test_mixed_model_runtime_or_contract_rejected(self):
        self.result['contract']['primary_delta_min'] = .01
        with self.assertRaisesRegex(ValueError, 'contract changed'):
            self.analyze()

    def test_dev_selected_checkpoint_rejected(self):
        self.result['rows'][0]['checkpoint_selected_on_dev'] = True
        with self.assertRaisesRegex(ValueError, 'checkpoint selection'):
            self.analyze()

    def test_nonfinite_scores_rejected(self):
        self.result['rows'][0]['scores']['oracle']['ssim'] = float('nan')
        with self.assertRaisesRegex(ValueError, 'Finite numeric'):
            self.analyze()

    def test_variants_are_clustered_not_independent_replicates(self):
        a = source_estimate(['a','b','c'], [0.,.4,1.])
        b = source_estimate(['a']*7+['b']*7+['c']*7, [0.]*7+[.4]*7+[1.]*7)
        for key in ['mean','ci_low','ci_high','sources']:
            self.assertAlmostEqual(a[key], b[key])
        self.assertEqual(source_estimate(['a']*7+['b'], [0.]*7+[1.])['mean'], .5)

    def test_missing_scientific_bindings_refuse_real_entry_point(self):
        with self.assertRaisesRegex(ValueError, 'remains gated'):
            run_f0_gate({})


if __name__ == '__main__':
    unittest.main(verbosity=2)
