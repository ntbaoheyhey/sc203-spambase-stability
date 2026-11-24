"""Kaggle-only K6 selection/confirmation fixtures without project audio."""
from pathlib import Path
import unittest
from reference_contract import reference_decision,VARIANTS


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):assert Path('/kaggle/input').exists()

    def data(self):
        ids=[str(i) for i in range(16)];rows={}
        for sid in ids:
            for arm in ['zero_g1',*VARIANTS]:rows[sid,arm,False,'whole']=dict(pq=0.,visqol=0.)
        return rows,ids

    def change(self,rows,ids,arm,visqol,pq):
        for sid in ids:rows[sid,arm,False,'whole']=dict(visqol=visqol,pq=pq)

    def test_positive_selected_self_can_scale(self):
        rows,ids=self.data();self.change(rows,ids,'self_g2',.2,.1)
        r=reference_decision(rows,ids)
        self.assertEqual(r['chosen_on_selection'],'self_g2');self.assertEqual(r['next_action'],'SCALE_SELECTED_REFERENCE_TO_64')

    def test_confirmation_cannot_switch_to_unselected_winner(self):
        rows,ids=self.data();self.change(rows,ids[:8],'input_g2',.4,.1)
        self.change(rows,ids[8:],'input_g2',-.1,-.1);self.change(rows,ids[8:],'self_g2',2.,2.)
        r=reference_decision(rows,ids);self.assertEqual(r['chosen_on_selection'],'input_g2');self.assertEqual(r['next_action'],'KILL')

    def test_zero_endpoints_kill(self):
        rows,ids=self.data();self.assertEqual(reference_decision(rows,ids)['next_action'],'KILL')

    def test_missing_primary_fails_closed(self):
        rows,ids=self.data();rows[ids[0],'self_g2',False,'whole']['pq']=None
        self.assertEqual(reference_decision(rows,ids)['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')

    def test_tie_uses_locked_order(self):
        rows,ids=self.data()
        for arm in VARIANTS:self.change(rows,ids,arm,.1,.1)
        self.assertEqual(reference_decision(rows,ids)['chosen_on_selection'],'input_g1')

    def test_self_kill_remains_separate_from_input_gain(self):
        rows,ids=self.data();self.change(rows,ids,'input_g1',.1,.1)
        r=reference_decision(rows,ids);self.assertEqual(r['self_ref_verdict'],'KILL');self.assertEqual(r['next_action'],'SCALE_SELECTED_REFERENCE_TO_64')

    def test_nonfinite_primary_fails_closed(self):
        for value in [float('nan'),float('inf')]:
            rows,ids=self.data();rows[ids[-1],'input_g1',False,'whole']['visqol']=value
            self.assertEqual(reference_decision(rows,ids)['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')

    def test_aligned_or_oracle_values_never_select(self):
        rows,ids=self.data()
        for sid in ids:
            rows[sid,'self_g2',True,'whole']=dict(pq=100.,visqol=100.)
            rows[sid,'oracle_g2',False,'whole']=dict(pq=100.,visqol=100.)
        r=reference_decision(rows,ids);self.assertEqual(r['next_action'],'KILL');self.assertFalse(r['oracle_in_selection'])


if __name__=='__main__':unittest.main()
