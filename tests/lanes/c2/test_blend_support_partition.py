import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from blend_support_partition import partition_rows


class BlendSupportPartition(unittest.TestCase):
    def test_disjoint_groups_retain_blend_gaps_and_three_controls_use_the_same_draw(self):
        nan = np.nan
        blend = np.array([[3., 5.], [3., -1.], [-2., 3.], [1., 4.], [-3., -2.], [nan, nan]])
        iads = np.array([[2., 6.], [2., 2.], [nan, nan], [3., 3.], [nan, nan], [4., 4.]])
        shuffle = np.array([[4., 4.], [1., -2.], [2., 2.], [nan, nan], [2., 2.], [4., 4.]])
        endpoints = np.array([True, True, True, False, False, False])
        groups = {(r['group'], r['metric']): r for r in partition_rows(blend, iads, shuffle, endpoints, ('mel', 'snr'), {})}
        m = groups['any_blend', 'mel']
        self.assertEqual((m['point'], m['group_draws'], m['nonpositive_draws']), (3., 4, 2))
        for key in ('endpoints_with_iads', 'endpoints_without_iads', 'interior_only_with_iads', 'interior_only_without_iads'):
            self.assertEqual(groups[key, 'mel']['group_draws'], 1)
            self.assertIsNone(groups[key, 'mel']['point'])
        self.assertEqual(groups['endpoints_with_iads', 'snr']['median'], -1.)
        self.assertEqual(groups['all_three_controls', 'snr']['median'], -2.)
        self.assertEqual(groups['all_three_controls', 'mel']['point'], 2.)
        endpoints[-1] = True
        with self.assertRaisesRegex(ValueError, 'bracketed'):
            list(partition_rows(blend, iads, shuffle, endpoints, ('mel', 'snr'), {}))
