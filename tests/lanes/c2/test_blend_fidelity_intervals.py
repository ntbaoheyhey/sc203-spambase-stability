import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from blend_fidelity_intervals import strict_intervals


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
