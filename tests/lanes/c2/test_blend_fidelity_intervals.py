import json
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from blend_fidelity_intervals import read_means, strict_intervals
from blend_extension_matched_pq import completed_sources, mean_crossings
from blend_grid_v34 import blend_grid, grid_columns, score_rows
from compare_pq_controls_v34 import compare_controls, ordered_bootstrap_batches, support_counts
from compare_condition_pq_v34 import focus_curve, joint_rows


class BlendCoordinates(unittest.TestCase):
    @staticmethod
    def load_request(arms, weights=None):
        request = dict(split='DEV_FIT', gate_eligible=False, candidate_arms=[*arms, 'M1', 'POST'])
        if weights is not None:
            request['blend_alpha'] = weights
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'request.json'
            path.write_text(json.dumps(request))
            return blend_grid(path)

    def test_legacy_request_and_default_use_the_same_tenths(self):
        arms = ['S', *[f'BLEND_{i:02d}' for i in range(1, 10)], 'X']
        for labels, alpha in (blend_grid(), self.load_request(arms[::-1])):
            self.assertEqual(labels, arms)
            np.testing.assert_array_equal(alpha, np.arange(11) / 10)
            self.assertEqual(grid_columns(labels, alpha), {})

    def test_refined_order_plateau_and_distinct_crossings(self):
        weights = {'X': 1, **{f'BLEND_{i:02d}': i / 10 for i in range(9, 0, -1)}, 'S': 0,
                   **{f'BLEND_A{i:03d}': i / 100 for i in (45, 35, 25, 15, 5)}}
        arms, alpha = self.load_request(weights, weights)
        self.assertEqual(arms[:5], ['S', 'BLEND_A005', 'BLEND_01', 'BLEND_A015', 'BLEND_02'])
        np.testing.assert_array_equal(alpha, [0, .05, .1, .15, .2, .25, .3, .35, .4, .45,
                                              .5, .6, .7, .8, .9, 1])
        self.assertEqual(json.loads(grid_columns(arms, alpha)['blend_arm_alpha']), weights)
        # A sloping segment, a whole flat segment and a later crossing use different widths.
        pq = [0, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 2, 2]
        np.testing.assert_allclose(mean_crossings(alpha, pq, 1),
                                   [[.025, .025], [.1, .15], [.65, .65]])
        self.assertEqual(mean_crossings(alpha, pq, 3), [])
        gaps = np.stack((.32 - alpha, np.ones(len(alpha))), axis=1)
        region, prefix, _ = strict_intervals(alpha, gaps[None])
        self.assertAlmostEqual(region[0]['alpha_end'], .32)
        self.assertAlmostEqual(prefix[0], .32)

    def test_incomplete_or_ambiguous_mapping_fails(self):
        arms = ['S', 'BLEND_A005', 'X']
        for weights in (None, {'S': 0, 'X': 1}, {'S': 0, 'BLEND_A005': 0, 'X': 1},
                        {'S': 0, 'BLEND_A005': float('nan'), 'X': 1}, {'S': .1, 'BLEND_A005': .2, 'X': 1}):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                self.load_request(arms, weights)

    def test_new_scored_arm_cannot_be_silently_dropped(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'scores.csv'
            path.write_text('arm,value\nM1,1\nBLEND_A005,2\n')
            with self.assertRaisesRegex(ValueError, 'BLEND_A005'):
                list(score_rows(path, blend_grid()[0]))

    def test_two_controls_require_a_common_draw_and_keep_the_stronger_fidelity_per_metric(self):
        missing = [np.nan, np.nan]
        blend = np.array([[.03, .30], [.10, .20], missing, [.16, .4], missing, [-.1, .1]])
        iads = np.array([[.04, .20], [.05, .10], [.02, .3], missing, missing, [.1, .5]])
        mel, snr = compare_controls(blend, iads, ['mel_ssim', 'mmsnr'])
        self.assertEqual((mel['smaller_gap'], snr['smaller_gap']), (.03, .20))
        self.assertEqual([mel[key] for key in ('draws', 'both_supported', 'blend_only', 'iads_only',
                                               'neither', 'both_fidelities_positive')], [5, 2, 1, 1, 1, 1])
        self.assertIsNone(mel['lo'])
        self.assertAlmostEqual(mel['conditional_lo'], np.quantile([.05, -.1], .025))
        self.assertAlmostEqual(snr['conditional_hi'], .1)

    def test_crossings_from_current_scorer_preserve_distinct_neighbouring_roots(self):
        def fractions(target, curve):
            for j, (left, right) in enumerate(zip(curve[0, :-1, 0], curve[0, 1:, 0])):
                if left != right:
                    f = (target[0, 0] - left) / (right - left)
                    v = np.array([f if 0 <= f <= 1 else np.nan])
                    yield j, v, v
                else:
                    hit = left == target[0, 0]
                    yield j, np.array([0. if hit else np.nan]), np.array([1. if hit else np.nan])
        grid = [0., .5, 1.]
        self.assertEqual(mean_crossings(grid, [7., 7., 7.], np.nextafter(7., np.inf), crossing_fractions=fractions), [])
        hits = mean_crossings(grid, [0., 1. + 1e-13, 0.], 1., crossing_fractions=fractions)
        self.assertEqual(len(hits), 2)
        self.assertLess(hits[0][1], hits[1][0])
        self.assertLess(hits[1][0] - hits[0][1], 1e-12)
        self.assertEqual(mean_crossings(grid, [1., 1., 1.], 1., crossing_fractions=fractions), [[0., 1.]])

    def test_exact_batches_include_every_order_at_bounded_size(self):
        for n in (1, 3, 4):
            batches = list(ordered_bootstrap_batches(n, batch_size=5))
            self.assertLessEqual(max(map(len, batches)), 5)
            self.assertEqual(list(map(tuple, np.concatenate(batches))), list(product(range(n), repeat=n)))
        with self.assertRaisesRegex(ValueError, 'exact-enumeration'):
            next(ordered_bootstrap_batches(17))

    def test_equal_waveforms_give_no_strict_joint_gain(self):
        rows = compare_controls(np.ones((3, 2)), np.zeros((3, 2)), ['mel_ssim', 'mmsnr'])
        for row in rows:
            self.assertEqual((row['lo'], row['hi'], row['both_fidelities_positive']), (0., 0., 0))

    def test_joint_conditioning_keeps_arm_order_and_distinguishes_missing_draws(self):
        # Each control has a constant PQ curve within a draw.
        def flat_gap(target, curve):
            hit = target[:, 0] == curve[:, 0, 0]
            return np.where(hit[:, None], target[:, 1:] - curve[:, 0, 1:], np.nan)

        module = SimpleNamespace(METRICS=('pq', 'mel_ssim', 'mmsnr'), matched_fidelity=flat_gap)
        means = np.zeros((5, 17, 3))
        means[:, :5, 1:] = (1., 1.)
        means[:, 5:10, 1:] = (.75, .25)  # IAD-S
        means[:, 10:15, 1:] = (.5, .875)   # Shuffle
        means[[2, 4], 10:15, 0] = 1.
        means[[3, 4], 5:10, 0] = 1.
        means[1, 15:, 0] = (1., 2.)  # Both conditioning controls match, but blend needs an interior crossing.
        counts = {'a': 7, 'b': 7}
        with patch.dict(sys.modules, {'matched_power_v34': module}):
            mel, snr = joint_rows('DEV_FIT32', counts, means, 1)[:2]
            point = joint_rows('FOCUS_union', counts, means[:1], 1)[0]
        self.assertEqual((mel['e3_minus_iads'], mel['e3_minus_shuffle'], mel['smaller_gap']), (.25, .5, .25))
        self.assertEqual((snr['e3_minus_iads'], snr['e3_minus_shuffle'], snr['smaller_gap']), (.75, .125, .125))
        self.assertEqual([mel[k] for k in ('both_supported', 'iads_only', 'shuffle_only', 'neither')], [1] * 4)
        self.assertEqual((mel['lo'], mel['conditional_lo']), (None, .25))
        self.assertEqual((mel['three_support_lower'], mel['three_support_upper']), (0, 1))
        self.assertEqual((point['basis'], point['draws'], point['seed']), ('panel_mean_only', 0, None))
        self.assertEqual((point['three_point_status'], point['three_support_lower']), ('GUARANTEED', None))
        self.assertIsNone(point['both_supported'])
        self.assertEqual(point['smaller_gap'], .25)

    def test_endpoint_support_bounds_for_every_possible_interior(self):
        iads = np.array([True, True, True, False, False])
        ends = np.array([True, True, False, True, False])
        counts = support_counts(iads, ends)
        self.assertEqual((counts['count_only_lower'], counts['joint_lower'], counts['joint_upper']), (1, 2, 3))
        self.assertEqual((counts['missing_lower'], counts['missing_upper']), (2, 3))
        for mask in range(1 << len(ends)):
            extra = np.array([bool(mask & (1 << i)) for i in range(len(ends))])
            hits = int((iads & (ends | extra)).sum())
            self.assertLessEqual(counts['joint_lower'], hits)
            self.assertLessEqual(hits, counts['joint_upper'])

    def test_focus_fidelity_bootstraps_whole_sources_and_keeps_legacy_means_point_only(self):
        members = {k: {'source_id': sid} for k, sid in [('a1', 'a'), ('a2', 'a'), ('b1', 'b')]}
        matrix = np.array([[[.2, 1.]], [[.8, 3.]]])
        def draws(n):
            self.assertEqual(n, 2)
            return np.array([[0, 0], [1, 1]])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'focus_scores.csv').write_text(
                'stratum,label,reference,arm,metric,n,eligible_pairs,mean\n'
                'population,FOCUS_union,ABSOLUTE,S,mel_ssim,2,3,.5\n'
                'population,FOCUS_union,ABSOLUTE,S,mmsnr,2,3,2.0\n')
            def panel():
                result, = read_means(folder, members, set(members), ['S'], None, focus_draws=draws, focus_only=True)
                return result
            self.assertEqual(panel()[3].shape, (1, 1, 2))
            (folder / 'focus_source_arm_metric.csv').touch()
            with patch('blend_fidelity_intervals.completed_sources', return_value=(['a', 'b'], {'a': 2, 'b': 1}, matrix)):
                scope, n, pairs, means = panel()
                self.assertEqual((scope, n, pairs), ('FOCUS_union', 2, 3))
                np.testing.assert_allclose(means[:, 0], [[.5, 2.], [.2, 1.], [.8, 3.]])
            with patch('blend_fidelity_intervals.completed_sources', return_value=(['a'], {'a': 2, 'b': 1}, matrix[:1])):
                with self.assertRaisesRegex(ValueError, 'Incomplete fidelity'):
                    panel()

    def test_shuffle_focus_mean_only_when_scoped_control_rows_are_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'focus_source_arm_metric.csv').write_text(
                'scope,source_id,arm,metric,n_variants,n_eligible,value\n'
                'FOCUS_union,a,IAD_SHUFFLE_SONIC_w0250,pq,1,1,7\n'
                'FOCUS_union,b,IAD_SHUFFLE_SONIC_w0250,pq,1,0,\n')
            aggregate = root / 'focus_scores.csv'
            header = 'stratum,label,reference,arm,metric,n,eligible_pairs,mean\n'
            aggregate.write_text(header + 'population,FOCUS_union,ABSOLUTE,IAD_SHUFFLE_SONIC_w0250,pq,2,2,7.5\n')
            args = (root, ['IAD_SHUFFLE_SONIC_w0250'], ('pq',), {'a': 1, 'b': 1}, None)
            np.testing.assert_array_equal(focus_curve(*args), [[[7.5]]])
            with self.assertRaisesRegex(ValueError, 'Incomplete FOCUS source scores'):
                focus_curve(*args, require_sources=True)
            aggregate.write_text(header + 'population,FOCUS_union,ABSOLUTE,IAD_SHUFFLE_SONIC_w0250,pq,1,2,7\n')
            with self.assertRaisesRegex(ValueError, 'Incomplete FOCUS aggregate'):
                focus_curve(*args)

    def test_focus_uses_eligible_variants_and_rejects_unlabelled_source_means(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'requests').mkdir()
            members = [dict(row_id=key, source_id=sid) for key, sid in [('a1','a'), ('a2','a'), ('b1','b')]]
            request = dict(split='DEV_FIT', gate_eligible=False, items=members)
            (root / 'requests/v34_e3_iad_devfit32_full.json').write_text(json.dumps(request))
            table = root / 'scores.csv'
            header = 'source_id,arm,metric,n_variants,n_eligible,value'
            focus = SimpleNamespace(population=lambda rows: (set(), {'a1','a2'}, {'a2','b1'}))
            with patch('blend_extension_matched_pq.C2_OUTPUT', root), patch.dict(sys.modules, {'e0_focus_v34': focus}):
                table.write_text(header+'\na,S,pq,2,2,8\n')
                ids, counts, _ = completed_sources(table, ['S'], ['pq'], include_pilot=True, scope='vocal_panel')
                self.assertEqual((ids, dict(counts)), (['a'], {'a': 2}))
                with self.assertRaisesRegex(ValueError, 'scope=FOCUS_union'):
                    completed_sources(table, ['S'], ['pq'], include_pilot=True, scope='FOCUS_union')
                table.write_text('scope,'+header+'\nDEV_FIT32,a,S,pq,2,2,8\nFOCUS_union,a,S,pq,1,1,7\n'
                                 'FOCUS_union,b,S,pq,1,0,\nFOCUS_union,a,BLEND_A005,pq,1,1,6\n')
                ids, counts, values = completed_sources(table, ['S'], ['pq'], include_pilot=True,
                                                        scope='FOCUS_union', require_all_blend_arms=False)
                self.assertEqual((ids, dict(counts)), (['a'], {'a': 1, 'b': 1}))
                self.assertEqual(values.tolist(), [[[7.]]])


class BlendFidelityIntervals(unittest.TestCase):
    def test_interval_inside_segment_without_a_positive_node(self):
        regions, prefix, nodes = strict_intervals([0, 1], [[[2, -1], [-1, 2]]])
        self.assertFalse(nodes.any())
        self.assertEqual(prefix.tolist(), [0])
        region, = regions
        self.assertAlmostEqual(region['alpha_start'], 1/3)
        self.assertAlmostEqual(region['alpha_end'], 2/3)
        self.assertFalse(region['start_included'] or region['end_included'])

    def test_a_tie_at_one_knot_separates_two_open_ends(self):
        regions, prefix, _ = strict_intervals([0, .5, 1], [[[1, 1], [0, 1], [1, 1]]])
        self.assertEqual(prefix.tolist(), [.5])
        self.assertEqual([(r['alpha_start'], r['alpha_end']) for r in regions], [(0, .5), (.5, 1)])
        self.assertEqual([(r['start_included'], r['end_included']) for r in regions],
                         [(True, False), (False, True)])

    def test_ties_are_excluded_and_prefix_keeps_all_draws(self):
        gaps = [[[1, -1], [-1, 1]], [[1, 1], [2, 2]], [[1, 1], [1, -3]],
                [[0, 1], [0, 2]], [[0, 1], [1, 2]]]
        regions, prefix, _ = strict_intervals([0, 1], gaps)
        self.assertEqual(regions, [])
        np.testing.assert_allclose(prefix, [0, 1, .25, 0, 0])

    def test_contiguous_positive_segments_merge(self):
        regions, _, _ = strict_intervals([0, .5, 1], [[[1, 1], [2, 1], [-2, 1]]])
        self.assertEqual(len(regions), 1)
        self.assertEqual(regions[0], dict(alpha_start=0, start_included=True,
                                          alpha_end=.75, end_included=False))

    def test_bad_grid_and_missing_metric_fail(self):
        for grid, gaps in [([0, 0], [[[1, 2], [2, 1]]]), ([0, 1], [[[1], [2]]]),
                           ([0, 1], [[[1, 2], [2, np.nan]]])]:
            with self.subTest(grid=grid, gaps=gaps), self.assertRaises(ValueError):
                strict_intervals(grid, gaps)


if __name__ == '__main__':
    unittest.main()
