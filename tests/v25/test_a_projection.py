"""Budget and cohort invariants; executed on Kaggle only."""
import copy
import json
from pathlib import Path
import unittest
from a_projection_worker import project,balanced_subset


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        fixture=json.loads(Path('projection-fixture.json').read_text())
        self.matrix=fixture['matrix'];self.rows=fixture['cohort_rows']
    def pilot(self,duration):
        combinations=sorted({(c['params']['steps'],c['params']['solver'],c['params']['guidance']) for c in self.matrix['configs']})
        return dict(rows=[dict(params=dict(self.matrix['reference'],steps=s,solver=v,guidance=g),
            item_id=row['id'],file='fixture.wav',sha256='a'*64,record=dict(wall_s=duration),export_s=.1)
            for s,v,g in combinations for row in self.rows[:4]])
    def test_all_configs_and_full_cohort_preserved(self):
        p=project(self.matrix,self.rows,self.pilot(1),1,dict(aajayagh=29,lquangnhtt=18))
        self.assertEqual(p['n_configs'],62);self.assertEqual(p['expensive_n'],64)
        self.assertTrue(all(c['n_selected']==64 for c in p['configs']))
        self.assertLessEqual(p['total_cap_quota_hours'],32)
        self.assertGreater(sum(len(c['reused']) for c in p['configs']),0)
    def test_reduction_only_permitted_configs_and_balanced(self):
        found=None
        for duration in [20,30,40,50,60,80,100]:
            try:p=project(self.matrix,self.rows,self.pilot(duration),1,dict(aajayagh=29,lquangnhtt=18))
            except ValueError:continue
            if p['expensive_n']<64:found=p;break
        self.assertIsNotNone(found)
        for c in found['configs']:
            if not c['reduction_eligible']:self.assertEqual(c['n_selected'],64)
        chosen=set(balanced_subset(self.rows,found['expensive_n']))
        rows=[r for r in self.rows if r['id'] in chosen]
        self.assertEqual(sum(r['vocal_class']=='vocal' for r in rows),len(rows)//2)
        counts=[sum(r['group']==g for r in rows) for g in {r['group'] for r in rows}]
        self.assertLessEqual(max(counts)-min(counts),2)
        self.assertLessEqual(found['total_cap_quota_hours'],32)
    def test_missing_pilot_measurements_are_rejected(self):
        p=self.pilot(1);p['rows'].pop()
        with self.assertRaises(AssertionError):project(self.matrix,self.rows,p,1,dict(aajayagh=29,lquangnhtt=18))
    def test_infeasible_quota_never_expands_budget(self):
        with self.assertRaises(ValueError):project(self.matrix,self.rows,self.pilot(1),1,dict(aajayagh=.001,lquangnhtt=.001))


if __name__=='__main__':
    assert Path('/kaggle/input').exists(),'Tests run only on Kaggle'
    unittest.main()
