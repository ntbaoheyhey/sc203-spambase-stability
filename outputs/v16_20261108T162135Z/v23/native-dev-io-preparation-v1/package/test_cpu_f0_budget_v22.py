import copy
import unittest

from cpu_f0_budget_v22 import validate_cpu_devices, validate_cpu_matched_plans, PROVENANCE_FIELDS


def fixture():
    training = dict(seed=20261111, batch_size=4, latent_window=64, max_steps=77,
                    checkpoint_seconds=1200, max_training_seconds=2618, target='C',
                    dtype='float32', learning_rate=1e-4, losses={'waveform': 1},
                    condition_probabilities=[0.8, 0.1, 0.1])
    profile = dict(status='PASS_SYNTHETIC_MATCHED_CPU_TRAIN_PROFILE', devices=['cpu'],
                   real_audio=False, metric_calls=0, scientific_training_steps=0,
                   arms=[dict(arm=arm, step_seconds=[20, 21, 22, 23, 24], checkpoint_seconds=1,
                              device='cpu', allocated_t4_count=0, cpu_threads=2, batch_size=4,
                              latent_window=64, synthetic_optimizer_steps=5) for arm in ('FGD', 'DFT')])
    plans = {}
    for arm in ('FGD', 'DFT'):
        original = dict(training=copy.deepcopy(training), execution={'arm': arm},
                        feasibility={'account': 'lquangnhtt', 'setup_seconds_bound': 9031},
                        trainable_parameters=182099, **{key: 'a' * 64 for key in PROVENANCE_FIELDS})
        plans[arm] = dict(original_plan=original, training=dict(training, max_training_seconds=4620),
                          execution=dict(arm=arm, device='cpu', t4_count=0, total_t4_hour_cap=8,
                                         cpu_threads=2, initialization='fresh_original_seed',
                                         synthetic_checkpoint_reuse=False, partial_checkpoint_reuse=False,
                                         remote_timeout_seconds=15000),
                          feasibility=dict(status='PASS_CPU_RECOVERY', arm=arm, account='lquangnhtt',
                                           t4_count=0, session_limit_seconds=15000,
                                           prior_f0_t4_seconds=28800, other_f0_reserved_t4_seconds=0,
                                           prior_f0_accounting_complete=True, setup_seconds_bound=9031,
                                           step_seconds_bound=60, finalization_seconds_bound=600,
                                           step_bound_includes_checkpoint_io=True,
                                           real_cache_io_step_seconds_bound=10,
                                           projected_session_seconds=14311),
                          cpu_profile=copy.deepcopy(profile), trainable_parameters=182099,
                          **{key: 'a' * 64 for key in PROVENANCE_FIELDS})
    return plans


class CPURecoveryBudget(unittest.TestCase):
    def test_valid_no_gpu_and_prior_cost_retained(self):
        budgets = validate_cpu_matched_plans(fixture())
        for budget in budgets.values():
            self.assertEqual(budget['full_session_t4_seconds'], 0)
            self.assertEqual(budget['maximum_total_f0_t4_hours'], 8)
            self.assertEqual(validate_cpu_devices(budget, False, 2), 0)

    def test_scientific_recipe_changes_rejected(self):
        for field, value in [('max_steps', 76), ('seed', 1), ('target', 'X'),
                             ('batch_size', 2), ('learning_rate', 2e-4)]:
            with self.subTest(field=field):
                plans = fixture()
                for plan in plans.values():
                    plan['training'][field] = value
                with self.assertRaises(ValueError):
                    validate_cpu_matched_plans(plans)

    def test_incomplete_or_invalid_profile_rejected(self):
        for field, value in [('real_audio', True), ('scientific_training_steps', 1), ('metric_calls', 1)]:
            plans = fixture()
            for plan in plans.values():
                plan['cpu_profile'][field] = value
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)
        for times in ([1], [1, 2, 3, 4, float('nan')]):
            plans = fixture()
            plans['FGD']['cpu_profile']['arms'][0]['step_seconds'] = times
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)

    def test_real_io_and_both_arm_speed_required(self):
        for key, value in [('real_cache_io_step_seconds_bound', 0), ('step_seconds_bound', 49)]:
            plans = fixture()
            plans['FGD']['feasibility'][key] = value
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)

    def test_complete_step_count_and_setup_envelope_required(self):
        plans = fixture()
        plans['FGD']['training']['max_training_seconds'] = 100
        with self.assertRaises(ValueError):
            validate_cpu_matched_plans(plans)
        plans = fixture()
        plans['FGD']['feasibility']['setup_seconds_bound'] = 9000
        with self.assertRaises(ValueError):
            validate_cpu_matched_plans(plans)

    def test_checkpoint_deadline_and_full_session_required(self):
        plans = fixture()
        plans['FGD']['training']['checkpoint_seconds'] = 1800
        with self.assertRaises(ValueError):
            validate_cpu_matched_plans(plans)
        plans = fixture()
        plans['FGD']['execution']['remote_timeout_seconds'] = 10000
        plans['FGD']['feasibility']['session_limit_seconds'] = 10000
        with self.assertRaises(ValueError):
            validate_cpu_matched_plans(plans)

    def test_prior_accounting_and_gpu_allocation_rejected(self):
        for key, value in [('prior_f0_accounting_complete', False), ('prior_f0_t4_seconds', 28801), ('t4_count', 1)]:
            plans = fixture()
            plans['FGD']['feasibility'][key] = value
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)

    def test_synthetic_or_partial_weights_rejected(self):
        for field in ('synthetic_checkpoint_reuse', 'partial_checkpoint_reuse'):
            plans = fixture()
            plans['FGD']['execution'][field] = True
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)

    def test_provenance_capacity_and_pair_mismatch_rejected(self):
        for field, value in [('train_manifest_sha256', 'b' * 64), ('trainable_parameters', 182100)]:
            plans = fixture()
            plans['FGD'][field] = value
            with self.assertRaises(ValueError):
                validate_cpu_matched_plans(plans)
        plans = fixture()
        plans['DFT']['training']['max_training_seconds'] += 1
        with self.assertRaises(ValueError):
            validate_cpu_matched_plans(plans)

    def test_actual_device_must_be_cpu(self):
        budget = validate_cpu_matched_plans(fixture())['FGD']
        for cuda, threads in [(True, 2), (False, 4)]:
            with self.assertRaises(ValueError):
                validate_cpu_devices(budget, cuda, threads)


if __name__ == '__main__':
    unittest.main()
