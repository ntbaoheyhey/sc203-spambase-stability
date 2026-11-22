import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class FrozenOperatingK4(unittest.TestCase):
    def test_visqol_adjustment_uses_highest_control_and_paired_supported_draws(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import frozen_operating_k4_v35 as worker
        grid = [f'control_w{w:04d}' for w in (0,250,500,750,1000)]
        means = np.zeros((4,6,2))
        means[:,1:,0] = [0,2,0,2,0]
        means[:,1:,1] = [2.,2.4,2.,3.,2.]
        means[:,0] = [[2,4.],[1,3.4],[2,2.8],[3,4.4]]
        prefix = dict(scope='FOCUS_union',control='no-vocal',arm='full_w0500',n_sources=3,n_pairs=6,seed=worker.SEED,draws=3)
        common = dict(prefix,metric='visqol',unit='MOS-LQO',target_w=.5,target_panel_pq=2.)
        report = dict(commit='pin',rows=[
            dict(common,comparison='same_w',control_w=.5,delta=2.,lo=.83,hi=2.35),
            dict(common,comparison='matched_panel_pq',control_w=.75,delta=1.,lo=-.1725,hi=.8725,
                 supported_draws=2,missing_crossings=1,favorable_draws=1,match_minus_fixed=-1.,
                 match_minus_fixed_lo=-.9875,match_minus_fixed_hi=-.5125)])
        row, = worker.spectral_adjustment_rows(means,grid,prefix,report,metrics=('visqol',))
        self.assertEqual((row['k4_status'],row['control_w'],row['favorable_draws']),('MATCH',.75,1))
        report['rows'][1]['match_minus_fixed_hi'] = 0.
        changed, = worker.spectral_adjustment_rows(means,grid,prefix,report,metrics=('visqol',))
        self.assertEqual(changed['k4_status'],'REVIEW')

    def test_spectral_shift_uses_each_metrics_lowest_crossing_and_paired_draw_intervals(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import frozen_operating_k4_v35 as worker
            grid = [f'control_w{w:04d}' for w in (0,250,500,750,1000)]
            means = np.zeros((4,6,3))
            means[:,1:,0] = [0,2,0,2,0]
            means[:,1:,1] = [4,1,4,2,4]
            means[:,1:,2] = [9,8,9,5,9]
            means[:,0] = [[2,3,7],[1,8,11],[2,.5,4],[3,11,14]]
            prefix = dict(scope='FOCUS_union',control='no-vocal',arm='full_w0500',n_sources=3,n_pairs=6,
                          seed=worker.SEED,draws=3)
            report = dict(commit='c2',rows=[])
            for metric,unit,w,point,limits,shift in [
                ('kl','raw_KL',.25,[-1.,2.],[-3.125,6.85,-.35,5.35],[3.,1.5375,2.9625]),
                ('lsd','dB',.75,[-2.,2.],[-4.65,4.85,-.875,3.875],[4.,2.05,3.95])]:
                common = dict(prefix,metric=metric,unit=unit,target_w=.5,target_panel_pq=2.)
                report['rows'].append(dict(common,comparison='same_w',control_w=.5,delta=point[0],lo=limits[0],hi=limits[1]))
                report['rows'].append(dict(common,comparison='matched_panel_pq',control_w=w,delta=point[1],lo=limits[2],hi=limits[3],
                                           supported_draws=2,missing_crossings=1,favorable_draws=1,match_minus_fixed=shift[0],
                                           match_minus_fixed_lo=shift[1],match_minus_fixed_hi=shift[2]))
            rows = worker.spectral_adjustment_rows(means,grid,prefix,report)
            self.assertEqual([r['k4_status'] for r in rows], ['MATCH','MATCH'])
            self.assertEqual([r['control_w'] for r in rows], [.25,.75])

            report['rows'][1]['match_minus_fixed_hi'] += .1
            self.assertEqual([r['k4_status'] for r in worker.spectral_adjustment_rows(means,grid,prefix,report)],
                             ['REVIEW','MATCH'])
            report['rows'][1]['match_minus_fixed_hi'] -= .1
            means[0,0,0] = 3.
            for r in report['rows']:
                r['target_panel_pq'] = 3.
                if r['comparison']=='matched_panel_pq':
                    r.update(control_w=None,delta=None,match_minus_fixed=None)
            missing = worker.spectral_adjustment_rows(means,grid,prefix,report)
            self.assertTrue(all(r['k4_status']=='MATCH' and not r['point_supported'] for r in missing))

    def test_spectral_panel_averages_variants_inside_songs_with_the_requested_metric_order(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import blend_k4_v34 as blend
        members = {k:dict(source_id=s) for k,s in [('x','a'),('y','a'),('z','b')]}
        raw = {(k,'target'):dict(pq=v,kl=2*v,lsd=3*v) for k,v in [('x',0.),('y',4.),('z',10.)]}
        with patch.object(blend,'DRAWS',3):
            grouped,n = blend.panel_means(members,members,raw,[],candidates=['target'],metrics=('pq','kl','lsd'))
        self.assertEqual(n,2)
        np.testing.assert_allclose(grouped[0,0],[6.,12.,18.])

    def test_identical_totals_cannot_hide_swapped_song_signs(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            from frozen_operating_k4_v35 import verify_source_counts
        target='full_w0500'
        grid=[f'control_w{w:04d}' for w in (0,250,500,750,1000)]
        raw,members,old={},{},[]
        for i in range(28):
            sid=f's{i:02d}'
            mel,lsd=(6.,3.) if i%2==0 else (1.,2.)
            for variant in range(5):
                key=f'{sid}-{variant}';members[key]={'source_id':sid}
                raw[key,target]=dict(pq=1.,mel_ssim=mel,mmsnr=4.,lsd=lsd)
                for arm,pq in zip(grid,(0,2,0,2,0)):
                    raw[key,arm]=dict(pq=pq,mel_ssim=4.,mmsnr=3.,lsd=2.5)
            old.append(dict(source_id=sid,n_variants=5,delta_mel_ssim=mel-4,delta_mmsnr=1.,delta_lsd=lsd-2.5,
                            control_w_mel_ssim=.125,control_w_mmsnr=.125,control_w_lsd=.125))
        report=dict(commit='pin',controls={'control':dict(rows=old,target_pq=1.,both=14,lower_lsd=14)})
        checked=verify_source_counts(raw,members,members,target,grid,report)
        self.assertEqual((checked['both_higher_sources'],checked['lower_lsd_sources'],checked['k4_status']),(14,14,'MATCH'))
        old[0]['delta_mel_ssim'],old[1]['delta_mel_ssim']=old[1]['delta_mel_ssim'],old[0]['delta_mel_ssim']
        changed=verify_source_counts(raw,members,members,target,grid,report)
        self.assertEqual((changed['sign_mismatched_sources'],changed['k4_status']),(2,'REVIEW'))

    def test_song_signs_use_endpoint_specific_panel_crossings(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            from frozen_operating_k4_v35 import song_differences_at_panel_pq
        values=np.zeros((2,6,4))
        values[:,0,:]=[[.5,14,7,4],[1.5,7,12,1]]
        values[:,1:,0]=[0,2,0,2,0]
        values[:,1:3,1]=[[12,12],[8,8]]
        values[:,3:5,2]=[[6,6],[12,12]]
        values[:,1:,3]=[8,4,0,8,8]
        pq,w,delta=song_differences_at_panel_pq(values)
        self.assertEqual(pq,1.)
        np.testing.assert_allclose(w,[.125,.625,.375])
        np.testing.assert_allclose(delta,[[2,1,2],[-1,0,-1]])
        self.assertEqual(int((delta[:,:2]>0).all(axis=1).sum()),1)
        self.assertEqual(int((delta[:,2]<0).sum()),1)
        values[:,0,0]=4.
        self.assertEqual(song_differences_at_panel_pq(values),(4.,None,None))

    def test_fixed_attributes_pair_by_source_within_each_locked_mask(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import frozen_operating_k4_v35 as k4
            import scalar_k4_v34 as scalar
        metrics={label:f'attr.{label}.abs_error_after' for label in ('dark','comp','volume')}
        metrics['xband']='attr.xband.cosine_abs_error_after'
        samples={'dark':(8,8),'xband':(8,9),'comp':(5,7),'volume':(17,18)}
        members={}
        for label,(n,count) in samples.items():
            for i in range(count):
                members[f'{label}-{i}']=dict(source_id=f's{i%n:02d}',types=[label],hidden_clipping=[False],vocal_label='instrumental')
        for i in range(98):
            members[f'mix-{i}']=dict(source_id=f's{i%28:02d}',types=['dark','volume'],hidden_clipping=[False],vocal_label='vocal')
        members['hidden']=dict(source_id='extra',types=['xband'],hidden_clipping=[True],vocal_label='instrumental')
        target='full_w0500'
        two=['no_prompt','no_stem']
        raw={};reports={'attr':[],'kl':[]}
        for family,offset in [('full',0),('no_prompt',-1),('no_stem',2)]:
            raw[family]={(k,family+'_w0500'):{m:(i+offset if family=='full' else offset) for m in ['kl',*metrics.values()]}
                         for i,k in enumerate(members)}
        for family in two:
            ref=family+'_w0500'
            for label,metric in [*metrics.items(),('','kl')]:
                groups={}
                for k,item in members.items():
                    if k=='hidden' or (label and item['types']!=[label]):continue
                    groups.setdefault(item['source_id'],[]).append(raw['full'][k,target][metric]-raw[family][k,ref][metric])
                delta=np.array([np.mean(groups[sid]) for sid in sorted(groups)])
                boot=np.random.default_rng(scalar.SEED).choice(delta,(scalar.DRAWS,len(delta))).mean(axis=1)
                lo,hi=np.quantile(boot,[.025,.975])
                row=dict(scope='locked_single' if label else 'FOCUS_union',label=label,metric=metric,reference=ref,arm=target,
                         n_sources=len(groups),n_pairs=sum(map(len,groups.values())),draws=scalar.DRAWS,seed=scalar.SEED,lo=lo,hi=hi)
                row['delta_error' if label else 'mean_delta']=delta.mean()
                reports['attr' if label else 'kl'].append(row)
        plan=dict(arm=target,batch='full',batch_arms=[target],plan_id='full',limits={m:{'label':l} for l,m in metrics.items()},
                  checkpoint='ck',freeze_commit='freeze')
        spec=dict(members=members,lock='fit',published='paired',ablation_attributes_k4=plan,
                  controls=[dict(family=f,ref=f,plan_id=f) for f in two])
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            with (patch.object(scalar,'read_component_batch',side_effect=lambda root,ref,*a,**k:raw[ref]),
                  patch.object(scalar,'mounted',side_effect=lambda root,ref,path:path),
                  patch.object(scalar,'read_table',side_effect=lambda path:reports['attr' if 'type_errors' in path else 'kl'])):
                k4.verify_ablation_attributes(spec,out,out)
            with (out/'frozen_ablation_attributes_k4.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),10)
        self.assertTrue(all(r['k4_status']=='MATCH' for r in rows))

    def test_locked_type_check_distinguishes_a_winning_plateau_endpoint_and_a_tie(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            from frozen_operating_k4_v35 import endpoint_crossing_check
        curve = np.array([[0.,0.,0.],[1.,2.,1.],[1.,3.,1.],[0.,0.,0.],[1.,3.,.5]])
        plateau = dict(w_lo=.25,w_hi=.5,fidelity_at_w_lo=2.,fidelity_at_w_hi=3.,attains_maximum=True)
        isolated = dict(w_lo=1.,w_hi=1.,fidelity_at_w_lo=3.,fidelity_at_w_hi=3.,attains_maximum=True)
        best,same,errors = endpoint_crossing_check(1.,curve,1,[isolated,plateau])
        self.assertEqual(best,[(.5,.5),(1.,1.)])
        self.assertTrue(same)
        self.assertEqual(max(errors),0.)
        plateau.update(fidelity_at_w_lo=1.,fidelity_at_w_hi=1.)
        isolated.update(fidelity_at_w_lo=.5,fidelity_at_w_hi=.5,attains_maximum=False)
        best,same,errors = endpoint_crossing_check(1.,curve,2,[plateau,isolated])
        self.assertEqual(best,[(.25,.5)])
        self.assertTrue(same)
        self.assertEqual(max(errors),0.)
        isolated['attains_maximum'] = True
        self.assertFalse(endpoint_crossing_check(1.,curve,2,[plateau,isolated])[1])
        self.assertEqual(endpoint_crossing_check(2.,curve,2,[]),([],True,[]))

    def test_ablation_point_outside_support_retains_conditional_draws_and_fixed_pq(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            from frozen_operating_k4_v35 import ablation_rows
        grid = [[0,4,0],[1,4,0],[0,0,4],[1,0,4],[0,0,0]]
        targets = [[2,5,5],[.5,5,5],[2,5,5],[.5,3,5]]
        means = np.array([[t,*grid] for t in targets])
        prefix = dict(arm='full_w0500',n_sources=2,n_pairs=3,seed=1,draws=3,coverage='FULL')
        ref = 'no_prompt_AT_MATCHED_PQ'
        matched = dict(prefix,status='OUTSIDE_SUPPORT',mean_delta=None,target_pq=2.,
                       supported_draws=2,undefined_draws=1,joint_wins=1)
        old = {(ref,'mel_ssim'):dict(matched,conditional_lo=-.95,conditional_hi=.95),
               (ref,'mmsnr'):dict(matched,conditional_lo=1.,conditional_hi=1.),
               ('no_prompt_w0500','pq'):dict(prefix,status='FULL',mean_delta=2.,lo=.5,hi=1.925)}
        rows = ablation_rows(means,prefix,'no_prompt',old)
        self.assertEqual([r['k4_status'] for r in rows],['MATCH']*3)
        self.assertEqual(rows[0]['mean_w_intervals'],'[]')
        old[ref,'mel_ssim']['joint_wins']=2
        self.assertEqual(ablation_rows(means,prefix,'no_prompt',old)[0]['k4_status'],'REVIEW')

    def test_e3_reference_uses_separate_fidelity_maxima_and_counts_unsupported_draws(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]),TemporaryDirectory() as temp:
            import blend_k4_v34 as blend
            import frozen_operating_k4_v35 as k4
            from scalar_k4_v34 import ARMS
            root=Path(temp)
            arm='prompt_w0500'
            members={}
            for i in range(28):
                for j in range(5):
                    members[f'{i:02}-{j}']=dict(source_id=f'{i:02}',types=['dark'],hidden_clipping=[False],vocal_label='vocal')
            for slug,arms in [('e3',ARMS),('prompt',[arm])]:
                folder=root/slug/'batch_v34'
                folder.mkdir(parents=True)
                with (folder/'scores.jsonl').open('w') as stream:
                    for key,member in members.items():
                        for i,name in enumerate(arms):
                            pq,mel,snr=(2.*(i%2),2.*i,8.-2*i) if slug=='e3' else (
                                .5 if int(member['source_id'])<14 else 3.5,7.25,7.25)
                            for component,values in [('pq',{'pq':pq}),('fast',dict(mel_ssim=mel,mmsnr=snr))]:
                                stream.write(json.dumps(dict(row_id=key,arm=name,source_id=member['source_id'],
                                    component=component,values=values,plan_id=slug))+'\n')
                count=2*len(arms)*len(members)
                (folder/'result.json').write_text(json.dumps(dict(status='COMPLETE',requested=count,complete=count,
                    split_lock='split',plan_id=slug,failures=[])))
            # The first and last segments maximize different endpoints. Both maxima are 8 - target PQ.
            draws=32
            sampled=np.random.default_rng(k4.SEED).integers(28,size=(draws,28))
            pq=.5+3*(sampled>=14).sum(axis=1)/28
            keep=pq<=2.
            lo,hi=np.percentile(pq[keep]-.75,[2.5,97.5])
            self.assertTrue(0<keep.sum()<draws)
            metric=dict(delta=1.25,conditional_lo=lo,conditional_hi=hi)
            old=dict(n_sources=28,n_pairs=140,seed=k4.SEED,draws=draws,target_pq=2.,
                     supported_draws=int(keep.sum()),missing_crossings=int((~keep).sum()),
                     joint_fidelity_wins=int((keep & (pq>.75)).sum()),mean_crossings_e3_w=[[.25,.25],[.75,.75]],
                     mel_ssim=metric,mmsnr=metric)
            spec=dict(lock='split',members=members,original='test/e3',e3_plan='e3',e3_grid=ARMS,
                      report_sha256='fixture',reported=old,frozen_e3_k4=dict(arm=arm,batch='test/prompt',batch_arms=[arm],
                      plan_id='prompt',freeze_commit='freeze',checkpoint='checkpoint',published_commit='source'))
            with patch.object(blend,'DRAWS',draws):
                for expected in ('MATCH','REVIEW'):
                    k4.verify_e3_reference(spec,root,root/'out')
                    with (root/'out/frozen_e3_reference_k4.csv').open() as f:
                        self.assertEqual([r['k4_status'] for r in csv.DictReader(f)],[expected]*2)
                    old['joint_fidelity_wins']-=1

    def test_same_weight_ablation_fad_removes_the_incomplete_source_only_from_affected_panels(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]), TemporaryDirectory() as temp:
            import frozen_operating_k4_v35 as k4
            from e3_comparisons_v34 import ABLATIONS, PROMPT_VOCAL
            arm = PROMPT_VOCAL+'_w0500'
            first,second = [name+'_w0500' for name in ABLATIONS]
            members,vec = {},{}
            for i in range(32):
                for j in range(7):
                    key = f'{i}-{j}'
                    included = (17<=i<27 and j<2) or (i==27 and j==0)
                    members[key] = dict(source_id=str(i),vocal_label='vocal' if i<17 else 'instrumental',
                                        types=['dark' if included else 'noise'],hidden_clipping=[False])
                    for name,offset in [('C',0.),(arm,.2),(first,.1),(second,.3)]:
                        if (i,j,name)!=(17,0,second):
                            vec[key,name] = np.array([i/32.,offset])
            published = []
            for scope,n,pairs,lost in [('DEV_FIT32',32,224,7),('FOCUS_union',28,140,2),('vocal_panel',17,119,0)]:
                for ref,delta in [(first,.03),(second,-.05)]:
                    missing = ref==second and lost>0
                    val = None if missing else delta
                    published.append(dict(scope=scope,arm=arm,reference=ref,design='paired_variants_equal_source',
                                          seed=k4.SEED,target_sources=n,target_pairs=pairs,n_sources=n-int(missing),
                                          n_pairs=pairs-lost if missing else pairs,draws=0 if missing else 4,
                                          status='INSUFFICIENT_COMPLETE_SOURCES' if missing else 'COMPLETE',
                                          mean=val,lo=val,hi=val))
            out = Path(temp)
            with patch.object(k4,'DRAWS',4):
                k4.verify_ablation_fad(dict(arm=arm),members,vec,published,out)
            with (out/'frozen_ablation_fad_k4.csv').open() as f: rows=list(csv.DictReader(f))
            pending = {(r['scope'],r['n_sources'],r['n_pairs']) for r in rows if r['k4_status']=='PENDING_QUALITY'}
            self.assertEqual(pending,{('DEV_FIT32','31','217'),('FOCUS_union','27','138')})
            self.assertEqual(sum(r['k4_status']=='MATCH' for r in rows),4)
            self.assertTrue(all(r['mean']=='' and r['draws']=='0' for r in rows if r['k4_status']=='PENDING_QUALITY'))

    def test_quality_k4_recomputes_weighted_fad_and_visqol_and_detects_missing_support(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]), TemporaryDirectory() as temp:
            import frozen_operating_k4_v35 as k4
            import operating_points_v35 as primary
            from e0_focus_v34 import write
            arm='candidate_w0500'
            rng=np.random.default_rng(19)
            members,scores,vectors,groups={},{},{},[]
            for i,n_pairs in enumerate([7]*17+[2]*10+[1]):
                sid=f'{i:02}'
                group=[sid+'-'+str(j) for j in range(n_pairs)]
                groups.append(group)
                clean=rng.normal(size=4)
                for key in group:
                    members[key]=dict(source_id=sid,types=['dark'],hidden_clipping=[False],vocal_label='vocal')
                    vectors[key,'C']=clean
                    for a in ('S',arm):
                        scores[key,a]={'visqol':float(rng.uniform(2,4))}
                        vectors[key,a]=clean+rng.normal(size=4)*.1
            n,number=len(groups),16
            draw=np.random.default_rng(k4.SEED).integers(n,size=(number,n))
            counts=np.asarray([np.bincount(row,minlength=n) for row in draw])
            out=Path(temp)
            prefix=dict(scope='FOCUS_union',arm=arm,seed=k4.SEED)
            with patch.object(k4,'DRAWS',number),patch.object(primary,'DRAWS',number):
                report=[primary.scalar_guard(prefix,arm,'S','visqol','lower',-.02,groups,scores,counts),
                        primary.fad_guard(prefix,arm,groups,vectors,counts,{})]
                write(out/'operating_guards.csv',report)
                k4.verify_quality({'arm':arm},members,scores,vectors,out)
                with (out/'frozen_quality_k4.csv').open() as f:
                    rows=list(csv.DictReader(f))
                self.assertEqual([(r['metric'],r['k4_status']) for r in rows],[('visqol','MATCH'),('fad_clap','MATCH')])
                report[0]['lo']+=.05
                write(out/'operating_guards.csv',report)
                del vectors[groups[-1][0],arm]
                k4.verify_quality({'arm':arm},members,scores,vectors,out)
                with (out/'frozen_quality_k4.csv').open() as f:
                    visqol,fad=csv.DictReader(f)
                self.assertEqual((visqol['k4_status'],fad['k4_status'],fad['n_sources']),('REVIEW','REVIEW','27'))

    def test_original_variants_recover_frozen_release_and_detect_changed_results(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import operating_points_v35 as primary
            import frozen_operating_k4_v35 as k4
        arm=primary.PROMPT_VOCAL+'_w0500'
        spec=dict(grid_points=16,e0_candidate_family=primary.PROMPT_VOCAL,
                  operating_panels=['FOCUS_union','DEV_FIT32','vocal_panel'],
                  type_margins={k:.01 for k in primary.TYPE_ENDPOINTS})
        grid=primary.blend_grid(spec)
        members,raw={},{}
        for i in range(32):
            for j in range(7):
                key=f'{i}-{j}'
                single=17<=i<28 and (j==0 or (j==1 and i<27))
                label=list(primary.TYPE_ENDPOINTS)[(i+j)%4] if single else 'noise'
                members[key]=dict(source_id=str(i),types=[label],vocal_label='vocal' if i<17 else 'instrumental',
                                  hidden_clipping=[False])
                base={'kl':.0001,**{m:.2 for m in primary.TYPE_ENDPOINTS.values()}}
                for knot,name in enumerate(grid):
                    raw[key,name]=dict(base,pq=2.*(knot%2),mel_ssim=knot/16,mmsnr=(16-knot)/4)
                raw[key,'DFT0_SONIC']=dict(base,pq=.75,mel_ssim=.5,mmsnr=1.)
                for name in primary.operating_grid(spec)[1:]:
                    raw[key,name]=dict(base,pq=1.+(i%2)/8,mel_ssim=1.,mmsnr=4.+j/16,kl=.0007)
                    raw[key,name][primary.TYPE_ENDPOINTS['xband']]=.22
        limits={m:dict(reference='S',label=k,margin=.01,direction='upper') for k,m in primary.TYPE_ENDPOINTS.items()}
        limits.update(pq=dict(reference='DFT0_SONIC',margin=-.05,direction='lower'),
                      kl=dict(reference='S',margin=.0002743315,direction='upper'))
        def read(path):
            with path.open() as f:return list(csv.DictReader(f))
        n_draws=64
        with TemporaryDirectory() as tmp, patch.object(k4,'DRAWS',n_draws), patch.object(primary,'DRAWS',n_draws), \
                patch.object(primary,'draws',lambda n:np.random.default_rng(20261120).integers(n,size=(n_draws,n))):
            root=Path(tmp)
            primary.summarize(dict(spec,rows=members),raw,{},root/'published')
            plan=dict(arm=arm,weight=.5,limits=limits,checkpoint='test',freeze_commit='freeze',published_commit='report')
            for field,table in [('points','points'),('roots','crossings'),('guards','guards')]:
                plan[field]=[r for r in read(root/'published'/f'operating_{table}.csv') if r['arm']==arm]
            k4.verify_frozen(plan,members,raw,grid,root/'k4')
            points=read(root/'k4/frozen_operating_k4.csv')
            guards=read(root/'k4/frozen_guard_k4.csv')
            self.assertEqual([r['k4_status'] for r in points],['MATCH']*3)
            self.assertEqual({r['scope']:r['n_pairs'] for r in points},
                             {'FOCUS_union':'140','DEV_FIT32':'224','vocal_panel':'119'})
            self.assertEqual(sum(r['k4_status']=='MATCH' for r in guards),6)
            self.assertEqual({r['metric'] for r in guards if r['k4_status']=='PENDING_QUALITY'},{'visqol','fad_clap'})
            self.assertEqual({r['metric'] for r in guards if r.get('point_pass')=='False'},
                             {'kl',primary.TYPE_ENDPOINTS['xband']})
            next(r for r in plan['points'] if r['scope']=='FOCUS_union')['joint_wins']='1234'
            next(r for r in plan['guards'] if r['metric']=='kl')['point_margin']='1'
            k4.verify_frozen(plan,members,raw,grid,root/'changed')
            self.assertEqual([r['scope'] for r in read(root/'changed/frozen_operating_k4.csv') if r['k4_status']=='REVIEW'],
                             ['FOCUS_union'])
            self.assertEqual([r['metric'] for r in read(root/'changed/frozen_guard_k4.csv') if r['k4_status']=='REVIEW'],
                             ['kl'])
