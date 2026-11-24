"""Regression checks for the C1-187 outcome-blind design input and separate crossing calculation."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
from ext_summary_v35 import independent_effect
from run_sonic_val_precision_v35 import amended_design, R2_PILOT_SHA, R2_WORKER_SHA
from sonic_val_eligibility_v35 import ANALYSIS_SHA
from sonic_val_precision_k4_v35 import recompute_draws
from sonic_val_precision_v35 import simulate


class AmendedPrecision(unittest.TestCase):
    def test_original_pilot_and_released_row_intersections(self):
        spec=amended_design('vanthinhh','sc203-c3-v34-sonic-val-precision-r3')
        self.assertEqual(spec['counts'],dict(all=303,focus_union=275,vocal=211,dark=50,xband=102,comp=59,
                                             volume=37,vocal_any_focus_single=138,vocal_dark=35,vocal_xband=63,
                                             vocal_comp=44,vocal_volume=28))
        self.assertEqual(spec['panel_variant_counts']['vocal_any_focus_single'],188)
        self.assertEqual((spec['pilot_sha256'],spec['r2_worker_sha256'],spec['analysis_manifest_sha256']),
                         (R2_PILOT_SHA,R2_WORKER_SHA,ANALYSIS_SHA))

    def test_independent_draws_on_artificial_nonmonotone_grid_and_missing_crossings(self):
        curves=np.empty((3,17,3),dtype=float)
        for i in range(3):
            curves[i,:,0]=np.r_[.4 if i<2 else 2.,np.tile([0.,1.,.3,1.],4)]
            curves[i,:,1]=np.arange(17)+i
            curves[i,:,2]=np.arange(17)[::-1]+i
        a=simulate(curves,3,301,np.random.default_rng(20261120))
        b=recompute_draws(curves,3,301,np.random.default_rng(20261120),independent_effect)
        np.testing.assert_allclose(a,b,atol=1e-12,rtol=0,equal_nan=True)
        matches=np.isfinite(a[:,0])
        self.assertTrue(matches.any() and not matches.all())
