import json
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_visqol_operating_points import ARMS, METRICS, summarize
from visqol_matched_controls import summarize as matched_visqol
from joint_quality_v35 import joint_visqol_panel, pq_crossing_summary


class ViSQOLOperatingPoints(unittest.TestCase):
    def test_frozen_candidate_keeps_tied_mean_and_switches_controls_within_draws(self):
        cube = np.ones((2, 5, 2))
        cube[:, :, 1] = [[4., 1., 4.5, 1., 2.5], [4., 1., 2.5, 1., 4.5]]
        spec = dict(selected_arm='full', selected_w=.5, seed=11,
                    control_grids={'no-prompt': ['a_w0000','a_w1000'], 'no-vocal': ['b_w0000','b_w1000']})
        def fractions(target, curve):
            yield 0, np.zeros(len(target)), np.ones(len(target))
        def plateau_match(target, curve):
            return target[:, 1:] - curve[:, :, 1:].max(axis=1)
        indices = np.array([[0,0], [0,1], [1,0], [1,1]])
        row = joint_visqol_panel('panel', [1,7], cube, spec, lambda n: indices, plateau_match, fractions)
        self.assertEqual((row['status'], row['point_stronger_control'], row['delta_visqol']),
                         ('COMPLETE', 'no-prompt no-vocal', .5))
        self.assertEqual((row['n_pairs'], row['both_pq_draws'], row['wins_against_both']), (8,4,2))
        self.assertEqual((row['conditional_lo'], row['conditional_hi']), (-.5,.5))

    def test_pq_support_counts_joined_plateaus_and_distinct_roots(self):
        def intervals(target, curve):
            for i, (lo, hi) in enumerate([
                    ([1, 1, .5, np.nan], [1, 1, .5, np.nan]),
                    ([0, 0, .5, np.nan], [1, 0, .5, np.nan]),
                    ([0, np.nan, np.nan, np.nan], [0, np.nan, np.nan, np.nan])]):
                yield i, np.array(lo), np.array(hi)
        grid = ['a_w0000', 'a_w0250', 'a_w0750', 'a_w1000']
        hit, row = pq_crossing_summary(np.zeros((4, 1)), np.zeros((4, 4, 1)), grid, intervals)
        self.assertEqual(json.loads(row['point_w_intervals']), [[.25, .75]])
        self.assertEqual(hit.tolist(), [True, True, True, False])
        self.assertEqual([row[k] for k in ('no_crossing_draws', 'one_component_draws', 'multiple_component_draws')],
                         [1, 1, 1])

    def test_matched_controls_keep_shared_draws_and_all_tied_point_references(self):
        means = np.ones((5, 15, 2))
        means[:, :5, 1] = 4.
        means[:, 5:10, 1] = 3.
        means[:, 10:, 1] = 3.5
        means[0, 5:10, 1] = 3.5  # Equal control scores at the panel mean.
        means[[2, 4], 5:10, 0] = 2.
        means[[3, 4], 10:, 0] = 2.

        def solutions(target, curve):
            hit = target[:, 0] == curve[:, 0, 0]
            yield 0, np.where(hit, 0., np.nan), np.where(hit, 1., np.nan)

        def joint(matrix):
            rows = matched_visqol('panel', {'a': 7, 'b': 7}, matrix, ('target', 'first', 'second'), 1, solutions)
            return next(r for r in rows if r['reference']=='both' and r['target_w']==.25)
        r = joint(means)
        self.assertEqual((r['delta_visqol'], r['matched_control_visqol'], r['conditional_lo']), (.5, 3.5, .5))
        self.assertEqual(json.loads(r['point_control_w']), {'first': 0., 'second': 0.})
        self.assertEqual([r[k] for k in ('both_draws','first_only','second_only','neither')], [1,1,1,1])
        self.assertEqual((r['supported_draws'], r['missing_draws'], r['positive_draws'], r['lo']), (1,3,1,None))
        mean_only = joint(means[:1])
        self.assertEqual((mean_only['draws'], mean_only['delta_visqol']), (0, .5))
        self.assertIsNone(mean_only['supported_draws'])
        self.assertIsNone(mean_only['conditional_hi'])

    def test_common_reference_draws_and_joint_direction_after_source_averaging(self):
        values = np.zeros((2, len(ARMS), len(METRICS)))
        values[:, 1] = 3.
        values[:, 2] = [[2., 3.2, 3.3, 5.], [3.5, 3.1, 2.6, 2.]]
        indices = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        rows = list(summarize('FOCUS_union', ['a', 'b'], {'a': 1, 'b': 7}, values, indices, 1))
        for row in rows:
            if row['w'] == .25:
                self.assertEqual((row['delta'], row['lo'], row['hi'], row['higher_sources']), (0., 0., 0., 0))
        v = next(r for r in rows if r['w'] == .5 and r['metric'] == 'visqol')
        q = next(r for r in rows if r['w'] == .5 and r['metric'] == 'pq')
        self.assertEqual((q['delta'], v['delta'], v['n_pairs']), (-.25, .5, 8))
        self.assertEqual((v['visqol_up_pq_down_sources'], v['higher_sources'], v['lower_sources']), (1, 1, 1))
        self.assertAlmostEqual(v['lo'], np.quantile([2., .5, .5, -1.], .025))
        adjacent = next(r for r in rows if r['w'] == .75 and r['reference'] == ARMS[2] and r['metric'] == 'visqol')
        self.assertEqual((adjacent['delta'], adjacent['visqol_down_pq_down_sources']), (-3.5, 2))


if __name__ == '__main__':
    unittest.main()
