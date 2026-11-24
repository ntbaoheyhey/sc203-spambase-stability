"""Synthetic boundary tests: complete train clusters and clean-free fixed fitting."""
import copy
import unittest
from train_dev_baseline_score_worker import FIXED_M1, render_baselines, validate_generated


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(id='synthetic_deg'+str(i), source_id='synthetic', official_split='train', role='fgd-dev') for i in range(1, 8)]
        self.result = dict(status='COMPLETE_FIXED_BASELINE_GENERATION', manifest_sha256='manifest',
            metric_calls=0, training_steps=0, official_split='train', fresh_test_accessed=False,
            input_result_sha256='input', samples=7, sources=1,
            rows=[dict(row, manifest_sha256='manifest', metric_calls=0, training_steps=0,
                input_result_sha256='input', hashes={k:'synthetic-pin' for k in ['V.wav', 'S.wav', 'EX.npy', 'EX-float32.npy', 'Zhat.npy', 'Zhat-float32.npy']}) for row in self.rows])

    def check(self):
        return validate_generated(self.rows, self.result, 'manifest')

    def test_complete_train_source(self):
        self.assertEqual(set(self.check()), {r['id'] for r in self.rows})

    def test_official_test_is_rejected(self):
        self.rows[0]['official_split'] = 'test'
        with self.assertRaises(AssertionError): self.check()

    def test_generation_from_different_audio_is_rejected(self):
        self.result['rows'][0]['input_result_sha256'] = 'different-original'
        with self.assertRaises(AssertionError): self.check()

    def test_partial_source_is_rejected(self):
        self.rows.pop()
        with self.assertRaises(AssertionError): self.check()

    def test_duplicate_generation_owner_is_rejected(self):
        self.result['rows'].append(copy.deepcopy(self.result['rows'][0]))
        self.result['samples'] += 1
        with self.assertRaises(AssertionError): self.check()

    def test_metrics_already_computed_are_rejected(self):
        self.result['metric_calls'] = 1
        with self.assertRaises(AssertionError): self.check()

    def test_no_clean_argument_crosses_fit_interface(self):
        x, v, s = object(), object(), object()
        calls = []
        def fit(a, b, c, labels, **config):
            self.assertIs(a, x); self.assertIs(b, v); self.assertIs(c, s)
            self.assertEqual(labels, ['volume']); self.assertEqual(config, FIXED_M1)
            calls.append('fit')
            return 'M1-output', {'clean_accessed':False}
        def transfer(a, b, c, variant):
            self.assertIs(a, x); self.assertIs(b, v); self.assertIs(c, s)
            self.assertEqual(variant, 'B1-0'); calls.append('transfer')
            return 'B1-output', {'variant':variant}
        output, records = render_baselines(x, v, s, ['volume'], FIXED_M1, fit, transfer)
        self.assertEqual(calls, ['fit','transfer'])
        self.assertEqual(output, {'M1':'M1-output','B1-0':'B1-output'})
        self.assertFalse(records['M1']['clean_accessed'])

    def test_unregistered_config_never_reaches_fitter(self):
        def forbidden(*a, **k):
            self.fail('Unregistered fit was reached')
        with self.assertRaises(AssertionError):
            render_baselines(None, None, None, ['volume'], dict(FIXED_M1, steps=60), forbidden, forbidden)


if __name__ == '__main__':
    unittest.main(verbosity=2)
