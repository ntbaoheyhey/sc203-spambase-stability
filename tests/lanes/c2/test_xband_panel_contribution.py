import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from xband_panel_contribution import contrast_rows, matched_components, weighted_xband
from xband_matched_error import summarize as xband_errors
from xband_matched_blend import blend_from_eq


class XbandPanelContribution(unittest.TestCase):
    def test_absolute_blend_uses_eq_minus_reference_and_requires_all_masked_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sources.csv'
            base = ('scope,arm,reference,metric,source_id,n_variants,value\n'
                    'xband,DEEPAFX_ST_EQ,absolute,pq,a,2,7.5\n'
                    'xband,DEEPAFX_ST_EQ,S,pq,a,2,-.2\n')
            path.write_text(base)
            scores = blend_from_eq(path, ['a'], {'a':2}, ['S'], ('pq',))
            np.testing.assert_allclose(scores, [[[7.7]]])
            with self.assertRaisesRegex(ValueError, 'Missing xband EQ contrast'):
                blend_from_eq(path, ['a'], {'a':2}, ['S','X'], ('pq',))
            path.write_text(base + 'xband,DEEPAFX_ST_EQ,X,pq,a,1,.3\n')
            with self.assertRaisesRegex(ValueError, 'Inconsistent xband support'):
                blend_from_eq(path, ['a'], {'a':2}, ['S','X'], ('pq',))

    def test_error_extrema_and_fidelity_share_draws_across_multiple_crossings(self):
        # A flat matching segment spans both endpoint errors; a later crossing also qualifies.
        def crossings(target, curve):
            hit = target[:, 0] == 1.
            yield 1, np.where(hit, 0., np.nan), np.where(hit, 1., np.nan)
            yield 3, np.where(hit, .5, np.nan), np.where(hit, .5, np.nan)

        data = np.ones((4, 10, 4))
        data[:, :5, 1:3] = 3.
        data[:, :5, 3] = 5.
        data[:, 5:, 3] = [4., 1., 6., 2., 2.]
        data[1, :5, 3] = 7.
        data[3, :5, 0] = 9.
        rows = list(xband_errors(data, np.arange(5) / 4, crossings))
        matched = next(r for r in rows if r['target_w'] == .25 and r['comparison'] == 'matched_pq')
        self.assertEqual((matched['delta_cosine_vs_min_control'], matched['delta_cosine_vs_max_control']), (4., -1.))
        self.assertEqual((matched['supported_draws'], matched['missing_draws']), (2, 1))
        self.assertEqual((matched['both_fidelities_higher_draws'],
                          matched['both_fidelities_higher_and_error_higher_draws']), (2, 1))
        fixed = next(r for r in rows if r['target_w'] == .25 and r['comparison'] == 'same_w')
        self.assertEqual((fixed['delta_cosine_vs_min_control'], fixed['delta_cosine_vs_max_control']), (4., 4.))
        visqol = np.full(data.shape[:2] + (1,), 3.)
        visqol[:, :5] = 4.
        visqol[1, :5] = 2.
        measured = list(xband_errors(np.concatenate((data, visqol), axis=2), np.arange(5) / 4, crossings))
        matched = next(r for r in measured if r['target_w'] == .25 and r['comparison'] == 'matched_pq')
        self.assertEqual((matched['delta_visqol'], matched['all_three_fidelities_higher_draws'],
                          matched['all_three_fidelities_higher_and_error_higher_draws']), (1., 1, 0))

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
