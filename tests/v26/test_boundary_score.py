"""Kaggle-only fixtures: held-out gates, fixed ties and full/common support."""
import unittest
from pathlib import Path
from boundary_contract import boundary_decision
from k4_contract import windows, common_limits, crop, native_status


class BoundaryScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        cls.ids=[str(i) for i in range(16)]

    def rows(self,item,selection,confirmation):
        base='hard' if item=='k2' else 'B645';region='whole' if item=='k2' else 'last3'
        rows={}
        for i,sid in enumerate(self.ids):
            rows[sid,base,False,region]=dict(visqol=3.,pq=5.)
            for arm,(v,p) in (selection if i<8 else confirmation).items():
                rows[sid,arm,False,region]=dict(visqol=3.+v,pq=5.+p)
        return rows

    def test_selection_never_uses_confirmation(self):
        rows=self.rows('k2',dict(peak=(.2,.1),L1=(.1,.1),L5=(0.,0.)),
                       dict(peak=(-.1,-.1),L1=(1.,1.),L5=(2.,2.)))
        r=boundary_decision(rows,self.ids,'k2')
        self.assertEqual(r['chosen_on_selection'],'peak');self.assertEqual(r['next_action'],'KILL')

    def test_zero_delta_kills(self):
        arms={a:(0.,0.) for a in ['peak','L1','L5']}
        r=boundary_decision(self.rows('k2',arms,arms),self.ids,'k2')
        self.assertEqual(r['chosen_on_selection'],'peak');self.assertEqual(r['next_action'],'KILL')

    def test_one_positive_primary_scales(self):
        a=dict(Z646=(.1,0.),R646=(0.,0.));b=dict(Z646=(-.1,.1),R646=(1.,1.))
        r=boundary_decision(self.rows('k3',a,b),self.ids,'k3')
        self.assertEqual(r['chosen_on_selection'],'Z646');self.assertEqual(r['next_action'],'SCALE_TO_64')
        self.assertFalse(r['confirmatory_WIN']);self.assertEqual(r['decision_support'],'full')

    def test_tie_uses_pq_then_locked_order(self):
        a=dict(peak=(.1,0.),L1=(.1,.1),L5=(.1,.1))
        r=boundary_decision(self.rows('k2',a,a),self.ids,'k2')
        self.assertEqual(r['chosen_on_selection'],'L1')

    def test_missing_primary_cannot_choose_or_kill(self):
        arms=dict(Z646=(.1,.1),R646=(0.,0.));rows=self.rows('k3',arms,arms)
        rows[self.ids[-1],'Z646',False,'last3']['visqol']=None
        r=boundary_decision(rows,self.ids,'k3')
        self.assertIsNone(r['chosen_on_selection']);self.assertEqual(r['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')

    def test_full_last_half_includes_decode_gap(self):
        region=next(r for r in windows(1323000) if r['region']=='last_half')
        self.assertEqual(region['stop'],1323000);self.assertEqual(region['start'],1300950)
        self.assertEqual(native_status('edge',22050,8)['visqol'],'NA_below_3s')
        self.assertEqual(native_status('target',132300,8)['visqol'],'pinned_48k_mono_PCM16')
        self.assertEqual(native_status('target',130260,8)['visqol'],'NA_below_3s')

    def test_full_aligned_support_uses_full_length(self):
        import numpy as np
        wave=np.arange(1323000,dtype=np.float64)
        limits=common_limits([-20,10],1323000)
        self.assertEqual(limits,(20,1322990))
        a,b,s=crop(wave,wave,dict(start=0,stop=1323000),10,limits)
        self.assertEqual(s['reference_stop'],1322990);self.assertEqual(a[-1],1322999)
        self.assertEqual(len(a),len(b))


if __name__=='__main__':unittest.main()
