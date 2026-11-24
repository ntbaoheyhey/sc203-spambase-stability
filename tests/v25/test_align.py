import unittest
import numpy as np
from align import estimate_lag, compensate, window_lags


class AlignmentTests(unittest.TestCase):
    def test_injected_delays_both_methods(self):
        x=np.random.default_rng(42).normal(size=(44100,2))
        for lag in [0,1,2040,4410,-1,-2040,-4410]:
            y=np.pad(x,((max(lag,0),max(-lag,0)),(0,0)))
            ref=np.pad(x,((max(-lag,0),max(lag,0)),(0,0)))
            for method in ['xcorr','gcc_phat']:
                self.assertLessEqual(abs(estimate_lag(y,ref,5000,method)['lag_samples']-lag),1)
            a,b,record=compensate(y*2,ref,lag,True)
            self.assertAlmostEqual(record['gain'],.5)
            self.assertLess(np.max(np.abs(a-b)),1e-10)

    def test_antiphase_and_silence(self):
        x=np.random.default_rng(1).normal(size=20000);x=np.stack([x,-x],axis=1)
        self.assertEqual(estimate_lag(np.pad(x,((2040,0),(0,0))),x)['lag_samples'],2040)
        self.assertIsNone(estimate_lag(x*0,x)['lag_samples'])

    def test_two_peaks_and_window_drift(self):
        x=np.random.default_rng(10).normal(size=(88200,2));y=x.copy()
        y[2040:]+=.8*x[:-2040]
        lags=[r['lag_samples'] for r in estimate_lag(y,x,3000,'xcorr')['peaks']]
        self.assertIn(0,lags);self.assertIn(2040,lags)
        windows=window_lags(x,x)
        self.assertEqual(len(windows),2)
        self.assertTrue(all(r['xcorr']['lag_samples']==0 for r in windows))


if __name__=='__main__':unittest.main()
