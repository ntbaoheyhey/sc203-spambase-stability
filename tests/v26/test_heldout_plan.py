"""Kaggle fixtures for locked choice, disjoint blocks and held-out confirmation."""
import copy
from pathlib import Path
import unittest
from heldout_plan import scale_plan,BASELINES,VARIANTS


class HeldoutPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):assert Path('/kaggle/input').exists()

    def fixture(self,item='k2'):
        ids=[str(i) for i in range(64)]
        cohort=dict(item=item,source_ids=ids,pilot_source_ids=ids[:16],rows=[dict(source_id=s) for s in ids])
        action='SCALE_SELECTED_REFERENCE_TO_64' if item=='k6' else 'SCALE_TO_64'
        decision=dict(next_action=action,raw=True,selection_sources=ids[:8],confirmation_sources=ids[8:16],
            baseline=BASELINES[item],chosen_on_selection=VARIANTS[item][0],confirmatory_WIN=False,
            phase='deployable-pilot',oracle_in_selection=False)
        return cohort,dict(item=item,n_sources=16,next_action=action,decision=decision,
            status='COMPLETE_BOUNDARY_PILOT_AGGREGATE' if item in ['k2','k3'] else 'COMPLETE_FRESH_PILOT_AGGREGATE')

    def test_three_blocks_cover_only_new48(self):
        c,g=self.fixture();plans=[scale_plan(c,g,i) for i in range(3)]
        self.assertEqual([s for p in plans for s in p['source_ids']],c['source_ids'][16:])

    def test_confirmation_excludes_selection8(self):
        c,g=self.fixture();p=scale_plan(c,g,0)
        self.assertEqual(p['confirmation_source_ids'],c['source_ids'][8:]);self.assertEqual(len(p['confirmation_source_ids']),56)

    def test_kill_cannot_launch(self):
        c,g=self.fixture();g['next_action']='KILL'
        with self.assertRaises(AssertionError):scale_plan(c,g,0)

    def test_duplicate_cohort_rejected(self):
        c,g=self.fixture();c['source_ids'][-1]=c['source_ids'][0]
        with self.assertRaises(AssertionError):scale_plan(c,g,0)

    def test_row_order_cannot_change(self):
        c,g=self.fixture();c['rows'][16],c['rows'][17]=c['rows'][17],c['rows'][16]
        with self.assertRaises(AssertionError):scale_plan(c,g,0)

    def test_selection_sources_cannot_change(self):
        c,g=self.fixture();g['decision']['selection_sources']=c['source_ids'][8:16]
        with self.assertRaises(AssertionError):scale_plan(c,g,0)

    def test_oracle_cannot_enter_deployable_scale(self):
        c,g=self.fixture('k6');g['decision']['chosen_on_selection']='oracle_g1'
        with self.assertRaises(AssertionError):scale_plan(c,g,0)

    def test_all_four_items_keep_chosen_arm(self):
        for item in BASELINES:
            c,g=self.fixture(item);g['decision']['chosen_on_selection']=VARIANTS[item][-1]
            p=scale_plan(c,g,1);self.assertEqual(p['arms'],[BASELINES[item],VARIANTS[item][-1]])
            self.assertEqual(p['decision_support'],'full' if item=='k3' else 'common')


if __name__=='__main__':unittest.main()
