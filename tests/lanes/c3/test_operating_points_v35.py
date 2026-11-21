import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class OperatingPoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import operating_points_v35
        cls.worker = operating_points_v35

    def test_round_two_uses_each_control_curve_and_exports_original_xband_weights(self):
        from e3_comparisons_v34 import ABLATIONS, PROMPT_VOCAL, STRENGTHS, practical_references, summarize
        target = PROMPT_VOCAL+'_w0250'
        first, second = ABLATIONS
        members, scores, aliases = {}, {}, {}
        for source in range(32):
            for j in range(7):
                key = f'{source}-{j}'
                label = 'noise'
                if (17<=source<25 and j==0) or (source==17 and j==1) or (source==0 and j==0):
                    label = 'xband'
                elif 25<=source<28 and j<4:
                    label = 'dark'
                members[key] = dict(source_id=str(source),types=[label],hidden_clipping=[source==0 and j==0],
                                    vocal_label='vocal' if source<17 else 'instrumental')
                common = {'visqol':1.+j/10, 'attr.xband.cosine_abs_error_after':.2}
                scores[key,target] = dict(common,pq=1.,mel_ssim=5.,mmsnr=10.)
                for i,strength in enumerate(STRENGTHS):
                    arm = f'{first}_w{strength:04d}'
                    if (source,j,strength) != (0,0,500):
                        scores[key,arm] = dict(common,pq=(0.,2.,0.,1.,0.)[i],
                                               mel_ssim=(0.,4.,0.,4.,0.)[i],mmsnr=(0.,0.,14.,1.,0.)[i])
                    values = dict(common,pq=3.,mel_ssim=2.,mmsnr=1.)
                    if (source,j,strength)==(17,1,250): del values['visqol']
                    scores[key,f'{second}_w{strength:04d}'] = values
                scores[key,'IAD_SONIC_w0250'] = dict(common,pq=1.,mel_ssim=4.,mmsnr=8.)
                aliases[key,first+'_w0000'] = 'IAD_SONIC_w0000'
        def read(path):
            with path.open() as stream:
                return list(csv.DictReader(stream))
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.worker.export_round_two_inputs(members,scores,aliases,root)
            source_table = read(root/'round_two_source_arm_metric.csv')
            full = next(r for r in source_table if (r['scope'],r['source_id'],r['arm'],r['metric'])==
                        ('DEV_FIT32','17',target,'visqol'))
            focus = next(r for r in source_table if (r['scope'],r['source_id'],r['arm'],r['metric'])==
                         ('FOCUS_union','17',target,'visqol'))
            self.assertEqual((full['n_eligible'],focus['n_eligible']),('7','2'))
            self.assertAlmostEqual(float(full['value']),1.3)
            self.assertAlmostEqual(float(focus['value']),1.05)
            partial = next(r for r in source_table if (r['scope'],r['source_id'],r['arm'],r['metric'])==
                           ('FOCUS_union','17',second+'_w0250','visqol'))
            self.assertEqual((partial['n_variants'],partial['n_eligible'],partial['value']),('1','2',''))
            variants = read(root/'round_two_xband_variants.csv')
            self.assertEqual(len({r['row_id'] for r in variants}),9)
            self.assertNotIn('0-0',{r['row_id'] for r in variants})
            self.assertEqual({r['pcm_alias_of'] for r in variants if r['arm']==first+'_w0000'}, {'IAD_SONIC_w0000'})
            # The source missing the middle knot contributes to the direct contrast only.
            with patch('e3_comparisons_v34.draws',lambda n:np.random.default_rng(23).integers(n,size=(8,n))):
                summarize(dict(rows=members,data=[[k,a,v] for (k,a),v in scores.items()]),root)
            paired = {(r['reference'],r['metric']):r for r in read(root/'e3_paired.csv')
                      if r['scope']=='FOCUS_union' and r['arm']==target}
            self.assertEqual(paired[first+'_w0250','mel_ssim']['n_sources'],'28')
            matched = paired[first+'_AT_MATCHED_PQ','mmsnr']
            self.assertEqual((matched['coverage'],matched['n_sources'],matched['n_pairs']),('PARTIAL','27','133'))
            self.assertAlmostEqual(float(matched['mean_delta']),3.)
            self.assertAlmostEqual(float(paired[first+'_AT_MATCHED_PQ','mel_ssim']['mean_delta']),1.)
            snr_roots = json.loads(matched['mean_control_crossings'])
            mel_roots = json.loads(paired[first+'_AT_MATCHED_PQ','mel_ssim']['mean_control_crossings'])
            self.assertEqual([r['w_lo'] for r in snr_roots],[.125,.375,.75])
            self.assertEqual([r['w_lo'] for r in snr_roots if r['attains_maximum']],[.375])
            self.assertEqual([r['w_lo'] for r in mel_roots if r['attains_maximum']],[.75])
            self.assertEqual(paired[second+'_AT_MATCHED_PQ','mel_ssim']['supported_draws'],'0')
            self.assertEqual(json.loads(paired[second+'_AT_MATCHED_PQ','mel_ssim']['mean_control_crossings']),[])
        refs = practical_references(PROMPT_VOCAL+'_w0500')
        self.assertTrue({'IAD_SONIC_w0250','IAD_SONIC_w0500',first+'_w0500',second+'_w0500'} <= set(refs))
        self.assertEqual(practical_references(target).count('IAD_SONIC_w0250'),1)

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

    def test_secondary_mix_panels_use_their_own_sources_and_guards_stay_on_focus(self):
        members, scores = {}, {}
        spec = dict(rows=members,grid_points=16,type_margins={k:.01 for k in self.worker.TYPE_ENDPOINTS})
        grid = self.worker.blend_grid(spec)
        for i in range(32):
            for j in range(7):
                key = f'{i}-{j}'
                single = 17<=i<28 and (j==0 or (j==1 and i<27))
                members[key] = dict(source_id=str(i),vocal_label='vocal' if i<17 else 'instrumental',
                                    types=['dark' if single else 'noise'],hidden_clipping=[False])
                for index,arm in enumerate(grid):
                    scores[key,arm] = dict(pq=index/15,mel_ssim=0.,mmsnr=0.)
                scores[key,'DFT0_SONIC'] = dict(pq=.5,mel_ssim=0.,mmsnr=0.)
                delta = 1. if i<17 else -2.
                for arm in self.worker.operating_grid(spec)[1:]:
                    scores[key,arm] = dict(pq=.5,mel_ssim=delta,mmsnr=delta)
        def read(path):
            with path.open() as f:
                return list(csv.DictReader(f))
        with TemporaryDirectory() as tmp, patch.object(self.worker,'draws',lambda n:np.tile(np.arange(n),(3,1))):
            root = Path(tmp)
            self.worker.summarize(dict(spec,operating_panels=['DEV_FIT32','vocal_panel']),scores,{},root/'extra')
            table = read(root/'extra/operating_points.csv')
            self.assertEqual(len(table),8)
            by_scope={r['scope']:r for r in table if r['arm']=='IAD_SONIC_w0250'}
            self.assertEqual((by_scope['DEV_FIT32']['n_sources'],by_scope['DEV_FIT32']['n_pairs'],
                              by_scope['DEV_FIT32']['joint_wins']),('32','224','0'))
            self.assertEqual((by_scope['vocal_panel']['n_sources'],by_scope['vocal_panel']['n_pairs'],
                              by_scope['vocal_panel']['joint_wins']),('17','119','3'))
            self.assertFalse((root/'extra/operating_guards.csv').exists())
            self.worker.summarize(dict(spec,operating_panels=['FOCUS_union','vocal_panel']),scores,{},root/'both')
            self.worker.summarize(spec,scores,{},root/'default')
            focus = read(root/'default/operating_points.csv')
            self.assertEqual([r for r in read(root/'both/operating_points.csv') if r['scope']=='FOCUS_union'],focus)
            self.assertEqual((focus[0]['n_sources'],focus[0]['n_pairs']),('28','140'))
            self.assertEqual(read(root/'both/operating_guards.csv'),read(root/'default/operating_guards.csv'))
            del scores['31-0','IAD_SONIC_w0250']['mmsnr']
            self.worker.summarize(dict(spec,operating_panels=['DEV_FIT32','vocal_panel']),scores,{},root/'partial')
            partial = {r['scope']:r for r in read(root/'partial/operating_points.csv') if r['arm']=='IAD_SONIC_w0250'}
            self.assertEqual((partial['DEV_FIT32']['status'],partial['DEV_FIT32']['joint_wins']),('INCOMPLETE_PANEL',''))
            self.assertEqual(partial['vocal_panel']['status'],'SUPPORTED')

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
