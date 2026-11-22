"""Song-balanced activation counts, including equal PQ and incomplete ViSQOL."""
import unittest

import numpy as np

from quality_off_v35 import on_off_panel


class OffQuality(unittest.TestCase):
    def test_paired_songs_are_partitioned_before_bootstrapping(self):
        songs = [dict(n_variants=n, delta_pq=pq, delta_visqol=vis)
                 for n, pq, vis in [(1,-2,.2), (7,1,.3), (3,0,.1), (5,4,-.1), (2,1,None)]]
        samples = np.array([[0,0,0,0], [0,1,2,3], [1,1,2,2], [3,3,3,3]])
        row = on_off_panel(songs, lambda n: samples)
        self.assertEqual((row['status'], row['n_sources'], row['n_pairs'], row['draws']), ('PARTIAL',4,16,4))
        self.assertEqual((row['pq_sources'], row['visqol_sources']), (5,4))
        self.assertEqual((row['visqol_up'], row['up_lower_pq'], row['up_preserved_pq'], row['up_equal_pq']),
                         (3,1,2,1))
        self.assertEqual(row['up_preserved_pq_pct'], 50.)
        self.assertAlmostEqual(row['up_preserved_pq_pct_hi'], np.quantile([0,50,100,0], .975))
        self.assertAlmostEqual(row['delta_pq'], .75)
        self.assertAlmostEqual(row['delta_visqol'], .125)

    def test_single_and_missing_measurements_have_no_bootstrap(self):
        missing = dict(n_variants=3, delta_pq=0., delta_visqol=None)
        observed = dict(n_variants=4, delta_pq=-1., delta_visqol=.5)
        def no_resample(n):
            self.fail('No source resampling is defined here')
        row = on_off_panel([missing], no_resample)
        self.assertEqual((row['status'], row['n_sources'], row['draws']), ('MISSING',0,0))
        self.assertNotIn('visqol_up', row)
        row = on_off_panel([observed], no_resample)
        self.assertEqual((row['status'], row['up_lower_pq'], row['draws']), ('FULL',1,0))
        self.assertNotIn('up_lower_pq_pct_lo', row)
