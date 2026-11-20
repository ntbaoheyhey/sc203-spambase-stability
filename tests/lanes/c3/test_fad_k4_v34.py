import importlib.util
import unittest

import numpy as np


@unittest.skipUnless(importlib.util.find_spec('scipy'), 'The independent FAD calculation uses SciPy SVD')
class FADPaperCheck(unittest.TestCase):
    def test_svd_matches_expanded_occurrences_for_unequal_groups_and_repeated_sources(self):
        from src.lanes.c3.fad_k4_v34 import sample_rows, svd_distance
        rng=np.random.default_rng(327)
        groups=[np.arange(1),np.arange(1,4),np.arange(4,6),np.arange(6,7)]
        clean, candidate=rng.normal(size=(4,5)),rng.normal(size=(7,5))
        def root(cov):
            eig,basis=np.linalg.eigh((cov+cov.T)/2)
            cutoff=10*np.finfo(float).eps*len(eig)*max(1.,eig[-1])
            return (basis*np.sqrt(np.where(eig>=cutoff,eig,0.)))@basis.T
        for draw in map(np.asarray,([0,1,2,3],[1,1,2,3],[2,2,2,2],[3,0,0,2])):
            indices=np.concatenate([groups[i] for i in draw])
            x=candidate[indices]
            y=np.repeat(clean[draw],[len(groups[i]) for i in draw],axis=0)
            w=np.concatenate([np.full(len(groups[i]),1/(4*len(groups[i]))) for i in draw])
            mx,my=w@x,w@y
            a=((x-mx).T*w)@(x-mx)/(1-w@w)
            b=((y-my).T*w)@(y-my)/(1-w@w)
            ra=root(a)
            expected=max(0.,(mx-my)@(mx-my)+np.trace(a+b-2*root(ra@b@ra)))
            self.assertAlmostEqual(svd_distance(candidate,clean,sample_rows(draw,groups)),expected,places=10)
