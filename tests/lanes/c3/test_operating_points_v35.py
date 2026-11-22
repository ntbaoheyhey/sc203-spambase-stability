import csv
import json
import sys
import unittest
from collections import Counter
from contextlib import ExitStack, chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class OperatingPoints(unittest.TestCase):
    def test_absolute_panel_intervals_weight_songs_and_preserve_locked_variant_counts(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import e0_focus_v34 as worker
        members = {}
        for source in range(32):
            for variant in range(7):
                dark = (17<=source<27 and variant<2) or (source==27 and variant==0)
                members[source,variant] = dict(source_id=f'{source:02}',vocal_label='vocal' if source<17 else 'instrumental',
                                               hidden_clipping=[False],types=['dark' if dark else 'noise'])
        spec = dict(rows=members,e0_candidate_family='IAD_PLABELS_VSTEM_SONIC',panel_source_means=[])
        _,vocal,focus = worker.population(members)
        for label,keys in [('FOCUS_union',focus),('vocal_panel',vocal)]:
            counts = Counter(members[k]['source_id'] for k in keys)
            for arm in worker.operating_grid(spec):
                for metric in worker.METRICS:
                    for sid,n in counts.items():
                        spec['panel_source_means'].append(dict(scope=label,arm=arm,metric=metric,source_id=sid,
                                                             n_eligible=n,n_variants=n,complete='True',value=int(sid)))
        with patch.object(worker,'DRAWS',37):
            actual = worker.absolute_panel_scores(spec)
            self.assertEqual(len(actual),30)
            for label,n,pairs in [('FOCUS_union',28,140),('vocal_panel',17,119)]:
                selected = [r for r in actual if r['label']==label]
                self.assertEqual(len(selected),15)
                indices = np.random.default_rng(worker.SEED).integers(n,size=(37,n))
                expected = np.quantile(indices.mean(axis=1),[.025,.975])
                for row in selected:
                    self.assertEqual((row['reference'],row['n'],row['n_pairs'],row['mean']),('ABSOLUTE',n,pairs,(n-1)/2))
                    np.testing.assert_allclose([row['lo'],row['hi']],expected)
            first = spec['panel_source_means'].pop()
            with self.assertRaisesRegex(ValueError,'Missing source'):
                worker.absolute_panel_scores(spec)
            spec['panel_source_means'].extend([first,first])
            with self.assertRaisesRegex(ValueError,'Duplicate'):
                worker.absolute_panel_scores(spec)

    @classmethod
    def setUpClass(cls):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import operating_points_v35
        cls.worker = operating_points_v35

    def test_combined_profile_returns_all_masks_and_reuses_the_focus_fad_draws(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]),TemporaryDirectory() as temp,ExitStack() as stack:
            import devfit32_fad_v34 as fad
            import devfit32_tables_v34 as tables
            import e3_comparisons_v34 as comparisons
            import frozen_operating_k4_v35 as k4
            import refresh_devfit32_v34 as refresh
            worker=self.worker
            spec=dict(lock='fixture',grid_points=16,focus_pin='0096927e2665a03bf21786d93b3a0c1c21c72ce6',
                      e0_candidate_family=worker.PROMPT_VOCAL,rows={},data=[],analysis_files={},batches=[],
                      baseline=['S','X','Cv_FLOAT','M1','DFT0_SONIC'],expected=[],run_e3=True,run_fad=True,
                      round_two_profile=True,round_two_inputs=True,operating_panels=['FOCUS_union','DEV_FIT32','vocal_panel'],
                      type_margins={k:.01 for k in worker.TYPE_ENDPOINTS},metrics=['mel_ssim','mmsnr','lsd','kl','pq','visqol'])
            targets=worker.operating_grid(spec)
            frozen=targets[2]
            spec['frozen_quality_k4']=dict(arm=frozen,weight=.5,checkpoint_sha256='fixture',freeze_commit='fixture')
            coordinates=dict(comparisons.BLEND_ALPHA)
            coordinates.update(C=1.,M1=.2,Cv_FLOAT=.4,DFT0_SONIC=.55)
            for i,(a,b) in enumerate(zip(worker.operating_grid({}),targets)):
                coordinates[a]=coordinates[b]=.4+.08*i
            vec={}
            for i in range(32):
                for j in range(7):
                    k=f'{i:02}-{j}'
                    label=f'noise{(7*i+j)%15}'
                    if (17<=i<25 and j==0) or (i==17 and j==1):label='xband'
                    if 25<=i<28 and j<4:label='dark'
                    if i<2 and j==0:label=('comp','volume')[i]
                    spec['rows'][k]=dict(source_id=f'{i:02}',vocal_label='vocal' if i<17 else 'instrumental',
                                         hidden_clipping=[False],types=[label],groups=[f'group{(i+j)%5}'])
                    clean=np.array([i/32.,(i%5)/5.,(i%2)/2.])
                    for arm,x in coordinates.items():
                        v=dict(pq=x,mel_ssim=.35+x*.1+j/100,mmsnr=3+x+j/10,visqol=3+x/5,lsd=.2,kl=.001)
                        v[worker.TYPE_ENDPOINTS.get(label,'attr.'+label+'.abs_error_after')]=.01+x/100
                        spec['data'].append([k,arm,v])
                        vec[k,arm]=clean if arm=='C' else clean+[x/10,j/100,(i%3)/100]
                    if i<4:
                        spec['data'].append([k,'DFT0_ORACLE',{'pq':.5}])
            reps=5
            def draws(n):
                return np.random.default_rng(20261120).integers(n,size=(reps,n))
            for module in (tables,comparisons,worker):
                stack.enter_context(patch.object(module,'draws',draws))
            for module,name in ((worker,'DRAWS'),(k4,'DRAWS'),(fad,'BOOTSTRAP_DRAWS')):
                stack.enter_context(patch.object(module,name,reps))
            stack.enter_context(patch.object(refresh,'read_prior_clap',return_value=vec))
            stack.enter_context(patch.object(worker,'fad_guard',side_effect=AssertionError('Repeated FOCUS FAD')))
            # Two terminal component checkpoints hold different observations of the frozen arm.
            saved={k:v.pop('visqol') for k,arm,v in spec['data'] if arm==frozen and k in ('00-0','00-1')}
            for key,value in saved.items():
                ref='fixture/quality-'+key
                folder=Path(temp)/'input'/ref.split('/')[1]/'batch_v34'
                folder.mkdir(parents=True)
                (folder/'result.json').write_text(json.dumps(dict(status='COMPLETE',requested=1,complete=1,
                    split_lock=spec['lock'],plan_id='same-quality-plan')))
                (folder/'scores.jsonl').write_text(json.dumps(dict(row_id=key,arm=frozen,source_id='00',component='visqol',
                    plan_id='same-quality-plan',values=dict(visqol=value)))+'\n')
                spec['batches'].append(ref)
            spec['expected_batch_plans']=dict.fromkeys(spec['batches'],'same-quality-plan')
            out=Path(temp)/'tables'
            working=Path(temp)/'working'
            working.mkdir()
            with chdir(working):
                refresh.main(spec,out)
            def read(name):
                with (out/(name+'.csv')).open() as f:return list(csv.DictReader(f))
            by_type=[r for r in read('iad_by_type_private') if r['arm']==frozen and r['metric']=='visqol']
            self.assertEqual(len({r['label'] for r in by_type if r['stratum']=='type'}),19)
            self.assertEqual(len({r['label'] for r in by_type if r['stratum']=='group'}),5)
            self.assertEqual({r['arm'] for r in read('e3_paired')},set(targets))
            self.assertEqual({r['arm'] for r in read('e3_type_errors')},set(targets))
            contrasts=[r for r in read('fad32') if r['arm'] in targets and r['reference']=='S']
            self.assertEqual(len(contrasts),15)
            self.assertEqual({(r['scope'],r['n_sources'],r['n_pairs']) for r in contrasts},
                             {('FOCUS_union','28','140'),('DEV_FIT32','32','224'),('vocal_panel','17','119')})
            focus,=(r for r in contrasts if r['arm']==frozen and r['scope']=='FOCUS_union')
            guard,=(r for r in read('operating_guards') if r['arm']==frozen and r['metric']=='fad_clap')
            self.assertEqual((focus['mean'],focus['lo'],focus['hi']),(guard['delta'],guard['lo'],guard['hi']))
            self.assertEqual([r['k4_status'] for r in read('frozen_quality_k4')],['MATCH','MATCH'])
            self.assertEqual(len(read('operating_points')),12)
            self.assertTrue(read('round_two_source_arm_metric'))
            self.assertTrue(read('round_two_xband_variants'))
            # A quality release may contain just one of the two ablations.
            control = worker.ABLATIONS[1]
            added = []
            for key,arm,values in spec['data']:
                if arm in targets:
                    name = arm.replace(worker.PROMPT_VOCAL,control)
                    added.append([key,name,dict(values)])
                    vec[key,name] = vec[key,arm] + .03
            ablation = dict(spec,analysis_files={},round_two_profile=False,ablation_contrasts=True,
                            ablation_fad_k4=spec['frozen_quality_k4'],data=[*spec['data'],*added])
            out = Path(temp)/'ablation'
            with chdir(working):
                refresh.main(ablation,out)
            control_fad = [r for r in read('fad32') if r['arm']==frozen and r['reference']==control+'_w0500']
            self.assertEqual({(r['scope'],r['n_sources'],r['n_pairs']) for r in control_fad},
                             {('DEV_FIT32','32','224'),('FOCUS_union','28','140'),('vocal_panel','17','119')})
            checked = read('frozen_ablation_fad_k4')
            self.assertEqual(len(checked),6)
            present = [r for r in checked if r['reference']==control+'_w0500']
            self.assertEqual({(r['scope'],r['k4_status']) for r in present},
                             {(r['scope'],'MATCH') for r in control_fad})
            for r in checked:
                if r['reference']!=control+'_w0500':
                    self.assertEqual((r['n_sources'],r['draws'],r['mean'],r['k4_status']),('0','0','','PENDING_QUALITY'))
            published = read('fad32')
            changed, = [r for r in published if r['scope']=='FOCUS_union' and r['arm']==frozen and r['reference']==control+'_w0500']
            changed['hi'] = float(changed['hi'])+.01
            k4.verify_ablation_fad(spec['frozen_quality_k4'],spec['rows'],vec,published,out)
            reviewed = [r for r in read('frozen_ablation_fad_k4') if r['k4_status']=='REVIEW']
            self.assertEqual([(r['scope'],r['reference']) for r in reviewed],[('FOCUS_union',control+'_w0500')])
            self.assertEqual(len({r['label'] for r in read('iad_by_type_private') if r['arm']==control+'_w0500'
                                  and r['metric']=='visqol' and r['stratum']=='type'}),19)

    def test_partial_panel_fad_guard_keeps_observed_coverage(self):
        worker=self.worker
        prefix=dict(scope='FOCUS_union',arm='candidate',seed=worker.SEED)
        groups=[['a','b'],['c'],['d']]
        base=dict(prefix,reference='S',target_sources=3,target_pairs=4,n_sources=2,n_pairs=3,draws=0,
                  design='paired_variants_equal_source',mean=None,lo=None,hi=None,status='INSUFFICIENT_COMPLETE_SOURCES')
        guard=worker.panel_fad_guard(prefix,groups,base)
        self.assertEqual((guard['status'],guard['n_sources'],guard['n_pairs'],guard['supported_draws']),('MISSING',2,3,0))
        self.assertIsNone(guard['point_pass'])
        for override in (dict(reference='X'),dict(target_pairs=5),dict(draws=10),dict(status='COMPLETE'),dict(mean=.01)):
            with self.assertRaises(ValueError):
                worker.panel_fad_guard(prefix,groups,dict(base,**override))

    def test_round_two_uses_each_control_curve_and_exports_original_xband_weights(self):
        from e3_comparisons_v34 import ABLATIONS, PROMPT_VOCAL, STRENGTHS, practical_references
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
                for i,strength in enumerate(STRENGTHS):
                    scores[key,f'{PROMPT_VOCAL}_w{strength:04d}'] = dict(common,pq=1.,mel_ssim=5.,mmsnr=10.)
                    arm = f'{first}_w{strength:04d}'
                    if (source,j,strength) != (0,0,500):
                        scores[key,arm] = dict(common,pq=(0.,2.,0.,1.,0.)[i],
                                               mel_ssim=(0.,4.,0.,4.,0.)[i],mmsnr=(0.,0.,14.,1.,0.)[i])
                    values = dict(common,pq=3.,mel_ssim=2.,mmsnr=1.)
                    if (source,j,strength)==(17,1,250): del values['visqol']
                    scores[key,f'{second}_w{strength:04d}'] = values
                scores[key,'IAD_SONIC_w0250'] = dict(common,pq=1.,mel_ssim=4.,mmsnr=8.)
                aliases[key,first+'_w0000'] = 'IAD_SONIC_w0000'
                scores[key,'IAD_SONIC_w0000'] = scores.pop((key,first+'_w0000'))
        def read(path):
            with path.open() as stream:
                return list(csv.DictReader(stream))
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with TemporaryDirectory() as tmp, patch.object(sys,'path',[str(modules),*sys.path]):
            from refresh_devfit32_v34 import main as refresh
            work = Path(tmp)/'working'
            work.mkdir()
            root = work/'tables'
            batch = Path(tmp)/'input/control/batch_v34'
            batch.mkdir(parents=True)
            (batch/'scores.jsonl').write_text('')
            (batch/'result.json').write_text(json.dumps(dict(status='COMPLETE',requested=0,complete=0,
                plan_id='alias-only',split_lock='fixture',pcm_aliases=[[k,a,v] for (k,a),v in aliases.items()])))
            spec = dict(rows=members,data=[[k,a,v] for (k,a),v in scores.items()],lock='fixture',analysis_files={},
                        batches=['fixture/control'],ablation_contrasts=True,e0_candidate_family=PROMPT_VOCAL,
                        grid_points=16,focus_pin='0096927e2665a03bf21786d93b3a0c1c21c72ce6')
            def sample_sources(n):
                return np.random.default_rng(23).integers(n,size=(8,n))
            with chdir(work), patch('e3_comparisons_v34.draws',sample_sources):
                refresh(spec,root)
            self.assertEqual({p.name for p in root.iterdir()}, {'round_two_source_arm_metric.csv',
                             'round_two_xband_variants.csv','e3_paired.csv','e3_type_errors.csv'})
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
            self.assertEqual((matched['joint_wins'],matched['joint_supported_draws'],matched['draws']),('8','8','8'))
            self.assertEqual(paired[second+'_AT_MATCHED_PQ','mel_ssim']['supported_draws'],'0')
            unsupported = paired[second+'_AT_MATCHED_PQ','mel_ssim']
            self.assertEqual((unsupported['joint_wins'],unsupported['joint_supported_draws'],unsupported['draws']),('0','0','8'))
            self.assertEqual(json.loads(paired[second+'_AT_MATCHED_PQ','mel_ssim']['mean_control_crossings']),[])
            one_control = dict(spec,analysis_files={},data=[r for r in spec['data'] if not r[1].startswith(second+'_w')])
            with chdir(work), patch('e3_comparisons_v34.draws',sample_sources):
                refresh(one_control,work/'first')
            single = {r['reference']:r for r in read(work/'first/e3_paired.csv')
                      if r['scope']=='FOCUS_union' and r['arm']==target and r['metric']=='mmsnr'}
            self.assertEqual(single[first+'_AT_MATCHED_PQ'],matched)
            self.assertNotIn(second+'_AT_MATCHED_PQ',single)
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
