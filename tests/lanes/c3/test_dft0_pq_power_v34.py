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

    def test_frozen_check_uses_paired_variants_then_equal_sources_in_each_cell(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from dft0_pq_power_v34 import check_frozen_profile, power_rows, profile_moments
        arm = 'frozen_w0500'
        keys = {'a':['a1','a2'],'b':['b1'],'c':['c1']}
        scores = {}
        for key,delta in [('a1',-.3),('a2',.3),('b1',.2),('c1',.4)]:
            scores[key,arm] = {'pq':7+delta}
            scores[key,'DFT0_SONIC'] = {'pq':7}
        profile = {'a':(0,),'b':(0,),'c':(1,)}
        groups = {(0,):[0.,.2], (1,):[.4]}
        gate = {(0,):4, (1,):6, (2,):7}
        rows = []
        for scale in (0,1,2):
            stats = profile_moments(groups,gate,scale)
            rows.extend(power_rows(arm,'GATE_REPRESENTED_PROFILES',stats,(128,),scale))
        rows.extend(power_rows(arm,'DEV_FIT_FOCUS',{'mean':.2,'sd':.2,'covered':None},(128,)))
        check_frozen_profile({'arm':arm},scores,keys,profile,gate,rows)
        for row in rows:
            self.assertEqual((row['n_pairs'],row['represented_sources'],row['missing_sources']),(4,10,7))
            self.assertEqual((row['represented_profiles'],row['singleton_profiles'],row['missing_profiles']),(2,1,1))
            self.assertLessEqual(row['mean_lo'],row['mean'])
            self.assertGreaterEqual(row['mean_hi'],row['mean'])
            self.assertEqual(row['k4_status'],'MATCH')
        rows[0]['sd'] += .01
        with self.assertRaises(ValueError):
            check_frozen_profile({'arm':arm},scores,keys,profile,gate,rows)
