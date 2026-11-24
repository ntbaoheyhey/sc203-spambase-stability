import unittest
import numpy as np
from evaluate import frechet


class GaussianDistanceTest(unittest.TestCase):
    def test_identical_singular_cloud(self):
        x=np.array([[1.,2.,3.],[-1.,-2.,-3.],[0.,0.,0.],[2.,4.,6.]])
        self.assertAlmostEqual(frechet(x,x),0.,places=6)

    def test_translation_known_distance_and_symmetry(self):
        x=np.array([[-1.,0.],[0.,1.],[1.,0.],[0.,-1.]])
        y=x+np.array([3.,4.])
        self.assertAlmostEqual(frechet(x,y),25.,places=8)
        self.assertAlmostEqual(frechet(y,x),25.,places=8)


if __name__=='__main__':unittest.main()
