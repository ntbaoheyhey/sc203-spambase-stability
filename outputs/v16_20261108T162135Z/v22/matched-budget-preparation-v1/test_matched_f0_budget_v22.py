"""Synthetic checks for real-quota and complete-session boundary failures."""
import copy
import unittest
from matched_f0_budget_v22 import derive


class TestMatchedBudget(unittest.TestCase):
    def setUp(self):
        self.template = dict(training=dict(batch_size=4, latent_window=64, checkpoint_seconds=1200),
            execution=dict(total_t4_hour_cap=8))
        arm = dict(batch_size=4, latent_window=64, synthetic_optimizer_steps=5,
            step_seconds=[10., 8., 8., 8., 8.], checkpoint_seconds=.1, load_seconds=4.,
            max_memory_allocated=14, max_memory_reserved=15, device_total_memory=16)
        self.device = dict(status='PASS_SYNTHETIC_MATCHED_DEVICE_PROFILE', scientific_training_steps=0,
            metric_calls=0, real_audio=False, devices=['Tesla T4', 'Tesla T4'], runtime={'pin': 'fixed'},
            arms=[dict(arm, arm='FGD'), dict(arm, arm='DFT')])
        self.cache = dict(status='PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT', sources=570,
            samples=3990, partitions=21, tests=39, complete_original_source_support=True,
            model_calls=0, metric_calls=0, scientific_training_steps=0, runtime={'pin': 'fixed'},
            session_wall_seconds=1000., load_timings=[dict(seconds=2.)])
        self.accounting = dict(status='TERMINAL_WITHIN_RESERVED_BOUND', terminal_status='COMPLETE',
            pending_reservation=False, allocated_t4_count=2, charged_t4_hours=5/6,
            logged_t4_hours=.2, startup_finalization_margin_s=600)
        self.quota = dict(lquangnhtt=dict(account='lquangnhtt', verified_identity='lquangnhtt',
            status='VERIFIED_FRESH_SC203_GPU_QUOTA', age_seconds=1., available_t4_hours=20.))
        self.accounts = dict(FGD='lquangnhtt', DFT='lquangnhtt')

    def run_plan(self):
        return derive(self.template, self.device, self.cache, self.accounting, self.quota, self.accounts)

    def test_equal_steps_budget_and_cumulative_margin(self):
        result = self.run_plan()
        a, b = (result['plans'][arm] for arm in ('FGD', 'DFT'))
        self.assertEqual(a['training'], b['training'])
        self.assertEqual(a['feasibility']['required_t4_hours'], b['feasibility']['required_t4_hours'])
        self.assertLessEqual(a['feasibility']['maximum_cap_with_launcher_margin_t4_hours'], 8)
        self.assertLessEqual(a['feasibility']['projected_session_seconds'], a['feasibility']['session_limit_seconds'])
        self.assertIsNone(self.template['training'].get('max_steps'))

    def test_same_account_requires_combined_quota(self):
        self.quota['lquangnhtt']['available_t4_hours'] = 8
        with self.assertRaisesRegex(ValueError, 'both reservations'):
            self.run_plan()

    def test_stale_or_future_quota_refused(self):
        for age in (-1, 901):
            self.quota['lquangnhtt']['age_seconds'] = age
            with self.assertRaisesRegex(ValueError, 'Stale quota'):
                self.run_plan()

    def test_foreign_account_refused(self):
        self.accounts['DFT'] = 'unapproved'
        with self.assertRaisesRegex(ValueError, 'authorized SC203'):
            self.run_plan()

    def test_incomplete_cache_refused(self):
        self.cache['sources'] = 569
        with self.assertRaisesRegex(ValueError, 'complete cache'):
            self.run_plan()

    def test_unreconciled_prior_refused(self):
        self.accounting['pending_reservation'] = True
        with self.assertRaisesRegex(ValueError, 'accounting'):
            self.run_plan()

    def test_cpu_and_gpu_runtime_must_match(self):
        self.cache['runtime'] = {'pin': 'changed'}
        with self.assertRaisesRegex(ValueError, 'runtimes differ'):
            self.run_plan()

    def test_unfinishable_job_refused(self):
        self.cache['session_wall_seconds'] = 7000
        with self.assertRaisesRegex(ValueError, 'cannot fit'):
            self.run_plan()

    def test_slower_arm_sets_common_steps(self):
        before = self.run_plan()['plans']['FGD']['training']['max_steps']
        self.device['arms'][1]['step_seconds'][0] = 20
        result = self.run_plan()['plans']
        self.assertLess(result['FGD']['training']['max_steps'], before)
        self.assertEqual(result['FGD']['training'], result['DFT']['training'])


if __name__ == '__main__':
    unittest.main()
