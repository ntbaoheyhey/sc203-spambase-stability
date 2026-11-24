"""Kaggle-only K5 selection/gate fixtures; no restoration data."""
from pathlib import Path
import unittest
from schedule_contract import schedule_decision


class ScheduleDecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()
        cls.ids=[str(i) for i in range(16)]

    def rows(self,selection,confirmation):
        rows={}
        for i,sid in enumerate(self.ids):
            rows[sid,'U10',False,'whole']=dict(visqol=3.,pq=5.)
            for arm,(v,p) in (selection if i<8 else confirmation).items():
                rows[sid,arm,False,'whole']=dict(visqol=3.+v,pq=5.+p)
        return rows

    def test_confirmation_cannot_change_selection(self):
        rows=self.rows(dict(T10=(.2,.1),R10=(.1,.1)),dict(T10=(-.1,-.1),R10=(2.,2.)))
        result=schedule_decision(rows,self.ids)
        self.assertEqual(result['chosen_on_selection'],'T10');self.assertEqual(result['next_action'],'KILL')

    def test_both_zero_kills_and_uses_locked_tie(self):
        arms=dict(T10=(0.,0.),R10=(0.,0.))
        result=schedule_decision(self.rows(arms,arms),self.ids)
        self.assertEqual(result['chosen_on_selection'],'T10');self.assertEqual(result['next_action'],'KILL')

    def test_one_positive_confirmation_metric_scales(self):
        rows=self.rows(dict(T10=(.2,.1),R10=(.1,.1)),dict(T10=(-.1,.1),R10=(1.,1.)))
        result=schedule_decision(rows,self.ids)
        self.assertEqual(result['next_action'],'SCALE_TO_64');self.assertFalse(result['confirmatory_WIN'])

    def test_pq_breaks_visqol_tie(self):
        arms=dict(T10=(.1,.1),R10=(.1,.2))
        result=schedule_decision(self.rows(arms,arms),self.ids)
        self.assertEqual(result['chosen_on_selection'],'R10')

    def test_missingness_cannot_choose_or_kill(self):
        arms=dict(T10=(.1,.1),R10=(.2,.2));rows=self.rows(arms,arms)
        rows[self.ids[-1],'R10',False,'whole']['visqol']=None
        result=schedule_decision(rows,self.ids)
        self.assertIsNone(result['chosen_on_selection']);self.assertEqual(result['next_action'],'INCONCLUSIVE_MISSING_PRIMARY')

    def test_aligned_numbers_cannot_select(self):
        arms=dict(T10=(.1,.1),R10=(0.,0.));rows=self.rows(arms,arms)
        for sid in self.ids:rows[sid,'R10',True,'whole']=dict(visqol=100.,pq=100.)
        result=schedule_decision(rows,self.ids)
        self.assertEqual(result['chosen_on_selection'],'T10');self.assertEqual(result['decision_support'],'common')


if __name__=='__main__':unittest.main()
