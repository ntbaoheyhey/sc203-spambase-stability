"""Paired randomness, information separation, and full allocation boundaries."""
import copy
import unittest
import torch
from sonic_panel.paired_decoder_training import (window_schedule, oracle_latents,
    fgd_condition, forward_arm, stream_seed, validate_arm_budget, validate_matched_plans)


class PairedTrainingTests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        self.rows = [dict(id=f's{s}_{v}', source_id=f's{s}', role='fgd-train', official_split='train')
                     for s in range(3) for v in range(7)]
        self.z = torch.arange(48, dtype=torch.float32).reshape(2, 3, 8)/48
        self.x = torch.ones(2, 2, 64)
        self.c = self.x * 0.5

    def test_schedule_independent_of_manifest_order(self):
        a = window_schedule(self.rows, 22, 1, 20, 645, 64)
        b = window_schedule(list(reversed(self.rows)), 22, 1, 20, 645, 64)
        self.assertEqual(a, b)
        self.assertTrue(all(0 <= row['offset'] <= 581 for row in a))
        self.assertNotEqual(a, window_schedule(self.rows, 22, 2, 20, 645, 64))

    def test_closed_support(self):
        for rows in (self.rows[:-1], self.rows+[self.rows[0]]):
            with self.assertRaises(ValueError): window_schedule(rows, 22, 1, 4, 645, 64)
        self.rows[0]['official_split'] = 'test'
        with self.assertRaises(ValueError): window_schedule(self.rows, 22, 1, 4, 645, 64)

    def test_latent_noise_identical_after_condition_rng(self):
        a = oracle_latents(self.z, 0.2, 22, 7)
        before_z, before_x, before_c = self.z.clone(), self.x.clone(), self.c.clone()
        fgd_condition(self.x, self.c, [0.8, 0.1, 0.1], 22, 7)
        b = oracle_latents(self.z, 0.2, 22, 7)
        self.assertTrue(torch.equal(a, b))
        for a,b in ((self.z,before_z),(self.x,before_x),(self.c,before_c)):
            self.assertTrue(torch.equal(a,b))

    def test_resume_step_has_no_hidden_rng_dependency(self):
        expected = oracle_latents(self.z, 0.2, 22, 10)
        for step in (1, 12, 4): oracle_latents(self.z, 0.2, 22, step)
        self.assertTrue(torch.equal(expected, oracle_latents(self.z, 0.2, 22, 10)))
        self.assertNotEqual(stream_seed(22,10,'condition'), stream_seed(22,10,'latent'))
        with self.assertRaises(ValueError): stream_seed(22,0,'latent')

    def test_dft_does_not_receive_input_waveform_or_prompt(self):
        class OnlyLatent:
            def __call__(self, z, *, strength):
                return z*strength
        self.assertTrue(torch.equal(forward_arm('DFT', OnlyLatent(), self.z), self.z))
        for kw in ({'condition': self.x}, {'prompts':['fix','fix']}):
            with self.assertRaises(ValueError): forward_arm('DFT', OnlyLatent(), self.z, **kw)
        with self.assertRaises(ValueError): forward_arm('FGD', OnlyLatent(), self.z)

    def test_sigma_precision_and_condition_contract(self):
        self.assertTrue(torch.equal(oracle_latents(self.z, 0, 22, 1), self.z))
        for sigma in (True, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError): oracle_latents(self.z, sigma, 22, 1)
        with self.assertRaises(ValueError): oracle_latents(self.z.half(), 0.2, 22, 1)
        with self.assertRaises(ValueError): fgd_condition(self.x, self.c, [1,0,0], 22, 1)


class MatchedBudgetTests(unittest.TestCase):
    def setUp(self):
        self.f = dict(status='PASS', arm='FGD', account='mnhcutephoomaique', t4_count=2,
            session_limit_seconds=10800, prior_f0_t4_seconds=3600, other_f0_reserved_t4_seconds=3600,
            prior_f0_accounting_complete=True, available_t4_hours=10, required_t4_hours=6,
            setup_seconds_bound=600, finalization_seconds_bound=300, step_seconds_bound=60,
            projected_session_seconds=8160, step_bound_includes_checkpoint_io=True)
        self.e = dict(arm='FGD', total_t4_hour_cap=8, t4_count=2, remote_timeout_seconds=10800)
        self.t = dict(max_training_seconds=7200, max_steps=100, checkpoint_seconds=1200)

    def plan(self):
        return validate_arm_budget(self.f,self.e,self.t,'FGD')

    def test_full_two_device_cost_and_exact_eight_hour_cap(self):
        result = self.plan()
        self.assertEqual(result['full_session_t4_seconds'],21600)
        self.assertEqual(result['maximum_total_f0_t4_hours'],8)
        self.f['prior_f0_t4_seconds'] += 1
        with self.assertRaises(ValueError): self.plan()

    def test_one_arm_cannot_consume_other_accounting(self):
        self.f['arm']='DFT'
        with self.assertRaises(ValueError): self.plan()
        self.setUp(); self.f['prior_f0_accounting_complete']=False
        with self.assertRaises(ValueError): self.plan()

    def test_quota_and_positive_finite_bounds(self):
        for field, value in [('available_t4_hours',5.9),('required_t4_hours',5),
                             ('step_seconds_bound',float('nan')),('projected_session_seconds',True)]:
            with self.subTest(field=field):
                self.setUp(); self.f[field]=value
                with self.assertRaises(ValueError): self.plan()

    def test_fixed_steps_and_checkpoint_io_must_fit(self):
        self.t['max_steps']=121
        with self.assertRaises(ValueError): self.plan()
        self.setUp(); self.t['checkpoint_seconds']=1750
        with self.assertRaises(ValueError): self.plan()
        self.setUp(); self.f['step_bound_includes_checkpoint_io']=False
        with self.assertRaises(ValueError): self.plan()

    def test_authorized_expanded_profiles_only(self):
        for account in ('cementtttt','tnpham1710'):
            self.f['account']=account
            self.plan()
        self.f['account']='foreign'
        with self.assertRaises(ValueError): self.plan()

    def matched(self):
        plan = dict(feasibility=self.f, execution=self.e, training=self.t, trainable_parameters=182099)
        for field in ('train_manifest_sha256','dev_manifest_sha256','select_manifest_sha256',
                      'sigma_receipt_sha256','vae_weights_sha256','metric_binding','phase_r_analysis_sha256'):
            plan[field]='a'*64
        other = copy.deepcopy(plan)
        other['feasibility']['arm']=other['execution']['arm']='DFT'
        return {'FGD':plan,'DFT':other}

    def test_matched_recipe_and_provenance(self):
        plans=self.matched()
        self.assertEqual(set(validate_matched_plans(plans)),{'FGD','DFT'})
        plans['DFT']['training']['max_steps']=90
        with self.assertRaises(ValueError): validate_matched_plans(plans)
        plans=self.matched(); plans['DFT']['sigma_receipt_sha256']='b'*64
        with self.assertRaises(ValueError): validate_matched_plans(plans)

    def test_matched_capacity_and_allocated_budget(self):
        plans=self.matched(); plans['DFT']['trainable_parameters']-=19
        with self.assertRaises(ValueError): validate_matched_plans(plans)
        plans=self.matched()
        plans['DFT']['feasibility']['session_limit_seconds']=10000
        plans['DFT']['execution']['remote_timeout_seconds']=10000
        with self.assertRaises(ValueError): validate_matched_plans(plans)


if __name__ == '__main__':
    unittest.main()
