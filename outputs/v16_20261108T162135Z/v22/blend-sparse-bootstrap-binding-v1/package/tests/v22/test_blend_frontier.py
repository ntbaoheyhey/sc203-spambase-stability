"""Synthetic copy-X comparisons: nonmonotone grids and source dependence."""
import copy
import unittest

import numpy as np

from sonic_panel.blend_frontier import (
    blend_interior, bootstrap_report, complete_source_arrays, matched_envelope, metric_vector,
)


def grid():
    return np.column_stack([np.linspace(0, 1, 11), np.linspace(8, 6, 11),
                            np.linspace(1, 3, 11), np.linspace(4.5, 3.5, 11)])


class WaveformTests(unittest.TestCase):
    def test_fixed_stereo_mix_has_no_target_or_gain_adjustment(self):
        x = np.array([[.5, -.5], [-.25, .25]], np.float64)
        s = -x
        before = (x.copy(), s.copy())
        np.testing.assert_allclose(blend_interior(x, s, 2), -.6*x, rtol=0, atol=1e-15)
        np.testing.assert_array_equal(x, before[0])
        np.testing.assert_array_equal(s, before[1])

    def test_endpoints_invalid_weights_and_non_pcm_inputs_refuse(self):
        x = np.zeros((4, 2), np.float64)
        for index in (0, 10, -1, 11, .2, True):
            with self.assertRaises(ValueError): blend_interior(x, x, index)
        for bad in (x.astype(np.float32), np.zeros((4, 1)), np.full_like(x, np.nan),
                    np.full_like(x, 1.0), np.full_like(x, -1.1)):
            with self.assertRaises(ValueError): blend_interior(bad, x, 5)


class EnvelopeTests(unittest.TestCase):
    def test_linear_bracket_and_correct_kl_direction(self):
        result = matched_envelope(grid(), [.35, 8, 1, 4.5])
        self.assertEqual(len(result['brackets']), 1)
        self.assertEqual(result['brackets'][0]['alpha_low'], .3)
        self.assertAlmostEqual(result['quality_advantage']['pq'], .7)
        self.assertAlmostEqual(result['quality_advantage']['kl_x1000'], .7)
        self.assertAlmostEqual(result['quality_advantage']['visqol'], .35)
        self.assertTrue(result['strictly_above_sampled_interpolated_envelope'])
        self.assertFalse(result['extrapolated'])

    def test_nonmonotone_curve_retains_all_adjacent_brackets(self):
        curve = np.column_stack([np.arange(11) % 2, np.arange(11),
                                 10-np.arange(11), np.full(11, 4.)])
        result = matched_envelope(curve, [.5, 10, .4, 4.1])
        self.assertEqual(len(result['brackets']), 10)
        self.assertEqual([b['alpha_low'] for b in result['brackets']], [i/10 for i in range(10)])
        self.assertEqual(result['envelope'], {'pq':9.5, 'kl_x1000':.5, 'visqol':4.})
        self.assertTrue(result['strictly_above_sampled_interpolated_envelope'])

    def test_vertical_segment_keeps_both_extreme_endpoints(self):
        curve = grid(); curve[:, 0] = .5
        result = matched_envelope(curve, [.5, 8, 1, 4.5])
        self.assertEqual(len(result['brackets']), 20)
        self.assertEqual(result['envelope'], {'pq':8., 'kl_x1000':1., 'visqol':4.5})
        self.assertFalse(result['strictly_above_sampled_interpolated_envelope'])

    def test_coordinate_envelope_is_not_claimed_as_attainable_waveform(self):
        curve = grid(); curve[:, 0] = .5
        curve[:, 1] = np.linspace(8, 6, 11)
        curve[:, 3] = np.linspace(3, 5, 11)
        result = matched_envelope(curve, [.5, 7.5, .5, 4.5])
        self.assertFalse(result['coordinate_envelope_is_single_waveform'])
        self.assertEqual(result['envelope']['pq'], 8.)
        self.assertEqual(result['envelope']['visqol'], 5.)
        self.assertFalse(result['strictly_above_sampled_interpolated_envelope'])

    def test_outside_range_stays_missing_with_actual_grid_comparison(self):
        result = matched_envelope(grid(), [1.1, 10, .1, 5.])
        self.assertEqual(result['status'], 'OUTSIDE_MEASURED_RANGE')
        self.assertIsNone(result['quality_advantage'])
        self.assertIsNone(result['strictly_above_sampled_interpolated_envelope'])
        self.assertEqual(len(result['actual_grid_dominance']['arm_dominates_alphas']), 11)

    def test_exact_equality_does_not_become_strict_superiority(self):
        curve = grid()
        result = matched_envelope(curve, curve[5])
        self.assertFalse(result['strictly_above_sampled_interpolated_envelope'])
        self.assertTrue(all(abs(v) < 1e-14 for v in result['quality_advantage'].values()))
        self.assertFalse(any(b['arm_strictly_better_all_quality'] for b in result['brackets']))

    def test_nonfinite_and_missing_grid_are_rejected(self):
        curve = grid()
        for bad in (curve[:10], np.full_like(curve, np.nan)):
            with self.assertRaises(ValueError): matched_envelope(bad, curve[5])
        arm = curve[5].copy(); arm[2] = np.nan
        with self.assertRaises(ValueError): matched_envelope(curve, arm)

    def test_signed_upstream_kl_is_preserved_without_clamping(self):
        value = -0.00010283361189067364
        score = dict(ssim=.5, pq=8., kl_x1000=value, visqol=4.1)
        self.assertEqual(metric_vector(score)[2], value)
        curve = grid(); curve[:, 2] = value
        arm = curve[5].copy(); arm[2] = value*2
        result = matched_envelope(curve, arm)
        self.assertEqual(result['envelope']['kl_x1000'], value)
        self.assertEqual(result['quality_advantage']['kl_x1000'], -value)


class CompleteSupportTests(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(role='fgd-dev', sources=64, rows=[])
        self.frontier, self.arms = [], []
        for source in range(64):
            for variant in range(7):
                meta = dict(id=f'{source:03d}_deg{variant}', source_id=f'{source:03d}',
                            official_split='train', role='fgd-dev')
                self.manifest['rows'].append(meta)
                ident = dict(sample_id=meta['id'], source_id=meta['source_id'],
                             official_split='train', role='fgd-dev')
                scores = {str(i):dict(ssim=i/10, pq=8+source/100+variant/100,
                    kl_x1000=1+i/10, visqol=4.) for i in range(11)}
                self.frontier.append(dict(ident, scores=scores))
                self.arms.append(dict(ident,scores=dict(ssim=.5,pq=9.,kl_x1000=.9,visqol=4.1)))

    def test_equal_variant_then_equal_source_with_complete_support(self):
        sources, curve, arms = complete_source_arrays(self.manifest, self.frontier, {'candidate':self.arms})
        self.assertEqual(len(sources), 64)
        self.assertEqual(curve.shape, (64,11,4))
        self.assertEqual(arms['candidate'].shape, (64,4))
        self.assertAlmostEqual(curve[0,0,1], 8.03)
        self.assertAlmostEqual(curve[1,0,1], 8.04)

    def test_missing_duplicate_and_mixed_split_support_refuse(self):
        for rows in (self.frontier[:-1], self.frontier+[self.frontier[0]]):
            with self.assertRaises(ValueError): complete_source_arrays(self.manifest,rows,{'arm':self.arms})
        self.frontier[0]['official_split'] = 'test'
        with self.assertRaises(ValueError): complete_source_arrays(self.manifest,self.frontier,{'arm':self.arms})

    def test_all_alpha_points_and_finite_metric_values_required(self):
        self.frontier[0]['scores'].pop('5')
        with self.assertRaises(ValueError): complete_source_arrays(self.manifest,self.frontier,{'arm':self.arms})
        self.frontier[0]['scores']['5'] = dict(ssim=.5,pq=8.,kl_x1000=1.,visqol=float('nan'))
        with self.assertRaises(ValueError): complete_source_arrays(self.manifest,self.frontier,{'arm':self.arms})

    def test_full_manifest_and_same_role_are_required(self):
        self.manifest['rows'][0]['official_split'] = 'validation'
        with self.assertRaises(ValueError): complete_source_arrays(self.manifest,self.frontier,{'arm':self.arms})
        self.manifest['rows'][0]['official_split'] = 'train'
        self.arms[0]['role'] = 'fgd-select'
        with self.assertRaises(ValueError): complete_source_arrays(self.manifest,self.frontier,{'arm':self.arms})


class BootstrapTests(unittest.TestCase):
    def test_paired_source_variation_cancels_and_all_arms_share_draws(self):
        offsets = np.arange(4) / 10
        curves = np.stack([grid()+[0, offset, offset, offset] for offset in offsets])
        arms = np.stack([np.array([.35,8.,1.,4.5])+[0,offset,offset,offset] for offset in offsets])
        report = bootstrap_report(curves, {'A':arms,'B':arms.copy()},resamples=50,seed=12)
        self.assertEqual(report['arms']['A'], report['arms']['B'])
        self.assertTrue(report['arms']['A']['all_draws_bracketed'])
        for interval in report['arms']['A']['advantage_intervals'].values():
            self.assertAlmostEqual(interval['ci_low'], interval['ci_high'], places=12)
        self.assertFalse(report['new_gate'])
        self.assertFalse(report['selection'])

    def test_unbracketed_draws_remain_explicit_not_imputed(self):
        curves = np.stack([grid(), grid()+[2,0,0,0]])
        arms = np.array([[1.5,9,1,5],[1.5,9,1,5]],np.float64)
        report = bootstrap_report(curves,{'A':arms},resamples=100,seed=3)['arms']['A']
        self.assertEqual(report['point']['status'],'MATCHED_SAMPLED_INTERPOLATED_ENVELOPE')
        self.assertGreater(report['out_of_range_draws'],0)
        self.assertLess(report['out_of_range_draws'],100)
        self.assertFalse(report['all_draws_bracketed'])
        self.assertFalse(report['missing_draws_imputed'])
        interval = report['advantage_intervals']['pq']
        self.assertEqual(interval['valid_draws']+interval['missing_draws'],100)
        self.assertEqual(interval['interpretation'],'DESCRIPTIVE_CONDITIONAL_ON_BRACKETING')

    def test_no_bracketing_draws_produce_no_confidence_interval(self):
        curves = np.stack([grid(),grid()])
        arms = np.array([[2,9,1,5],[2,9,1,5]],np.float64)
        result = bootstrap_report(curves,{'A':arms},resamples=10)['arms']['A']
        self.assertEqual(result['out_of_range_draws'],10)
        self.assertIsNone(result['advantage_intervals']['pq']['ci_low'])


if __name__ == '__main__':
    unittest.main()
