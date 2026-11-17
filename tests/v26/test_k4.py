"""Meaningful support/validity fixtures; run on Kaggle before scoring."""
import unittest
from k4_contract import N,SR,windows,crop,common_limits,native_status,validate_entries

class ContractTests(unittest.TestCase):
    def test_grid_exact_partition(self):
        rows=windows();blocks=[r for r in rows if r['kind']=='block2048'];seconds=[r for r in rows if r['kind']=='native1s']
        self.assertEqual(len(blocks),645);self.assertEqual(sum(r['stop']-r['start'] for r in blocks),N)
        self.assertEqual(len(seconds),30);self.assertEqual(seconds[-1]['stop']-seconds[-1]['start'],SR-2040)
        self.assertEqual(len({r['region'] for r in rows}),len(rows))
    def test_context_links_and_edges(self):
        rows=windows();by={r['region']:r for r in rows}
        for r in rows:
            if 'context_id' in r:
                c=by[r['context_id']];self.assertEqual(c['stop']-c['start'],10*SR)
                self.assertTrue(c['start']<=(r['start']+r['stop'])//2<c['stop'])
        self.assertEqual(by['last_half']['stop'],N)
    def test_shared_support_and_lag_sign(self):
        import numpy as np
        from align import estimate_lag
        rng=np.random.default_rng(20261117);c=rng.normal(size=(20000,2));a=np.vstack([np.zeros((317,2)),c[:-317]])
        lag=estimate_lag(a,c,1000,'xcorr')['lag_samples'];self.assertEqual(lag,317)
        limits=common_limits([0,317,-71],len(c));self.assertEqual(limits,(71,len(c)-317))
        x,y,s=crop(a,c,dict(start=0,stop=len(c)),lag,limits);np.testing.assert_array_equal(x,y)
        self.assertEqual(s['reference_start'],71)
    def test_undefined_alignment_is_not_zero(self):
        self.assertIsNone(common_limits([0,None,4]))
    def test_metric_invalidity_is_explicit(self):
        s=native_status('block2048',2048,5);self.assertTrue(s['mel_ssim'].startswith('NA'));self.assertTrue(s['pq'].startswith('NA'));self.assertTrue(s['clap'].startswith('NA'));self.assertTrue(s['visqol'].startswith('NA'))
        self.assertEqual(native_status('native1s',SR,87)['pq'],'exploratory_short_masked_padding')
    def test_reject_test_and_protected(self):
        for split,forbidden in [('test',set()),('train',{'protected'})]:
            with self.assertRaises(AssertionError):validate_entries([dict(source_id='protected',official_split=split)],forbidden)

if __name__=='__main__':unittest.main()
