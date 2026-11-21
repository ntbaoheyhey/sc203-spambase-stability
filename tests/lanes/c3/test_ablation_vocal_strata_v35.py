import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np


class AblationVocalStrata(unittest.TestCase):
    def test_shared_roots_opposite_contributions_ties_and_missing_group(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            from ablation_vocal_strata_v35 import partition
        sample=np.array([[0,0],[0,1],[1,1]])
        labels=np.array([True,False])
        data=np.zeros((2,6,3))
        data[:,0]=[[1,12,12],[1,4,4]]
        data[:,1:,0]=[0,2,0,2,0]
        data[:,1:3,1]=[[2,2],[14,14]]
        data[:,3:5,2]=[[4,4],[6,6]]
        gaps,parts,mass,w,ties=partition(data,labels,sample)
        np.testing.assert_allclose(w[0],[.125,.625])
        np.testing.assert_allclose(gaps[0],[0,3])
        np.testing.assert_allclose(parts[0],[[5,4],[-5,-1]])
        np.testing.assert_allclose(parts.sum(axis=1),gaps)
        self.assertFalse(ties.any())
        np.testing.assert_array_equal(mass[1],[1,0])
        data[1,0,0]=4
        gaps,parts,_,_,_=partition(data,labels,sample)
        np.testing.assert_array_equal(np.isfinite(gaps[:,0]),[False,True,False,False])
        self.assertTrue(np.isnan(parts[0]).all())
        data[:,:,0]=1
        data[:,1:,1]=4
        _,_,_,w,ties=partition(data,labels,sample)
        self.assertTrue(ties[:,0].all())
        np.testing.assert_array_equal(w[:,0],0.)
