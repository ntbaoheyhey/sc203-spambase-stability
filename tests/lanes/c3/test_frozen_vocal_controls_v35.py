import csv
import json
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class FrozenVocal(unittest.TestCase):
    def test_joint_ablation_uses_shared_draws_and_the_closest_control_per_separator(self):
        modules = Path(__file__).resolve().parents[3] / 'src/lanes/c3'
        first = np.array([[.2,.5,.3], [.1,.4,.3], [.9,.8,.7], [np.nan]*3, [.5,-.5,.4], [np.nan]*3])
        second = np.array([[.7,.2,.6], [.6,.2,.5], [np.nan]*3, [.8,.8,.8], [.4,.4,.1], [np.nan]*3])
        masks = {}
        for control,ratios in [('no-prompt',first),('no-vocal',second)]:
            supported = np.isfinite(ratios[1:]).all(axis=1)
            closer = supported & (ratios[1:]>0).all(axis=1)
            masks[control] = {'matched_pq':(supported,closer,ratios)}
        common = dict(n_sources=2,n_pairs=2,draws=5,seed=20261120,target_mix_pq=1.)
        counts = dict(common,first_control='no-prompt',second_control='no-vocal',supported_draws=2,missing_draws=3,
                      all_three_closer_draws=1,draws_first_only=1,draws_second_only=1,draws_both=2,draws_neither=1)
        with patch.object(sys, 'path', [str(modules), *sys.path]):
            import frozen_vocal_controls_v35 as worker
            reports = []
            joint_values = np.array([[.1,.2,.3],[.4,-.5,.1]])
            for j,model in enumerate(worker.STEM_MODELS):
                lo,hi = np.percentile(joint_values[:,j],[2.5,97.5])
                reports.append(dict(counts,model=model,reference='joint',comparison='matched_pq',source_ids='a b',
                                    undefined_den_on_supported_draws=0,recovery_gain=[.2,.2,.3][j],
                                    conditional_lo_recovery=lo,conditional_hi_recovery=hi))
            check = dict(joint=counts,joint_rows=reports)
            result = worker.joint_stem_rows(masks,check,common,['a','b'])
            self.assertEqual([r['k4_status'] for r in result], ['MATCH']*3)
            self.assertEqual([r['delta_r_pp'] for r in result], [20.,20.,30.])
            counts['draws_first_only'] = 2
            self.assertEqual([r['k4_status'] for r in worker.joint_stem_rows(masks,check,common,['a','b'])],
                             ['REVIEW']*3)

    def test_e3_matched_distance_uses_each_separators_closest_root(self):
        modules = Path(__file__).resolve().parents[3] / 'src/lanes/c3'
        controls = np.array([[0., -1., -1., -1.], [2., -.5, -1., -1.1],
                             [0., -1.2, -.9, -.6], [2., -.8, -.4, -1.2],
                             [0., -1.2, -1.3, -.9]])
        curves = np.array([np.vstack(([pq, -.4, -.5, -.9], controls)) for pq in (1., 3.)])
        denominators = np.array([[.5, .4, .7], [.7, .8, 1.1]])
        draws = np.array([[1, 1], [0, 0], [0, 1]])
        with patch.object(sys, 'path', [str(modules), *sys.path]):
            from frozen_vocal_controls_v35 import e3_stem_draws
            pq, roots, den, gaps = e3_stem_draws(curves, denominators, draws, fixed_knot=2)
        self.assertEqual((pq, roots), (2., [[.25, .25], [.75, .75]]))
        np.testing.assert_allclose(den, [[.6, .6, .9], denominators[1], denominators[0], [.6, .6, .9]])
        np.testing.assert_allclose(gaps['matched_pq'][[0, 3]], [[.1, -.1, .2]] * 2)
        self.assertTrue(np.isnan(gaps['matched_pq'][1]).all())
        self.assertTrue(np.isfinite(gaps['matched_pq'][2]).all())
        np.testing.assert_allclose(gaps['same_w'], [[.8, .4, -.3]] * 4)

    def test_reference_and_partial_or_complete_candidate_share_only_eligible_sources(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            import frozen_vocal_controls_v35 as worker
        grid=worker.blend_grid({'grid_points':16})
        models=['model-a','model-b','model-c']
        arm='IAD_PLABELS_VSTEM_SONIC_w0500'
        rows,scores,pins,records={},{},{},defaultdict(list)
        plan=dict(arm=arm,models=models,alpha={a:worker.BLEND_ALPHA[a] for a in grid},freeze_commit='freeze',
                  checkpoint_sha256='checkpoint',recipe='recipe',distances=[],published_stems=[],published_pq=[])
        target_pq=np.array([.5 if i%2==0 else 1.5 for i in range(17)])
        reps=64
        sample=np.random.default_rng(worker.SEED).integers(17,size=(reps,17))
        expected_support=int((target_pq[sample].mean(axis=1)<=1).sum())
        plan.update(published_target_pq=target_pq.mean(),published_support=expected_support,published_mix_wins=expected_support)
        for i,pq in enumerate(target_pq):
            sid=f'{i:02}'
            plan['published_pq'].append([sid,arm,pq])
            for j in range(7):
                k=f'{sid}-{j}'
                rows[k]=dict(source_id=sid,vocal_label='vocal')
                pins[k]=[sid,'clean-'+k,'target-'+k]
                scores[k,arm]=dict(pq=pq,mel_ssim=2.,mmsnr=2.)
                scores[k,'DFT0_SONIC']=dict(pq=0.,mel_ssim=0.,mmsnr=0.)
                for pos,name in enumerate(grid):
                    coordinate=float(pos in (1,3))
                    scores[k,name]=dict(pq=coordinate,mel_ssim=.5,mmsnr=.75)
                    if j==0:
                        plan['published_pq'].append([sid,name,coordinate])
                    for m,model in enumerate(models):
                        d=(.85 if pos==0 else .15+((pos+2*m)%6)/10)+i/100
                        floor=2. if m==2 else .1
                        plan['distances'].append([k,name,model,d,floor])
                        if j==0:
                            plan['published_stems'].append([sid,name,model,d,floor])
                for model in models:
                    records[i].append(dict(row_id=k,source_id=sid,arm=arm,model=model,recipe='recipe',
                                           clean_sha=pins[k][1],arm_sha=pins[k][2],distance=.01))
        def table(p):
            with p.open() as f:return list(csv.DictReader(f))
        def dump(folder,values):
            folder.mkdir(parents=True,exist_ok=True)
            (folder/'distances.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in values))
        with TemporaryDirectory() as tmp,patch.object(worker,'DRAWS',reps):
            root=Path(tmp)
            control=root/'ctrl'/'devfit32'
            control.parent.mkdir()
            worker.summarize(dict(rows=rows,lock='lock',grid_points=16,frozen_vocal_controls=plan),scores,control)
            reference=table(control/'frozen_vocal_controls.csv')
            self.assertEqual({(r['k4_status'],r['supported_draws']) for r in reference},{('MATCH',str(expected_support))})
            self.assertGreater(len(json.loads(reference[0]['alpha_intervals'])),1)
            self.assertEqual(reference[2]['conditional_lo_recovery'],'')
            self.assertNotEqual(reference[2]['conditional_lo_distance'],'')
            pair=dict(arm=arm,freeze_commit='freeze',checkpoint_sha256='checkpoint',split_lock='lock',
                      pins=pins,control_ref='owner/ctrl',target_refs=['owner/part1'])
            dump(root/'part1/vocal_panel',records[0]+records[1]+records[2][:-1])
            worker.pair_target(pair,root,root/'partial')
            p=table(root/'partial/frozen_vocal_paired.csv')
            self.assertEqual({(r['coverage'],r['n_sources'],r['source_ids']) for r in p},{('PARTIAL','2','00 01')})
            g=table(root/'partial/frozen_mix_vocal_joint.csv')[0]
            self.assertEqual(g['k4_status'],'MATCH')
            self.assertGreater(int(g['missing_draws']),0)
            self.assertEqual(g['both'],g['supported_draws'])
            dump(root/'part2/vocal_panel',[r for i in range(2,17) for r in records[i]])
            pair['target_refs'].append('owner/part2')
            worker.pair_target(pair,root,root/'full')
            full=table(root/'full/frozen_vocal_paired.csv')
            self.assertEqual({(r['coverage'],r['n_pairs'],r['k4_status']) for r in full},{('FULL','119','MATCH')})
            self.assertAlmostEqual(float(full[0]['distance_gain']),float(reference[0]['blend_distance'])-.01)
            self.assertEqual(full[2]['lo_candidate_recovery'],'')
            self.assertEqual(table(root/'full/frozen_mix_vocal_joint.csv')[0]['both'],str(expected_support))
            dump(root/'part2/vocal_panel',[dict(records[0][0],arm_sha='wrong')])
            with self.assertRaises(ValueError):
                worker.pair_target(pair,root,root/'wrong')
