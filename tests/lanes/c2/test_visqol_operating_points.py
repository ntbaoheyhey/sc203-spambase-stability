import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_visqol_operating_points import ARMS, METRICS, summarize


class ViSQOLOperatingPoints(unittest.TestCase):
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
