"""Independent DFT thresholds, identical noise, and sealed-input fault tests."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
import torch

from sonic_panel import dft_f0
from sonic_panel.fgd_f0_evaluation import NOISE_RECIPE, paired_conditions


class NoXModel:
    training = False

    def __init__(self, signed_zero=False):
        self.calls = []
        self.signed_zero = signed_zero

    def decoder(self, z):
        return torch.zeros((1, 2, z.shape[-1]*2), device=z.device, dtype=z.dtype)

    def __call__(self, z, *, strength):
        self.calls.append((z.clone(), strength))
        return -self.decoder(z) if self.signed_zero and strength == 0 else self.decoder(z)


class NoiseAndBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.ec = np.zeros((1, 64, 4), np.float32)
        self.x = np.ones((1, 2, 8), np.float32)*.3

    def test_identical_latent_draw_to_original_fgd(self):
        for sample in ('source_1', 'source_2'):
            z, receipt = dft_f0.oracle_latent(self.ec, sample, .2)
            original, _, old = paired_conditions(self.ec, self.x, self.x*.5, sample, .2)
            np.testing.assert_array_equal(z, original)
            for field in ('clean_latent_sha256', 'latent_noise_sha256', 'shared_perturbed_latent_sha256'):
                self.assertEqual(receipt[field], old[field])
        self.assertFalse(np.array_equal(dft_f0.oracle_latent(self.ec, 'a', .2)[0], z))

    def test_no_waveform_or_text_interface_and_exact_off(self):
        model = NoXModel()
        _, receipt = dft_f0.render_latent_only(model, self.ec, 'sample', .1, 'cpu')
        self.assertEqual(receipt['model_inputs'], ['z'])
        self.assertTrue(receipt['w0_bit_exact'])
        self.assertEqual(receipt['metric_calls'], 0)
        self.assertTrue(torch.equal(model.calls[0][0], model.calls[1][0]))
        for kwargs in ({'x': self.x}, {'clean': self.x}, {'prompt': 'fix'}):
            with self.assertRaises(TypeError):
                dft_f0.render_latent_only(model, self.ec, 'sample', .1, 'cpu', **kwargs)

    def test_signed_zero_failure_is_preserved_without_fabricating_sanity(self):
        _, receipt = dft_f0.render_latent_only(NoXModel(True), self.ec, 'sample', .1, 'cpu')
        self.assertFalse(receipt['w0_bit_exact'])
        self.assertNotIn('clean_condition', receipt)

    def test_invalid_sigma_dtype_and_training_mode_refuse(self):
        for value in (True, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError): dft_f0.oracle_latent(self.ec, 'sample', value)
        with self.assertRaises(ValueError): dft_f0.oracle_latent(self.ec.astype('float64'), 'sample', .1)
        model = NoXModel(); model.training = True
        with self.assertRaises(ValueError): dft_f0.render_latent_only(model, self.ec, 'sample', .1, 'cpu')
        self.assertFalse(model.calls)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(role='fgd-dev', sources=64, rows=[dict(id=f'{s}_{v}', source_id=str(s),
            role='fgd-dev', official_split='train', specifics=['volume'], prompt='Volume')
            for s in range(64) for v in range(7)])
        self.digest = 'f'*64
        self.result = dict(status='COMPLETE_DFT_F0_ORACLE_DEV', arm='DFT', role='fgd-dev',
            official_split='train', selection=False, fresh_test_accessed=False, contract=copy.deepcopy(dft_f0.CONTRACT),
            manifest_sha256=self.digest, sources=64, samples=448, rows=[], clean_rows=[])
        self.result.update({field: hashlib.sha256(field.encode()).hexdigest() for field in dft_f0.BINDINGS})
        for source in range(64):
            self.result['clean_rows'].append(dict(source_id=str(source), official_split='train',
                clean_sha256='clean-'+str(source), scores={'Cv': dict(ssim=.6, visqol=4.)},
                reused_sealed_reference=True, new_clean_metric_calls=0))
        for meta in self.manifest['rows']:
            self.result['rows'].append(dict(sample_id=meta['id'], source_id=meta['source_id'],
                role='fgd-dev', official_split='train', attributes=meta['specifics'],
                clean_sha256='clean-'+meta['source_id'], training_target='C', checkpoint_selected_on_dev=False,
                scores={'dft': dict(ssim=.7, visqol=4.)}, render_pairing=dict(sample_id=meta['id'],
                    arm='DFT', model_inputs=['z'], noise_recipe=NOISE_RECIPE, sigma=.2,
                    training_target='C', checkpoint_selected_on_dev=False, w0_bit_exact=True,
                    clean_latent_sha256='a'*64, latent_noise_sha256='b'*64, shared_perturbed_latent_sha256='c'*64)))

    def analyze(self):
        return dft_f0.analyze(self.manifest, [self.result], self.digest)

    def test_planted_pass_opens_dft_only_and_keeps_f0_2_inapplicable(self):
        result = self.analyze()
        self.assertEqual(result['f0_1'], 'PASS')
        self.assertEqual(result['f0_2'], 'NOT_APPLICABLE_NO_X')
        self.assertTrue(result['dft_f1_allowed'])
        self.assertFalse(result['fgd_gate_opened'])
        self.assertFalse(result['main_method_switched'])
        self.assertAlmostEqual(result['paired_delta_vs_cv']['ssim']['mean'], .1)

    def test_locked_point_threshold_and_strict_ci(self):
        self.assertTrue(dft_f0.verdict(dict(mean=.05, ci_low=.001), dict(mean=0.))['dft_f1_allowed'])
        for primary, visqol in ((dict(mean=.049, ci_low=.001), dict(mean=0.)),
                (dict(mean=.05, ci_low=0.), dict(mean=0.)),
                (dict(mean=.05, ci_low=.001), dict(mean=-.001))):
            self.assertFalse(dft_f0.verdict(primary, visqol)['dft_f1_allowed'])

    def test_full_support_and_unique_owners_required(self):
        with self.assertRaises(ValueError):
            dft_f0.analyze(self.manifest, [self.result, self.result], self.digest)
        self.result['rows'].pop(); self.result['samples'] -= 1
        with self.assertRaises(ValueError): self.analyze()

    def test_validation_test_and_selection_refuse(self):
        original = copy.deepcopy(self.manifest)
        for split in ('test', 'validation'):
            self.manifest['rows'][0]['official_split'] = split
            with self.assertRaises(ValueError): self.analyze()
        self.manifest = original
        self.result['rows'][0]['checkpoint_selected_on_dev'] = True
        with self.assertRaises(ValueError): self.analyze()

    def test_leaked_input_wrong_noise_and_missing_digest_refuse(self):
        original = copy.deepcopy(self.result)
        for field, value in (('model_inputs', ['z', 'X']), ('noise_recipe', {}),
                             ('shared_perturbed_latent_sha256', '')):
            self.result = copy.deepcopy(original)
            self.result['rows'][0]['render_pairing'][field] = value
            with self.assertRaises(ValueError): self.analyze()

    def test_new_cv_requests_mixed_sigma_and_nonfinite_scores_refuse(self):
        original = copy.deepcopy(self.result)
        self.result['clean_rows'][0]['new_clean_metric_calls'] = 1
        with self.assertRaises(ValueError): self.analyze()
        self.result = copy.deepcopy(original)
        self.result['rows'][0]['render_pairing']['sigma'] = .3
        with self.assertRaises(ValueError): self.analyze()
        self.result = original
        self.result['rows'][0]['scores']['dft']['visqol'] = float('nan')
        with self.assertRaises(ValueError): self.analyze()

    def test_unbound_file_entry_and_existing_result_refuse(self):
        with self.assertRaisesRegex(ValueError, 'remains gated'): dft_f0.run_gate({})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'sealed.json'; path.write_text('original')
            with self.assertRaisesRegex(ValueError, 'Preserve'):
                dft_f0.run_gate(dict(output=str(path), score_owners=[{}]))
            self.assertEqual(path.read_text(), 'original')


class FileBindingTests(unittest.TestCase):
    def setUp(self):
        sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'v21'), str(Path(__file__).resolve().parent)]
        import test_fgd_f0_bindings as original
        import test_paired_decoder_training as paired
        self.fixture = original.BindingTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.budget = paired.MatchedBudgetTests(); self.budget.setUp()

    def spec(self):
        spec = self.fixture.fixture()
        pin = self.fixture.pin
        plans = self.budget.matched()
        for arm in ('FGD', 'DFT'):
            plans[arm].update(dev_manifest_sha256=spec['manifest']['sha256'],
                sigma_receipt_sha256=spec['sigma_receipt']['sha256'],
                phase_r_analysis_sha256=spec['phase_r_analysis']['sha256'])
        spec.update(arm='DFT', matched_plans=pin('matched-plans.json', plans))
        config = dict(arm='DFT', phase_r_analysis=spec['phase_r_analysis'], sigma_receipt=spec['sigma_receipt'],
            dev_manifest=spec['manifest'], matched_plans=spec['matched_plans'], training=plans['DFT']['training'])
        spec['training_config'] = pin('dft-config.json', config)
        self.fixture.replace(spec, 'training_result', lambda value: value.update(arm='DFT', fixed_steps_complete=True, steps=100))
        self.fixture.replace(spec, 'checkpoint_receipt', lambda value: value.update(arm='DFT', step=100,
            config_sha256=spec['training_config']['sha256'], matched_plans_sha256=spec['matched_plans']['sha256']))
        self.fixture.replace(spec, 'evaluation_spec', lambda value: value.update(arm='DFT', contract=dft_f0.CONTRACT,
            matched_plans_sha256=spec['matched_plans']['sha256'], training_result_sha256=spec['training_result']['sha256']))
        return spec

    def test_valid_final_training_and_original_cv(self):
        result = dft_f0.verify_bindings(self.spec())
        self.assertEqual(len(result['clean_rows']), 1)
        self.assertTrue(result['clean_rows'][0]['reused_sealed_reference'])

    def test_other_arm_and_incomplete_final_steps_refuse(self):
        for mutation in (dict(arm='FGD'), dict(steps=99), dict(fixed_steps_complete=False)):
            spec = self.spec()
            self.fixture.replace(spec, 'training_result', lambda value: value.update(mutation))
            with self.assertRaises(ValueError): dft_f0.verify_bindings(spec)

    def test_changed_original_metric_and_missing_seal_refuse(self):
        spec = self.spec()
        Path(self.fixture.scored['path']).write_text('corrupted synthetic score')
        with self.assertRaises(ValueError): dft_f0.verify_bindings(spec)
        spec = self.spec(); owner = spec['baseline_owners'][0]
        collection = json.loads(Path(owner['collection']['path']).read_text())
        collection['files'] = [p for p in collection['files'] if p != self.fixture.seal]
        owner['collection'] = self.fixture.pin('missing-seal.json', collection)
        with self.assertRaises(ValueError): dft_f0.verify_bindings(spec)

    def test_closed_causal_gate_refuses_before_baseline_access(self):
        spec = self.spec()
        self.fixture.replace(spec, 'phase_r_analysis', lambda value: value.update(decision_branch='GENERATION'))
        spec['baseline_owners'] = [{'unavailable': True}]
        with self.assertRaisesRegex(ValueError, 'scientific branch'): dft_f0.verify_bindings(spec)

    def test_changed_runtime_noise_and_partial_source_refuse(self):
        for mutation in (dict(metric_binding='f'*64), dict(noise_recipe={}), dict(selection=True)):
            spec = self.spec()
            self.fixture.replace(spec, 'evaluation_spec', lambda value: value.update(mutation))
            with self.assertRaises(ValueError): dft_f0.verify_bindings(spec)
        spec = self.spec(); spec['rows'] = spec['rows'][:-1]
        with self.assertRaises(ValueError): dft_f0.verify_bindings(spec)


if __name__ == '__main__':
    unittest.main()
