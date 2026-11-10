"""Synthetic checks; no real latent or score access."""
import copy
from pathlib import Path
import tempfile
import unittest

import numpy as np
from sonic_panel.fgd_calibration import calibrate_sigma, main, sha


class CalibrationContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.shape = (1, 2, 3)
        self.expected, self.pairs = [], []
        for source, offset in [('100', 1.), ('200', 3.)]:
            ec = root/(source+'-ec.npy')
            z = root/(source+'-z.npy')
            np.save(ec, np.zeros(self.shape, np.float32))
            np.save(z, np.full(self.shape, offset, np.float32))
            for variant in range(1, 8):
                sample = source+'_deg'+str(variant)
                self.expected.append(dict(id=sample, source_id=source, official_split='train'))
                self.pairs.append(dict(source_id=source, sample_id=sample, row='R7', official_split='train',
                    EC=dict(path=str(ec), sha256=sha(ec)), Z=dict(path=str(z), sha256=sha(z)),
                    audited_l2=float(offset*np.sqrt(6))))

    def result(self, pairs=None, expected=None):
        return calibrate_sigma(self.pairs if pairs is None else pairs,
                               self.expected if expected is None else expected, self.shape)

    def test_energy_matching_uses_rms_not_mean_distance(self):
        result = self.result()
        self.assertAlmostEqual(result['sigma'], np.sqrt(5))
        self.assertEqual((result['sources'], result['samples']), (2, 14))
        self.assertEqual(result['sigma'], self.result(list(reversed(self.pairs)))['sigma'])

    def test_missing_duplicate_or_wrong_source_rejected(self):
        for pairs in [self.pairs[:-1], self.pairs+[self.pairs[0]]]:
            with self.assertRaises(ValueError):
                self.result(pairs)
        pairs = copy.deepcopy(self.pairs)
        pairs[0]['source_id'] = '200'
        with self.assertRaises(ValueError):
            self.result(pairs)

    def test_official_test_or_wrong_intervention_rejected(self):
        expected = copy.deepcopy(self.expected)
        expected[0]['official_split'] = 'test'
        with self.assertRaises(ValueError):
            self.result(expected=expected)
        pairs = copy.deepcopy(self.pairs)
        pairs[0]['row'] = 'R3'
        with self.assertRaises(ValueError):
            self.result(pairs)

    def test_changed_hash_and_shape_rejected(self):
        pin = self.pairs[0]['Z']
        np.save(pin['path'], np.zeros((1, 3, 3), np.float32))
        with self.assertRaises(ValueError):
            self.result()
        pin['sha256'] = sha(pin['path'])
        with self.assertRaises(ValueError):
            self.result()

    def test_nonfinite_or_changed_audited_l2_rejected(self):
        pairs = copy.deepcopy(self.pairs)
        pairs[0]['audited_l2'] += 1
        with self.assertRaises(ValueError):
            self.result(pairs)
        pin = self.pairs[0]['Z']
        np.save(pin['path'], np.full(self.shape, np.nan, np.float32))
        pin['sha256'] = sha(pin['path'])
        with self.assertRaises(ValueError):
            self.result()

    def test_launch_refuses_missing_scientific_bindings(self):
        with self.assertRaisesRegex(RuntimeError, 'Calibration remains gated'):
            main({})


if __name__ == '__main__':
    unittest.main(verbosity=2)
