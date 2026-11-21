import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from xband_panel_contribution import contrast_rows, matched_components, weighted_xband


class XbandPanelContribution(unittest.TestCase):
    def test_original_source_denominators_and_outside_sources(self):
        matrix = np.ones((3, 1, 1))
        values = np.array([10., 3., 100.]).reshape(3, 1, 1)
        band, weights = weighted_xband(['a', 'b', 'c'], {'a': 4, 'b': 2, 'c': 7}, matrix,
                                       ['b', 'a', 'outside'], {'a': 2, 'b': 1, 'outside': 1}, values)
        np.testing.assert_equal(weights, [.5, .5, 0.])
        np.testing.assert_equal(band[:, 0, 0], [1.5, 5., 0.])

    def test_same_global_optimum_for_both_parts_of_each_metric(self):
        # First draw has a plateau and a later isolated crossing. Second draw has no solution.
        def crossings(target, curve):
            yield 1, np.array([0., np.nan]), np.array([1., np.nan])
            yield 3, np.array([1., np.nan]), np.array([1., np.nan])

        target = np.zeros((2, 3, 2))
        target[:, 1:] = [[10., 4.], [8., 4.]]
        curve = np.zeros((2, 5, 3, 2))
        curve[:, 1, 1:] = [[8., 1.], [2., 1.]]
        curve[:, 2, 1:] = [[7., 6.], [6., 3.]]
        curve[:, 4, 1:] = [[8., 7.], [5., 0.]]
        gaps, chosen = matched_components(target, curve, np.arange(5) / 4, crossings)
        np.testing.assert_equal(chosen[0], [.25, .5])
        np.testing.assert_equal(gaps[0], [[2., 3.], [2., 1.]])
        self.assertTrue(np.isnan(gaps[1]).all())
        # A supported and an unsupported bootstrap draw follow the observed point.
        indices = [0, 1, 0]
        mel, snr = contrast_rows(gaps[indices], chosen[indices], ('mel', 'snr'), {})
        self.assertEqual((mel['remaining_contribution'], snr['remaining_contribution']), (-1., 1.))
        self.assertEqual((mel['remaining_minus_xband'], snr['remaining_minus_xband']), (-4., 0.))
        self.assertEqual((mel['supported_draws'], mel['missing_draws'], mel['ci_basis']), (1, 1, 'supported_draws'))
        self.assertEqual((mel['remaining_contribution_lo'], mel['remaining_contribution_hi']), (-1., -1.))


if __name__ == '__main__':
    unittest.main()
