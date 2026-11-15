"""Run on Kaggle, never as a local scientific test."""
import copy
import unittest
import numpy as np
from a_chunk_stats import interval, validate_rows
from method_v25i_stats import fad, reference_fad


class ChunkStatisticsTests(unittest.TestCase):
    def setUp(self):
        self.ids = [str(i) for i in range(64)]
        self.matrix = {'configs': [dict(id='O'+str(i), params={'seed': i}) for i in range(62)]}
        score = dict(ssim=.5, kl_x1000=1., pq=7., visqol={'value': 4.}, clap=[0.] * 512)
        self.rows = [dict(config_id='O0', source_id=sid, official_split='train', params={'seed': 0},
            metric_binding='fixed', common_frames=1320960, trim_frames=2040,
            scores=copy.deepcopy(score), clean=copy.deepcopy(score), input=copy.deepcopy(score)) for sid in self.ids]

    def test_complete_and_partial_coverage(self):
        complete, missing = validate_rows(self.rows, self.matrix, self.ids, 'fixed')
        self.assertEqual(list(complete), ['O0']); self.assertEqual(missing, {})
        with self.assertRaises(AssertionError):
            validate_rows(self.rows[:-1], self.matrix, self.ids, 'fixed')

    def test_duplicate_source_rejected(self):
        with self.assertRaises(AssertionError):
            validate_rows(self.rows + self.rows[:1], self.matrix, self.ids, 'fixed')

    def test_provenance_rejected(self):
        for key, value in [('official_split', 'test'), ('params', {'seed': 2}),
                           ('metric_binding', 'other'), ('common_frames', 1323000), ('source_id', 'unknown')]:
            rows = copy.deepcopy(self.rows); rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                validate_rows(rows, self.matrix, self.ids, 'fixed')

    def test_nonfinite_rejected(self):
        self.rows[0]['scores']['pq'] = float('nan')
        with self.assertRaises(AssertionError):
            validate_rows(self.rows, self.matrix, self.ids, 'fixed')

    def test_paired_constant_interval(self):
        ix = np.random.default_rng(1).integers(64, size=(10000, 64))
        for shift in [0., 1., -1.]:
            self.assertEqual(interval(np.full(64, shift), ix), dict(mean=shift, ci95=[shift, shift]))

    def test_actual_dimension_fad_parity(self):
        rng = np.random.default_rng(4)
        for n, d in [(8, 12), (64, 512)]:
            a = rng.normal(0, .01, (n, d)); b = rng.normal(0, .01, (n, d))
            self.assertLess(abs(fad(a, b) - reference_fad(a, b)), 1e-6)


if __name__ == '__main__':
    unittest.main()
