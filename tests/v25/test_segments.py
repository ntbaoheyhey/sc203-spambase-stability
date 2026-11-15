import unittest
import numpy as np
from segments import equal_support,regions,erb_edges,local_pair,short_term_lufs


class SegmentTests(unittest.TestCase):
    def test_common_support_and_regions(self):
        (a,b),meta=equal_support(np.zeros((1323000,2)),np.zeros((1320960,2)))
        self.assertEqual(meta['trim_frames'],[2040,0]);self.assertEqual(len(a),len(b))
        rows=regions(len(a));self.assertTrue(all(r['stop']<=len(a) for r in rows))
        tail=next(r for r in rows if r['region']=='20_30');self.assertEqual(tail['stop'],1320960)

    def test_sine_and_gain(self):
        t=np.arange(44100*3)/44100;x=np.tile((.1*np.sin(2*np.pi*1000*t))[:,None],(1,2))
        self.assertGreater(local_pair(2*x,x)['si_sdr_local'],120)
        self.assertAlmostEqual(local_pair(x,x)['lsd_local'],0)
        self.assertAlmostEqual(short_term_lufs(2*x,44100)-short_term_lufs(x,44100),6.020599913,places=6)
        self.assertIsNone(short_term_lufs(x[:44100],44100))

    def test_bands(self):
        edges=erb_edges();self.assertEqual(len(edges),9)
        self.assertTrue(np.all(np.diff(edges)>0));self.assertLess(edges[-1],22050)


if __name__=='__main__':unittest.main()
