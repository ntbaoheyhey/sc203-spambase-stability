import unittest
import numpy as np
from scipy import signal
from detectors import comb_features, drift_features


class DetectorFixtures(unittest.TestCase):
    def setUp(self):
        self.sr=8000
        self.x=np.random.default_rng(20261115).normal(0,.05,(self.sr*6,2))

    def echo(self,alpha):
        delay=round(.046*self.sr);y=self.x.copy()
        y[delay:]+=alpha*self.x[:-delay]
        return y,delay

    def test_echo_localizes_46ms_at_three_strengths(self):
        scores=[]
        for strength in [.15,.5,.8]:
            y,delay=self.echo(strength)
            r=comb_features(y,self.x,self.sr,target_delay_s=.046)
            self.assertEqual(r['valid_windows'],6)
            for w in r['windows']:self.assertLessEqual(abs(w['peak_delay_samples']-delay),1)
            scores.append(r['summary']['target_excess'])
        self.assertGreater(scores[1],.1)
        self.assertTrue(scores[0]<scores[1]<scores[2])

    def test_gain_only_is_not_comb(self):
        r=comb_features(self.x*.2,self.x,self.sr)
        self.assertLess(abs(r['summary']['peak_excess']),1e-10)

    def test_opposite_stereo_channels_do_not_cancel(self):
        x=self.x.copy();x[:,1]=-x[:,0]
        y=x.copy();y[368:]+=.5*x[:-368]
        r=comb_features(y,x,self.sr,target_delay_s=.046)
        self.assertEqual(r['valid_windows'],6)
        self.assertGreater(r['summary']['target_excess'],.1)

    def test_silence_is_unavailable(self):
        z=np.zeros_like(self.x)
        self.assertEqual(comb_features(z,z,self.sr)['valid_windows'],0)
        r=drift_features(z,z,self.sr)
        self.assertFalse(r['summary']['xcorr']['available'])

    def test_constant_delay_not_drift(self):
        y=np.pad(self.x,((80,0),(0,0)))
        r=drift_features(y,self.x,self.sr)
        self.assertEqual(r['support']['candidate_trim'],80)
        for m in ['xcorr','gcc_phat']:
            self.assertAlmostEqual(r['summary'][m]['offset_samples'],80,places=6)
            self.assertLess(r['summary'][m]['absolute_slope_ms_per_s'],1e-8)

    def test_resample_drift_has_known_slope(self):
        x=signal.sosfilt(signal.butter(4,1500,fs=self.sr,output='sos'),self.x,axis=0)
        y=signal.resample_poly(x,1001,1000,axis=0)
        r=drift_features(y,x,self.sr)
        for m in ['xcorr','gcc_phat']:
            self.assertAlmostEqual(r['summary'][m]['slope_samples_per_s'],self.sr/1001,delta=.6,msg=m)
            self.assertEqual(r['summary'][m]['bound_hits'],0)

    def test_valid_support_and_invalid_inputs(self):
        r=comb_features(self.x,self.x,self.sr,valid_frames=4*self.sr)
        self.assertEqual(r['valid_windows'],4)
        self.assertEqual(r['support']['candidate_trim'],2*self.sr)
        with self.assertRaises(ValueError):comb_features(self.x,self.x[:,:1],self.sr)
        with self.assertRaises(ValueError):comb_features(self.x,self.x,self.sr,valid_frames=len(self.x)+1)
        with self.assertRaises(ValueError):comb_features(self.x,self.x,self.sr,window_s=.1)


if __name__=='__main__':unittest.main()
