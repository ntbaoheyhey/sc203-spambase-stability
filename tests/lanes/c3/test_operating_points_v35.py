import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np


class OperatingPoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import operating_points_v35
        cls.worker = operating_points_v35

    def test_missing_crossings_and_marginal_wins_use_one_shared_draw(self):
        # A/A has a crossing but loses Mel to DFT0. B/B beats DFT0 but has no crossing.
        # Each mixed A/B draw crosses at X and beats both controls at both endpoints.
        matrix = np.array([[[.5,2,2],[0,3,0],[0,0,0],[1,0,0]],
                           [[1.5,2,2],[0,0,3],[0,0,0],[1,0,0]]])
        prefix = dict(n_sources=2, target_sources=2, n_pairs=8, target_pairs=8)
        row, roots = self.worker.fidelity_result(matrix,['S','X'],prefix)
        indices = np.random.default_rng(20261120).integers(2,size=(10000,2))
        missing = int(np.all(indices==1,axis=1).sum())
        wins = int((indices[:,0]!=indices[:,1]).sum())
        self.assertEqual((row['planned_draws'],row['draws'],row['missing_crossings']), (10000,10000,missing))
        self.assertEqual((row['joint_wins'],row['supported_draws']), (wins,10000-missing))
        self.assertEqual(row['joint_win_rate'],wins/10000)
        self.assertEqual((row['status'],row['s_pq'],row['target_pq'],roots[0]['alpha_lo']),('SUPPORTED',0.,1.,1.))
        self.assertEqual((row['dft0_mel_ssim_lo'],row['dft0_mmsnr_conditional_lo']),(-1.,.5))
        row,_ = self.worker.fidelity_result(matrix,['S','X'],dict(prefix,target_pairs=9))
        self.assertEqual((row['status'],row['joint_wins']),('INCOMPLETE_FOCUS',None))

    def test_type_guard_keeps_source_draws_and_reports_incomplete_coverage(self):
        groups = [['a','b'],[],['c']]
        scores = {(k,a):{'attr':v} for k,u in zip('abc',[.25,.75,1.5]) for a,v in [('arm',u),('S',0.)]}
        counts = np.array([[0,3,0],[3,0,0],[1,1,1],[0,0,3]])
        row = self.worker.scalar_guard({},'arm','S','attr','upper',1.,groups,scores,counts)
        self.assertEqual((row['target_sources'],row['n_pairs'],row['supported_draws']),(2,3,3))
        self.assertEqual(row['delta'],1.)
        self.assertFalse(row['point_pass'])
        del scores['a','arm']
        row = self.worker.scalar_guard({},'arm','S','attr','upper',1.,groups,scores,counts)
        self.assertEqual((row['status'],row['n_sources'],row['point_pass']),('MISSING',1,None))

    def test_fad_reuses_the_reference_on_the_same_ordered_source_draws(self):
        groups = [['a','b'],['c','d']]
        vectors = {}
        for index, group in enumerate(groups):
            for key in group:
                clean = np.array([float(index),1.])
                for arm, value in [('C',clean),('S',clean),('method',clean+[0.,1.])]:
                    vectors[key,arm] = value
        counts = np.array([[1,1],[2,0],[0,2]])
        cache = {}
        result = self.worker.fad_guard({},'method',groups,vectors,counts,cache)
        self.assertEqual((result['supported_draws'],result['n_pairs'],result['point_pass']),(3,4,False))
        for field in ('delta','lo','hi'):
            self.assertAlmostEqual(result[field],1.)
        del vectors['a','method']
        result = self.worker.fad_guard({},'method',groups,vectors,counts,cache)
        self.assertEqual((result['status'],result['n_sources'],result['point_pass']),('MISSING',1,None))
