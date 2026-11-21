import sys
import unittest
from pathlib import Path
from unittest.mock import patch


class LabelProfilePower(unittest.TestCase):
    def test_sparse_profile_borrows_only_the_declared_within_cell_variance(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from dft0_pq_power_v34 import profile_moments, power_rows
        groups={(0,):[0.,2.],(1,):[4.]}
        gate={(0,):4,(1,):6,(2,):7}
        estimates=[profile_moments(groups,gate,k) for k in (0,1,2)]
        for estimate,within in zip(estimates,[.8,2.,5.6]):
            self.assertEqual((estimate['covered'],estimate['singleton_target'],estimate['pooled_df']),(10,6,1))
            self.assertAlmostEqual(estimate['mean'],2.8)
            self.assertAlmostEqual(estimate['between_variance'],2.16)
            self.assertAlmostEqual(estimate['within_variance'],within)
            self.assertAlmostEqual(estimate['weight_effective_sources'],1/.44)
        powers=[power_rows('A','synthetic',e,(128,),k)[0]['power'] for k,e in zip((0,1,2),estimates)]
        self.assertGreater(powers[0],powers[1])
        self.assertGreater(powers[1],powers[2])
