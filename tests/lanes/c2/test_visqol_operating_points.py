import json
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_visqol_operating_points import ARMS, METRICS, summarize
from visqol_matched_controls import summarize as matched_visqol


class ViSQOLOperatingPoints(unittest.TestCase):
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
