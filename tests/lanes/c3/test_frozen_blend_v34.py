import csv
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class FrozenBlend(unittest.TestCase):
    def setUp(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import e3_comparisons_v34 as compare
        self.compare=compare

    def test_nonuniform_grid_reports_all_roots_and_endpoint_specific_maxima(self):
        c=self.compare
        grid=c.blend_grid({'grid_points':16})
        np.testing.assert_allclose([c.BLEND_ALPHA[a] for a in grid],
                                   [0,.05,.10,.15,.20,.25,.30,.35,.40,.45,.50,.60,.70,.80,.90,1])
        np.testing.assert_equal(grid[1:5],['BLEND_A005','BLEND_01','BLEND_A015','BLEND_02'])
        means=np.zeros((1,17,3))
        means[0,0]=[1,5,10]
        means[0,2]=[2,4,2]
        means[0,3]=[0,0,10]
        means[0,1]=[0,6,0]
        means[0,-1]=[.5,7,8]
        gaps=c.matched_fidelity(means[:,:1,:][:,0],means[:,1:])[0]
        np.testing.assert_allclose(gaps,[0,4])
        rows=c.point_crossings({},means,grid,gaps)
        np.testing.assert_allclose([r['alpha_lo'] for r in rows],[.025,.075])
        self.assertEqual([r['strongest_mel_ssim'] for r in rows],[True,False])
        self.assertEqual([r['strongest_mmsnr'] for r in rows],[False,True])
        # A plateau above 0.5 uses the original tenth spacing and has no duplicate endpoint rows.
        means[0,1:,0]=0
        means[0,12:14,0]=1
        gaps=c.matched_fidelity(means[:,0],means[:,1:])[0]
        row,=c.point_crossings({},means,grid,gaps)
        self.assertEqual((row['status'],row['alpha_lo'],row['alpha_hi']),('PLATEAU',.6,.7))
        means[0,0,0]+=5e-13
        self.assertTrue(np.isnan(c.matched_fidelity(means[:,0],means[:,1:])).all())

    def test_vocal_gain_uses_the_closest_blend_at_each_separator_and_keeps_missing_draws(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from blend_k4_v34 import vocal_matched_gains
        # The two inner knots have equal PQ. Each separator can prefer a different end.
        panel = [[1.,-.3,-.3,-.3], [0.,-.9,-.8,-.7], [1.,-.4,-.7,-.8],
                 [1.,-.5,-.4,-.2], [2.,-.6,-.5,-.5]]
        means=np.array([panel,panel])
        means[1,0,0]=3.
        gaps,den,recovery,valid=vocal_matched_gains(means,np.array([[.1,.2,.3]]*2))
        np.testing.assert_array_equal(valid,[True,False])
        np.testing.assert_allclose(gaps[0],[.1,.1,-.1])
        np.testing.assert_allclose(den[0],[.8,.6,.4])
        np.testing.assert_allclose(recovery[0],[.125,1/6,-.25])
        self.assertTrue(np.isnan(recovery[1]).all())

    def test_joint_mix_stem_counts_keep_ties_missing_crossings_and_pairing(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from blend_k4_v34 import mix_stem_counts, vocal_matched_gains
        # A plateau gives the strongest Mel and SNR at opposite ends.
        mix = np.tile([[1.,4.,5.],[0.,0.,0.],[1.,1.,4.],[1.,3.,1.],[0.,0.,0.]],(5,1,1))
        stems = np.tile([[1.,-.5,-.5,-1.],[0.,-4.,-4.,-4.],[1.,-2.,-1.,-3.],
                         [1.,-1.,-3.,-2.],[0.,-4.,-4.,-4.]],(5,1,1))
        fixed = np.zeros((5,2))
        stems[1,0,1] = -1.       # Stem tie, mixture wins.
        fixed[2,0] = 5.          # DFT0 beats the mixture, stems win.
        mix[3,0,1] = 3.          # Mel tie and stem tie.
        stems[3,0,1] = -1.
        mix[4,0,0] = stems[4,0,0] = 2.  # Unmatched draw remains in the denominator.
        indices = np.repeat(np.arange(5)[:,None],5,axis=1)
        stem_gaps,_,_,ok = vocal_matched_gains(stems,np.zeros((5,3)))
        result = mix_stem_counts(mix,fixed,stems,indices,stem_gaps,ok)
        self.assertEqual([result[k] for k in ('both','mix_only','stem_only','neither')],[1,1,1,2])
        self.assertEqual([result[k] for k in ('mix_wins','stem_wins','both_supported','neither_supported')],[2,2,4,1])
        self.assertEqual(result['draw_mismatches'],0)
        # Equal marginal totals cannot establish which source draw the two events share.
        shifted = mix_stem_counts(mix,fixed,stems,indices,stem_gaps[[3,1,2,0,4]],ok)
        self.assertEqual((shifted['stem_wins'],shifted['both'],shifted['draw_mismatches']),(2,0,2))
        changed_support = ok.copy()
        changed_support[2] = False
        differing = mix_stem_counts(mix,fixed,stems,indices,stem_gaps,changed_support)
        self.assertEqual((differing['both_supported'],differing['mix_only_supported'],differing['draw_mismatches']),
                         (3,1,1))

    def test_focus_counts_and_paired_pq_covariance(self):
        c=self.compare
        members={'a':{'source_id':'s1'},'b':{'source_id':'s1'},'c':{'source_id':'s2'}}
        scores={}
        for i,key in enumerate(members):
            scores[key,'IAD_SONIC_w0000']={'pq':float(i+1)}
            scores[key,'DFT0_SONIC']={'pq':float(i)}
        focus={'a','c'}
        row=next(r for r in c.focus_source_rows(members,scores,focus,['S','X'])
                 if (r['source_id'],r['arm'],r['metric'])==('s1','IAD_SONIC_w0000','pq'))
        self.assertEqual((row['n_variants'],row['n_eligible'],row['value']),(1,1,1.))
        from src.lanes.c3.refresh_devfit32_v34 import apply_pcm_aliases
        scores['a','IAD_SHUFFLE_SONIC_w0250'] = {'pq':3.}
        scores['b','IAD_SHUFFLE_SONIC_w0250'] = {'pq':100.}
        scores['a','IAD_SONIC_w0000']['visqol'] = 3.6
        scores['b','IAD_SONIC_w0000']['visqol'] = 1.5
        alias = {(k,'IAD_SHUFFLE_SONIC_w0000'):'IAD_SONIC_w0000' for k in members}
        apply_pcm_aliases(alias,scores,{})
        shuffle = {(r['source_id'],r['arm']):r for r in c.focus_source_rows(members,scores,focus,['S','X'])
                   if r['arm'].startswith('IAD_SHUFFLE') and r['metric']=='pq'}
        self.assertEqual(len(shuffle),10)
        self.assertEqual(shuffle['s1','IAD_SHUFFLE_SONIC_w0000']['value'],1.)
        self.assertEqual(shuffle['s1','IAD_SHUFFLE_SONIC_w0250']['value'],3.)
        self.assertEqual(shuffle['s2','IAD_SHUFFLE_SONIC_w0250']['n_eligible'],0)
        visqol_rows = [r for r in c.focus_source_rows(members,scores,focus,['S','X'])
                       if r['metric']=='visqol']
        self.assertEqual(len(visqol_rows),2*15)
        quality = next(r for r in visqol_rows if r['source_id']=='s1' and r['arm']=='IAD_SHUFFLE_SONIC_w0000')
        self.assertEqual((quality['n_variants'],quality['n_eligible'],quality['value']),(1,1,3.6))
        candidate = 'IAD_PLABELS_VSTEM_SONIC_w0250'
        scores['a',candidate] = {'visqol':4.1}
        extra = [r for r in c.focus_source_rows(members,scores,focus,['S','X'])
                 if r['arm']==candidate and r['metric']=='visqol']
        self.assertEqual([(r['source_id'],r['value']) for r in extra],[('s1',4.1),('s2',None)])
        row=next(r for r in c.dft0_pq_covariances(members,scores,focus) if r['scope']=='FOCUS_union')
        self.assertEqual((row['n_sources'],row['n_pairs'],row['mean_delta'],row['sd_delta']),(2,2,1.,0.))
        self.assertEqual(row['covariance_e3_dft0'],2.)

    def test_both_controls_use_the_same_source_draws(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import joint_controls_v34 as joint
        grid=self.compare.blend_grid({})
        iad_s=[f'IAD_S_SONIC_w{w:04}' for w in (0,250,500,750,1000)]
        data=np.zeros((4,1+len(grid)+len(iad_s),3))
        for i in range(4):
            data[i,0]=[1.,6.,9.]
            data[i,1:1+len(grid),0]=np.linspace(0,2 if i in (0,1) else .5,len(grid))
            data[i,1:1+len(grid),1]=4.
            data[i,1+len(grid):,0]=np.linspace(0,2 if i in (0,2) else .5,len(iad_s))
            data[i,1+len(grid):,2]=8.
        plan=np.repeat(np.arange(4)[:,None],4,axis=1)
        with patch.object(joint,'draws',return_value=plan):
            rows,roots=joint.compare(data,grid,iad_s,{})
        for row,expected in zip(rows,[2.,1.]):
            self.assertEqual([row[k] for k in ('both','blend_only','iad_s_only','neither')],[1,1,1,1])
            self.assertEqual(row['mean_delta'],expected)
            self.assertEqual(row['conditional_lo'],expected)
            self.assertIsNone(row['lo'])
        self.assertEqual({r['parameter'] for r in roots},{'alpha','w'})

    def test_full_rule_keeps_adverse_kl_type_and_fad_signs(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from joint_power_v34 import planning_effects
        margins=np.array([.02,.0002743315,.01,.005,.01,.01,.02])
        # ViSQOL is candidate minus S. KL, four errors and FAD are S minus candidate.
        observed=np.array([.01,-.00031,0.,-.008,0.,0.,-.04])
        actual=np.array([.03,.4,.02,.1,-.025])
        scenarios=list(planning_effects(actual,-.025,observed,margins,plugin=False))
        self.assertEqual(len(scenarios),6)
        by_guard={p['guard_scenario']:d for p,d in scenarios if p['fidelity_scenario']=='ASSUMED_LARGE'}
        np.testing.assert_allclose(by_guard['ZERO'][5:],margins)
        self.assertAlmostEqual(by_guard['FIT_KL'][6],.0002743315-.00031)
        self.assertAlmostEqual(by_guard['FIT_KL'][8],.005)
        self.assertAlmostEqual(by_guard['FIT_ALL'][8],-.003)
        self.assertAlmostEqual(by_guard['FIT_ALL'][-1],-.02)
        (params,effects),=planning_effects(actual,-.025,observed,margins,plugin=True)
        self.assertEqual(params['assumed_raw_kl_minus_s'],.00031)
        self.assertEqual(params['assumed_xband_error_minus_s'],.008)
        np.testing.assert_allclose(effects[:5],[.03,.4,.02,.1,.025])

    def test_scalar_guard_bound_preserves_directions_and_requires_complete_visqol(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import joint_power_v34 as joint
        members, scores = {}, {}
        labels = list(joint.TYPE_ENDPOINTS)
        for i in range(28):
            label = labels[i % len(labels)]
            metric = joint.TYPE_ENDPOINTS[label]
            for j in range(5):
                key = f'{i}-{j}'
                members[key] = dict(source_id=str(i),vocal_label='vocal',types=[label],hidden_clipping=[False])
                scores[key,'DFT0_SONIC'] = dict(pq=5.)
                scores[key,'S'] = dict(kl=.01,visqol=4.,**{metric:.5})
                for strength in (0,250,500,750,1000):
                    record = dict(pq=5.,kl=.011,visqol=4.,**{metric:.5})
                    if (i,j,strength) == (0,0,1000):
                        del record['visqol']
                    scores[key,f'IAD_SONIC_w{strength:04d}'] = record
        with TemporaryDirectory() as tmp, patch.object(joint,'DRAWS',200):
            out = Path(tmp)
            (out/'focus_type_margins.csv').write_text('type,ni_margin\n'+''.join(k+',0.01\n' for k in labels))
            joint.scalar_guard_power(dict(rows=members),scores,out)
            with (out/'e0_scalar_guard_power.csv').open() as stream:
                rows = {(r['arm'],r['error_scenario']):r for r in csv.DictReader(stream)
                        if r['n_planned']=='128' and r['pq_scenario']=='ZERO'}
        zero = rows['IAD_SONIC_w0250','ZERO']
        self.assertEqual((zero['n_visqol_pairs'],zero['n_tests'],float(zero['power_upper_bound'])),('140','7',1.))
        kl = rows['IAD_SONIC_w0250','FIT_KL']
        self.assertAlmostEqual(float(kl['true_raw_kl_minus_s']),.001)
        self.assertEqual((float(kl['power_pq']),float(kl['power_pq_kl']),float(kl['power_upper_bound'])),(1.,0.,0.))
        missing = rows['IAD_SONIC_w1000','ZERO']
        self.assertEqual((missing['n_visqol_pairs'],missing['n_tests'],missing['power_visqol']),('139','6',''))

    def test_matched_null_keeps_undefined_draws_in_holm_and_mc_denominators(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            from joint_power_v34 import matched_null_result
        null = np.zeros((10000,2))
        trial = np.array([[1.,1.], [1.,0.], [np.nan,np.nan]])
        null[:61] = np.nan
        possible = matched_null_result(null,trial,np.zeros(2))
        self.assertFalse(possible['holm_impossible_from_support'])
        self.assertEqual((possible['null_missing'],possible['trial_missing']),(61,1))
        self.assertEqual((possible['holm_any_null_reject'],possible['holm_both_null_reject']),(2,1))
        self.assertEqual(possible['holm_any_rate'],2/3)
        null[61] = np.nan
        impossible = matched_null_result(null,trial,np.zeros(2))
        self.assertTrue(impossible['holm_impossible_from_support'])
        self.assertEqual(impossible['minimum_matched_p'],63/10001)
        self.assertEqual(impossible['holm_any_null_reject'],0)
        outside = matched_null_result(null,trial,np.full(2,np.nan))
        self.assertEqual(outside['status'],'ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT')
        self.assertNotIn('holm_any_rate',outside)

    def test_round_two_e0_uses_the_requested_family_even_when_e3_scores_exist(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import e0_focus_v34 as e0
            import joint_power_v34 as joint
        spec = dict(e0_candidate_family='IAD_PLABELS_VSTEM_SONIC', grid_points=16, rows={}, data=[])
        selected = e0.operating_grid(spec)
        original = e0.operating_grid({})
        pq = {arm:e0.BLEND_ALPHA[arm] for arm in e0.FROZEN_BLENDS}
        pq.update(dict.fromkeys(original, .2))
        pq.update(dict.fromkeys(selected, .8))
        pq['DFT0_SONIC'] = .45
        vectors = {}
        for source in range(28):
            count = 7 if source < 17 else (1 if source == 27 else 2)
            for variant in range(count):
                key = f'{source:02}-{variant}'
                spec['rows'][key] = dict(source_id=str(source), types=['dark'], hidden_clipping=[False],
                                         vocal_label='vocal' if source < 17 else 'instrumental')
                for arm, value in pq.items():
                    spec['data'].append([key, arm, dict(pq=value, mel_ssim=.1+value, mmsnr=2*value)])
                for arm in ('C','S',*original):
                    vectors[key,arm] = np.zeros(2)
        with TemporaryDirectory() as directory, patch.object(joint,'DRAWS',20):
            out = Path(directory)
            joint.calibrate_matched_null(spec,out)
            with (out/'matched_null_calibration.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual({r['arm'] for r in rows},set(selected))
            self.assertEqual(len(rows),75)
            for r in rows:
                expected = {'FIT_PLUGIN':.8,'ZERO':.45,'MINUS_0_025':.425}[r['pq_scenario']]
                self.assertAlmostEqual(float(r['target_pq']),expected)
            (out/'focus_type_margins.csv').write_text('type,ni_margin\n'+''.join(
                kind+',0.01\n' for kind in joint.TYPE_ENDPOINTS))
            joint.summarize(spec,vectors,out)
            with (out/'joint_power.csv').open() as f:
                missing = list(csv.DictReader(f))
        self.assertEqual({r['arm'] for r in missing},set(selected))
        self.assertTrue(all(r['missing_embedding_cells']=='140' for r in missing))

    def test_frozen_power_reproduces_every_scenario_for_the_selected_arm(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import e0_focus_v34 as e0
            import joint_power_v34 as joint
        spec=dict(e0_candidate_family='IAD_PLABELS_VSTEM_SONIC',grid_points=16,lock='split',focus_pin='focus',rows={},data=[])
        arm=e0.operating_grid(spec)[2]
        coordinates=dict(e0.BLEND_ALPHA)
        coordinates.update({arm:.62,'DFT0_SONIC':.58})
        vectors={}
        for i,n_pairs in enumerate([7]*17+[2]*10+[1]):
            for j in range(n_pairs):
                k=f'{i:02}-{j}'
                label=list(joint.TYPE_ENDPOINTS)[i%4]
                spec['rows'][k]=dict(source_id=f'{i:02}',types=[label],hidden_clipping=[False],vocal_label='vocal')
                clean=np.asarray([i/30,(i%4)/4])
                vectors[k,'C']=clean
                for a,pq in coordinates.items():
                    scores=dict(pq=pq,mel_ssim=.3+pq+i/1000,mmsnr=2*pq+j/100,visqol=3+pq/10,kl=.01)
                    if a==arm:
                        scores['mel_ssim']+=.1
                        scores['mmsnr']+=1.
                        scores['visqol']-=.25
                    scores[joint.TYPE_ENDPOINTS[label]]=.001+pq/1000
                    spec['data'].append([k,a,scores])
                    if a in ('S',arm):
                        vectors[k,a]=clean+np.asarray([pq/10,j/100])
        margins={k:.003 for k in joint.TYPE_ENDPOINTS}
        with TemporaryDirectory() as temp,patch.object(joint,'DRAWS',400),patch.object(joint,'PairedFAD') as model:
            model.return_value.point.return_value=0.
            out=Path(temp)
            margin_file=out/'focus_type_margins.csv'
            margin_file.write_text('type,ni_margin\n'+''.join(f'{k},{v}\n' for k,v in margins.items()))
            joint.summarize(spec,vectors,out)
            with (out/'joint_power.csv').open() as f:
                full=[r for r in csv.DictReader(f) if r['arm']==arm]
            frozen=dict(arm=arm,weight=.5,checkpoint_sha256='checkpoint',freeze_commit='freeze',type_margins=margins)
            margin_file.unlink()
            partial=out/'partial'
            partial.mkdir()
            scalar_data=[[key,a,{k:v for k,v in values.items() if k!='visqol'}] for key,a,values in spec['data']]
            joint.summarize(dict(spec,data=scalar_data,frozen_power=frozen,scalar_power_only=True),{},partial)
            self.assertFalse((partial/'joint_power.csv').exists())
            with (partial/'frozen_scalar_power.csv').open() as f:
                bounds=list(csv.DictReader(f))
            with (partial/'frozen_focus_covariance.csv').open() as f:
                self.assertEqual(len(list(csv.DictReader(f))),25)
            with (partial/'frozen_trial_covariance.csv').open() as f:
                trial_cov=list(csv.DictReader(f))
            self.assertEqual(len(trial_cov),15*55)
            self.assertTrue(all(r['common_draws']=='400' and r['trial_draws']=='400' for r in trial_cov))
            published=dict(commit='published-scalar-run',rows=list(reversed(bounds)))
            joint.summarize(dict(spec,frozen_power=frozen,published_scalar_power=published),vectors,out)
            with (out/'joint_power.csv').open() as f:
                selected=list(csv.DictReader(f))
            with (out/'frozen_focus_covariance.csv').open() as f:
                source_cov=list(csv.DictReader(f))
            self.assertEqual(len(source_cov),29)
            self.assertTrue(all(int(r['sd_ci_draws'])==10000 and r['sd_2_hi'] for r in source_cov))
        self.assertEqual(len(full),65)
        self.assertEqual(len(bounds),len(selected))
        for baseline,observed,bound in zip(full,selected,bounds,strict=True):
            self.assertTrue(all(observed.get(k)==v for k,v in baseline.items() if v))
            self.assertEqual(observed['checkpoint_sha256'],'checkpoint')
            self.assertEqual(observed['freeze_commit'],'freeze')
            self.assertEqual((observed['scalar_bound_check'],observed['scalar_bound_commit']),('MATCH','published-scalar-run'))
            self.assertEqual(observed['published_ten_test_passes'],bound['ten_test_passes'])
            self.assertEqual(observed['published_four_fidelity_passes'],bound['four_fidelity_passes'])
            self.assertAlmostEqual(int(observed['full_rule_passes'])/int(observed['draws']),float(observed['joint_power']))
            self.assertEqual(bound['excluded_tests'],'visqol,fad_clap')
            self.assertNotIn('joint_power',bound)
            for key in ('four_fidelity_passes','ten_test_passes','unsupported_fidelity_draws','n_pairs','n_sources_xband'):
                self.assertEqual(observed[key],bound[key])
            self.assertLessEqual(float(observed['joint_power']),float(bound['ten_test_upper_bound']))
        plugin=next(r for r in selected if r['fidelity_scenario']=='FIT_PLUGIN')
        self.assertEqual((plugin['four_fidelity_passes'],plugin['ten_test_passes'],float(plugin['joint_power'])),('400','400',0.))
        measured=dict(plugin,full_rule_passes=int(plugin['full_rule_passes']))
        previous=next(r for r in bounds if joint.scenario_key(r)==joint.scenario_key(measured))
        for changed in (dict(previous,ten_test_passes='399'),dict(previous,assumed_raw_kl_minus_s='.5')):
            self.assertEqual(joint.compare_scalar_bound(measured,changed)['scalar_bound_check'],'REVIEW')
        self.assertEqual(joint.compare_scalar_bound(dict(measured,full_rule_passes=401),previous)['scalar_bound_check'],'REVIEW')
        self.assertEqual(joint.compare_scalar_bound(measured,None)['scalar_bound_check'],'MISSING_PUBLISHED_SCENARIO')

    def test_conditioning_k4_keeps_all_crossings_and_counts_joint_signs(self):
        from src.lanes.c3.iad_s_k4_v34 import check_conditioning
        means=np.zeros((6,3,5,3))
        means[:,0,1]=[1.,5.,6.]
        means[:,1,:,1:]=[4.,3.]
        means[:,2,:,1:]=[2.,5.]
        alternating=[0.,2.,0.,2.,0.]
        for j in (1,2):
            means[:,j,:,0]=alternating
        means[2,2,:,0]=3.
        means[3,1,:,0]=3.
        means[4,1:,:,0]=3.
        means[5,0,1,2]=4.
        counts=dict(n_sources=2,n_pairs=14,draws=5,seed=20261120,both_supported=2,
                    iads_only=1,shuffle_only=1,neither=1,both_fidelities_positive=1)
        intervals='[[0.125,0.125],[0.375,0.375],[0.625,0.625],[0.875,0.875]]'
        reports=[dict(counts,scope='test',source_ids='a b',metric=m,target_pq=1.,smaller_gap=1.,
                      e3_minus_iads=a,e3_minus_shuffle=b,conditional_lo=lo,conditional_hi=hi,
                      iads_w_intervals=intervals,shuffle_w_intervals=intervals)
                 for m,a,b,lo,hi in [('mel_ssim',1.,3.,1.,1.),('mmsnr',3.,1.,-.95,.95)]]
        common=dict(scope='test',n_sources=2,n_pairs=14,draws=5,seed=20261120)
        rows=check_conditioning(means,common,['a','b'],dict(reported=reports,donor_request_sha256='fixture'))
        self.assertEqual([r['k4_status'] for r in rows],['MATCH','MATCH'])
        quality = dict(reports[0],metric='visqol',target_visqol=5.,positive_draws=2)
        del quality['source_ids'], quality['both_fidelities_positive']
        checked, = check_conditioning(means[:,:,:,:2],common,['a','b'],
                                      dict(reported=[quality],donor_request_sha256='fixture'),('visqol',))
        self.assertEqual((checked['k4_status'],checked['both_supported'],checked['positive_draws']),
                         ('MATCH',2,2))

    def test_dft0_reference_uses_complete_sources_after_each_mask(self):
        with patch.object(sys,'path',[str(Path(__file__).resolve().parents[3]/'src/lanes/c3'),*sys.path]):
            import e0_focus_v34 as e0
        members={k:dict(source_id=k[0],types=['dark']) for k in ('a0','a1','b0')}
        data=[[k,a,{'pq':v,'mel_ssim':v/10,'mmsnr':v}] for k in members for a,v in [('S',1.),('X',2.),('DFT0_SONIC',3.)]
              if (k,a)!=('a0','DFT0_SONIC')]
        spec=dict(rows=members,data=data,expected=['S','X','DFT0_SONIC'],pq_repeats=[])
        with TemporaryDirectory() as tmp, patch.object(e0,'population',return_value=(set(members),set(),{'a1','b0'})):
            e0.main(spec,Path(tmp))
            with (Path(tmp)/'focus_planning.csv').open() as f:
                self.assertTrue(any(r['variance_proxy']=='X-S' and r['n_fit']=='2' for r in csv.DictReader(f)))
            with (Path(tmp)/'focus_scores.csv').open() as f:
                paired={r['label']:r for r in csv.DictReader(f)
                        if r['stratum']=='population' and r['arm']=='DFT0_SONIC' and r['reference']=='X' and r['metric']=='pq'}
            self.assertEqual((paired['DEV_FIT32']['n'],paired['DEV_FIT32']['n_pairs']),('1','1'))
            self.assertEqual((paired['FOCUS_union']['n'],paired['FOCUS_union']['n_pairs']),('2','2'))
            self.assertEqual(float(paired['FOCUS_union']['lo']),1.)
