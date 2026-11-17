"""Execute on Kaggle: limiter shape, latency, range and stereo invariants."""
import unittest
from pathlib import Path
import numpy as np
from boundary_adapters import policy_numpy,ffmpeg_provenance


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        cls.pin=ffmpeg_provenance()

    def test_hard_exact_boundary(self):
        x=np.array([[-2.,2.],[-1.,1.],[.5,-.5]],dtype=np.float32)
        np.testing.assert_array_equal(policy_numpy(x,'hard'),[[-1.,1.],[-1.,1.],[.5,-.5]])

    def test_peak_below_limit_is_identity(self):
        x=np.random.default_rng(0).uniform(-.5,.5,(1000,2)).astype(np.float32)
        np.testing.assert_array_equal(policy_numpy(x,'peak'),x)

    def test_peak_stereo_linked(self):
        x=np.array([[2.,1.],[-1.,-.5]],dtype=np.float32)
        np.testing.assert_array_equal(policy_numpy(x,'peak'),x/2)

    def test_limiter_silence_length(self):
        x=np.zeros((44100,2),dtype=np.float32)
        for p in ['L1','L5']:np.testing.assert_array_equal(policy_numpy(x,p,self.pin),x)

    def test_limiter_latency_and_eof(self):
        x=np.zeros((44100,2),dtype=np.float32);x[[0,12000,44099]]=[.25,.125]
        for p in ['L1','L5']:np.testing.assert_allclose(policy_numpy(x,p,self.pin),x,rtol=0,atol=1e-7)

    def test_limiter_bound_and_stereo_link(self):
        t=np.arange(44100)/44100;x=np.sin(2*np.pi*440*t).astype(np.float32)
        x=np.stack([2*x,x],axis=1)
        for p in ['L1','L5']:
            y=policy_numpy(x,p,self.pin)
            self.assertLessEqual(float(np.max(np.abs(y))),1+1e-6)
            np.testing.assert_allclose(y[:,0],2*y[:,1],rtol=0,atol=1e-6)

    def test_limiter_subthreshold_stereo_identity(self):
        t=np.arange(44100)/44100;x=np.stack([.2*np.sin(2*np.pi*997*t),.1*np.cos(2*np.pi*503*t)],axis=1).astype(np.float32)
        for p in ['L1','L5']:np.testing.assert_allclose(policy_numpy(x,p,self.pin),x,rtol=0,atol=1e-7)


if __name__=='__main__':unittest.main()
