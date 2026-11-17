"""Kaggle fixtures for full proxy coverage and no confirm-half reselection."""
import unittest
from pathlib import Path
from stitch_contract import SR,N,TARGETS,VARIANTS,windows,whole_values,add_target_mean,stitch_decision


class StitchScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):assert Path('/kaggle/input').exists()

    def rows(self):
        ids=[str(i) for i in range(16)];rows={}
        for sid in ids:
            for arm in ['L10']+VARIANTS:
                for aligned in [False,True]:
                    for reg in TARGETS:rows[sid,arm,aligned,reg]=dict(visqol=1.0,pq=1.0)
        return ids,rows

    def test_splice_intersections_are_tagged(self):
        regions=windows();targets=[r for r in regions if r['region'] in TARGETS]
        self.assertEqual(len(targets),9);self.assertTrue(all(r['mechanism_eligible'] for r in targets))
        sec={r['region']:r for r in regions if r['kind']=='native1s'}
        for t in [29,30,59,60]:self.assertFalse(sec[f'sec_{t:02d}']['mechanism_eligible'])
        self.assertTrue(sec['sec_28']['mechanism_eligible']);self.assertTrue(sec['sec_31']['mechanism_eligible'])

    def test_whole_covers_all_three_intervals(self):
        import numpy as np
        wave=np.zeros((N,2));wave[30*SR:60*SR]=1.;wave[60*SR:]=2.
        class Evaluator:
            def clap(self,x):return [float(x.mean())]*512
        values,embed=whole_values(wave,wave,0,(0,N),Evaluator(),lambda a,b,sr:float(a.mean()),lambda a:float(a.mean()))
        self.assertEqual(values['pq_crops'],[0.,1.,2.]);self.assertEqual(embed,[1.]*512)
        self.assertEqual(values['visqol_crops'],[0.]*3+[1.]*3+[2.]*3)
        self.assertEqual(values['whole_segment_support'][-1]['reference_stop'],N)

    def test_whole_alignment_keeps_reference_boundaries(self):
        import numpy as np
        wave=np.ones((N,2))
        class Evaluator:
            def clap(self,x):return [1.]*512
        values,_=whole_values(wave,wave,100,(200,N-100),Evaluator(),lambda a,b,sr:1.,lambda a:1.)
        ss=values['whole_segment_support'];self.assertEqual(ss[0]['reference_start'],200)
        self.assertEqual(ss[1]['reference_start'],30*SR);self.assertEqual(ss[-1]['candidate_stop'],N)

    def test_one_missing_window_is_not_averaged_away(self):
        ids,rows=self.rows();del rows[ids[0],'E10',False,TARGETS[0]]
        add_target_mean(rows,ids,['L10']+VARIANTS)
        self.assertIsNone(rows[ids[0],'E10',False,'blend_mean']['pq'])
        self.assertEqual(stitch_decision(rows,ids)['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')

    def test_window_average_is_one_source_value(self):
        ids,rows=self.rows()
        for i,reg in enumerate(TARGETS):rows[ids[0],'E10',False,reg]['pq']=float(i)
        add_target_mean(rows,ids,['L10']+VARIANTS)
        self.assertEqual(rows[ids[0],'E10',False,'blend_mean']['pq'],4.)

    def test_confirm_cannot_reselect(self):
        ids,rows=self.rows()
        for sid in ids:
            for reg in TARGETS:
                rows[sid,'E10',False,reg].update(visqol=2. if sid in ids[:8] else .5,pq=2. if sid in ids[:8] else .5)
                rows[sid,'L5',False,reg].update(visqol=1.5 if sid in ids[:8] else 3.,pq=1.5 if sid in ids[:8] else 3.)
        add_target_mean(rows,ids,['L10']+VARIANTS);result=stitch_decision(rows,ids)
        self.assertEqual(result['chosen_on_selection'],'E10');self.assertEqual(result['next_action'],'KILL')

    def test_tie_order_and_positive_point(self):
        ids,rows=self.rows()
        for key,value in rows.items():
            if key[1] in VARIANTS:value['visqol']=1.1
        add_target_mean(rows,ids,['L10']+VARIANTS);result=stitch_decision(rows,ids)
        self.assertEqual(result['chosen_on_selection'],'E10');self.assertEqual(result['next_action'],'SCALE_TO_64')
        self.assertFalse(result['confirmatory_WIN'])

    def test_aligned_cannot_override_raw(self):
        ids,rows=self.rows()
        for key,value in rows.items():
            if key[1] in VARIANTS and key[2]:value.update(pq=10.,visqol=10.)
        add_target_mean(rows,ids,['L10']+VARIANTS);self.assertEqual(stitch_decision(rows,ids)['next_action'],'KILL')

    def test_nonfinite_primary_is_missing(self):
        ids,rows=self.rows();rows[ids[-1],'N10',False,TARGETS[0]]['pq']=float('nan')
        add_target_mean(rows,ids,['L10']+VARIANTS)
        self.assertEqual(stitch_decision(rows,ids)['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')


if __name__=='__main__':unittest.main()
