import copy
import unittest

from paired_cpu_f0_entry_v22 import checked_cpu_overlay
from test_cpu_f0_budget_v22 import fixture


def specs():
    cpu = fixture()
    originals = {arm: copy.deepcopy(plan['original_plan']) for arm, plan in cpu.items()}
    original = dict(arm='FGD', training=originals['FGD']['training'],
                    execution=originals['FGD']['execution'], execution_feasibility={'sha256': 'a'},
                    matched_plans={'sha256': 'b'}, runtime_bootstrap={'sha256': 'c'},
                    source_hashes={'model.py': 'original', 'loss.py': 'loss'}, status='original',
                    train_cache={'sha256': 'cache'}, train_manifest={'sha256': 'train'},
                    sigma_receipt={'sha256': 'sigma'}, phase_r_analysis={'sha256': 'gate'},
                    vae_weights={'sha256': 'weights'})
    candidate = copy.deepcopy(original)
    candidate.update(training=cpu['FGD']['training'], execution=cpu['FGD']['execution'],
                     execution_feasibility={'sha256': 'new'}, matched_plans={'sha256': 'cpu'},
                     runtime_bootstrap=None, status='cpu')
    candidate['source_hashes']['cpu.py'] = 'cpu'
    return original, candidate, originals, cpu


class CPUOverlay(unittest.TestCase):
    def test_original_bytes_and_numerics_retained(self):
        original, candidate, originals, cpu = specs()
        saved = copy.deepcopy(original)
        result = checked_cpu_overlay(original, candidate, originals, cpu)
        self.assertEqual(result, candidate)
        self.assertEqual(original, saved)
        self.assertIsNot(result, candidate)

    def test_original_data_gate_sigma_and_model_changes_rejected(self):
        for key in ('train_cache', 'train_manifest', 'sigma_receipt', 'phase_r_analysis', 'vae_weights'):
            with self.subTest(key=key):
                args = specs()
                args[1][key] = {'sha256': 'changed'}
                with self.assertRaises(ValueError):
                    checked_cpu_overlay(*args)

    def test_original_source_changes_or_removal_rejected(self):
        for removal in (False, True):
            args = specs()
            if removal:
                del args[1]['source_hashes']['loss.py']
            else:
                args[1]['source_hashes']['loss.py'] = 'changed'
            with self.assertRaises(ValueError):
                checked_cpu_overlay(*args)

    def test_original_plan_cannot_be_rewritten(self):
        args = specs()
        args[3]['FGD']['original_plan']['training']['max_steps'] = 76
        with self.assertRaises(ValueError):
            checked_cpu_overlay(*args)

    def test_unbound_training_or_execution_rejected(self):
        for key in ('training', 'execution'):
            args = specs()
            args[1][key] = {}
            with self.assertRaises(ValueError):
                checked_cpu_overlay(*args)

    def test_unrecognized_fields_rejected(self):
        args = specs()
        args[1]['target_override'] = 'X'
        with self.assertRaises(ValueError):
            checked_cpu_overlay(*args)


if __name__ == '__main__':
    unittest.main()
