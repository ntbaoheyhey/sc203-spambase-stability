"""Invented DSP controls; no dev/test values enter implementation validation."""
import unittest
import numpy as np
import torch
from m1 import Chain,route,fit_apply,SR

class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        rng=np.random.default_rng(17)
        cls.x=(rng.standard_normal((4*SR,2))*.03).astype(np.float32)
    def test_route(self):
        self.assertEqual(route(['volume','real']),('S',))
        self.assertEqual(route(['comp','airy','stereo']),('eq','dynamics','width','gain'))
        self.assertEqual(route(['volume']),('gain',))
    def test_identity(self):
        x=torch.from_numpy(self.x.T.copy())[None]
        for labels in (['airy'],['comp'],['stereo'],['comp','airy','stereo']):
            self.assertTrue(torch.allclose(Chain(labels)(x),x,atol=1e-6))
    def test_gain_fit(self):
        y,r=fit_apply(self.x,self.x,self.x*2,['volume'])
        self.assertTrue(r['converged'])
        self.assertLess(abs(np.sqrt((y*y).mean())/np.sqrt((self.x*self.x).mean())-2),.1)
        self.assertFalse(r['clean_accessed'])
    def test_eq_gradient(self):
        x=torch.from_numpy(self.x.T.copy())[None];chain=Chain(['airy','comp','stereo'])
        y=chain(x);y.square().mean().backward()
        self.assertTrue(all(p.grad is not None and torch.isfinite(p.grad).all() for p in chain.parameters()))
    def test_passthrough(self):
        y,r=fit_apply(self.x,self.x,self.x*2,['clip'])
        self.assertTrue(np.array_equal(y,self.x*2));self.assertFalse(r['fitted'])

if __name__=='__main__':unittest.main()
