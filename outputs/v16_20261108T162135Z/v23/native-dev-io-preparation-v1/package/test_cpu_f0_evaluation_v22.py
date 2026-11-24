"""CPU provenance faults at the actual DFT evaluation boundary; synthetic only."""
import copy
import json
from pathlib import Path
import unittest

from sonic_panel import dft_f0
from sonic_panel.f0_plan_validation import validate_evaluation_training_plans
from sonic_panel.paired_decoder_training import validate_matched_plans
from tests.v22.test_dft_f0 import FileBindingTests
from test_cpu_f0_budget_v22 import fixture as cpu_fixture


class CPUFinalEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.original = FileBindingTests()
        self.original.setUp()
        self.addCleanup(self.original.doCleanups)

    def spec(self):
        spec = self.original.spec()
        originals = json.loads(Path(spec['matched_plans']['path']).read_text())
        plans = cpu_fixture()
        for arm, plan in plans.items():
            prior = originals[arm]
            plan['original_plan'] = copy.deepcopy(prior)
            for key in ('train_manifest_sha256', 'dev_manifest_sha256', 'select_manifest_sha256',
                        'sigma_receipt_sha256', 'vae_weights_sha256', 'metric_binding',
                        'phase_r_analysis_sha256', 'trainable_parameters'):
                plan[key] = prior[key]
            plan['training'] = dict(prior['training'], max_training_seconds=6000, checkpoint_seconds=1200)
            plan['feasibility'].update(account=prior['feasibility']['account'],
                projected_session_seconds=15691, session_limit_seconds=16000)
            plan['execution']['remote_timeout_seconds'] = 16000
        validate_evaluation_training_plans(plans)
        pin = self.original.fixture.pin
        spec['matched_plans'] = pin('cpu-matched-plans.json', plans)
        config = json.loads(Path(spec['training_config']['path']).read_text())
        config.update(matched_plans=spec['matched_plans'], training=plans['DFT']['training'])
        spec['training_config'] = pin('cpu-config.json', config)
        self.original.fixture.replace(spec, 'checkpoint_receipt', lambda value: value.update(
            config_sha256=spec['training_config']['sha256'], matched_plans_sha256=spec['matched_plans']['sha256']))
        self.original.fixture.replace(spec, 'evaluation_spec', lambda value: value.update(
            matched_plans_sha256=spec['matched_plans']['sha256']))
        return spec, plans

    def test_original_gpu_path_is_unchanged(self):
        spec = self.original.spec()
        plans = json.loads(Path(spec['matched_plans']['path']).read_text())
        self.assertEqual(validate_evaluation_training_plans(plans), validate_matched_plans(plans))
        self.assertTrue(dft_f0.verify_bindings(spec)['clean_rows'][0]['reused_sealed_reference'])

    def test_cpu_final_checkpoint_preserves_original_cv(self):
        spec, plans = self.spec()
        self.assertEqual(validate_evaluation_training_plans(plans)['DFT']['full_session_t4_seconds'], 0)
        self.assertTrue(dft_f0.verify_bindings(spec)['clean_rows'][0]['reused_sealed_reference'])

    def test_cpu_partial_result_remains_ineligible(self):
        for mutation in ({'fixed_steps_complete': False}, {'steps': 99}, {'arm': 'FGD'}):
            spec, _ = self.spec()
            self.original.fixture.replace(spec, 'training_result', lambda value: value.update(mutation))
            with self.assertRaises(ValueError):
                dft_f0.verify_bindings(spec)

    def test_cpu_scientific_changes_and_cost_overrun_refuse(self):
        _, original = self.spec()
        for field, value in [('max_steps', 99), ('seed', 7)]:
            plans = copy.deepcopy(original)
            for plan in plans.values():
                plan['training'][field] = value
            with self.assertRaises(ValueError):
                validate_evaluation_training_plans(plans)
        plans = copy.deepcopy(original)
        plans['DFT']['feasibility']['prior_f0_t4_seconds'] = 28801
        with self.assertRaises(ValueError):
            validate_evaluation_training_plans(plans)

    def test_mixed_device_and_missing_ancestry_refuse(self):
        _, original = self.spec()
        plans = copy.deepcopy(original)
        plans['DFT']['execution']['device'] = 'cuda'
        with self.assertRaises(ValueError):
            validate_evaluation_training_plans(plans)
        plans = copy.deepcopy(original)
        del plans['DFT']['original_plan']
        with self.assertRaises(ValueError):
            validate_evaluation_training_plans(plans)

    def test_invalid_original_gpu_evidence_refuses(self):
        _, plans = self.spec()
        plans['DFT']['original_plan']['feasibility']['prior_f0_accounting_complete'] = False
        with self.assertRaises(ValueError):
            validate_evaluation_training_plans(plans)

    def test_changed_seals_and_runtime_still_refuse(self):
        spec, _ = self.spec()
        Path(self.original.fixture.scored['path']).write_text('changed synthetic sealed score')
        with self.assertRaises(ValueError):
            dft_f0.verify_bindings(spec)
        spec, _ = self.spec()
        self.original.fixture.replace(spec, 'evaluation_spec', lambda value: value.update(metric_binding='f'*64))
        with self.assertRaises(ValueError):
            dft_f0.verify_bindings(spec)

    def test_incomplete_or_mixed_cpu_plans_refuse(self):
        _, plans = self.spec()
        plans['DFT']['execution']['partial_checkpoint_reuse'] = True
        with self.assertRaises(ValueError):
            validate_evaluation_training_plans(plans)


if __name__ == '__main__':
    unittest.main()
