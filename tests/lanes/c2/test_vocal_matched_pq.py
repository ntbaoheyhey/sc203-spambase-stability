import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_vocal_matched_pq import E3, MODELS, best_stem_distances, summarize


def linear_solutions(target, curve):
    for k in range(curve.shape[1] - 1):
        lower = np.full(len(target), np.nan)
        upper = np.full(len(target), np.nan)
        for i, q in enumerate(target[:, 0]):
            left, right = curve[i, k:k+2, 0]
            if left == right == q:
                lower[i], upper[i] = 0., 1.
            elif left != right and min(left, right) <= q <= max(left, right):
                lower[i] = upper[i] = (q - left) / (right - left)
        yield k, lower, upper


class VocalMatchedPQ(unittest.TestCase):
    def test_strongest_control_is_the_smallest_distance_per_separator_on_all_roots(self):
        # Six adjacent knots include a plateau and another isolated crossing.
        c = np.array([[0, 4, 4, 4], [1, 1, 3, 4], [1, 2, 1, 4],
                      [0, 3, 4, 3], [2, 3, 4, 1], [2, 3, 4, 1]], dtype=float)
        best = best_stem_distances(np.array([[1.], [3.]]), np.stack([c, c]), linear_solutions)
        np.testing.assert_allclose(best[0], [1., 1., 2.])
        self.assertTrue(np.isnan(best[1]).all())

    def test_conditional_distance_and_ratio_obey_distinct_support_conditions(self):
        arms = ('S', *E3, 'a0', 'a1', 'b0', 'b1')
        curves = {'a': ([6, 7], [0., 1.]), 'b': ([8, 9], [0., 1.])}
        d = np.ones((2, len(MODELS), len(arms)))
        d[:, :, 0] = np.array([[3.], [2.]])
        d[:, :, 6:8] = 2.
        d[:, :, 8:] = 3.
        floor = np.array([[3., 1., 1.], [1., 1., 1.]])
        pq = np.zeros((2, len(arms)))
        pq[:, 6:8] = [[-2., -1.], [1., 2.]]
        pq[:, 8:] = [-1., 1.]
        panel = (['s0', 's1'], 14, 17, 119, (d, floor, pq))
        indices = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        rows = summarize(panel, arms, curves, indices, 1, linear_solutions, exact=True)
        result = {(r['reference'], r['model']): r for r in rows if r['e3_w'] == .25}
        row = result['joint', 'htdemucs']
        self.assertEqual([row[k] for k in ('draws_both','draws_first_only','draws_second_only','draws_neither')],
                         [2, 0, 2, 0])
        self.assertEqual((row['exact_ordered_draws'], row['exact_supported'], row['exact_all_three_closer']), (4, 2, 2))
        self.assertEqual((row['exact_total_compositions'], row['exact_supported_compositions']), (3, 1))
        self.assertEqual(row['matched_control_distance'], row['e3_distance'] + row['distance_gain'])
        self.assertEqual((row['distance_gain'], row['conditional_lo_distance'], row['recovery_gain']), (1., 1., 2.))
        self.assertIsNone(row['lo_distance'])
        self.assertEqual((row['undefined_den_draws'], row['undefined_den_on_supported_draws']), (1, 0))
        self.assertIsNone(row['conditional_lo_recovery'])
        self.assertIsNotNone(result['joint', 'scnet_small']['conditional_hi_recovery'])
        self.assertEqual(result['b', 'melband_kj']['lo_distance'], 2.)


if __name__ == '__main__':
    unittest.main()
