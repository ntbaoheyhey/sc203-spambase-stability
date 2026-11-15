"""Known-answer statistics fixtures, executed on Kaggle only."""
from pathlib import Path
import unittest
from ear_validation import paired_auc,validate_ear,CONTROLS


def fixture():
    rows=[]
    for sid in range(4):
        for substrate in ['C','Cv']:
            cases=[('identical',None,None,0),('baseline',None,None,0)]
            cases += [(case,None,None,.01) for case in CONTROLS]
            cases += [('injected','E9',level,(level+1)/3) for level in range(3)]
            for case,code,level,value in cases:
                for swap in [False,True]:
                    rows.append(dict(source_id=str(sid),substrate=substrate,case=case,
                        injection_code=code,level=level,view='whole',swapped=swap,scores={'comb':value}))
    return rows


class ValidationTests(unittest.TestCase):
    def test_auc_ties_direction_and_pair_bootstrap(self):
        self.assertEqual(paired_auc([1,1],[0,0])['ci95'],[1,1])
        self.assertEqual(paired_auc([0,0],[1,1])['auc'],0)
        self.assertEqual(paired_auc([1,1],[1,1])['auc'],.5)

    def test_full_pass_and_pilot_cannot_adopt(self):
        self.assertEqual(validate_ear(fixture(),{'E9':'comb'},'fixture',4)['accepted_codes'],['E9'])
        self.assertEqual(validate_ear(fixture(),{'E9':'comb'},'fixture',4,phase='pilot')['accepted_codes'],[])

    def test_self_hallucination_rejected(self):
        rows=fixture()
        for r in rows:
            if r['case']=='identical':r['scores']['comb']=.5
        self.assertEqual(validate_ear(rows,{'E9':'comb'},'fixture',4)['accepted_codes'],[])

    def test_missing_and_wrong_swaps_rejected(self):
        for value in [None,9]:
            rows=fixture()
            for r in rows:
                if r['swapped']:r['scores']['comb']=value
            self.assertEqual(validate_ear(rows,{'E9':'comb'},'fixture',4)['accepted_codes'],[])

    def test_only_clean_controls_calibrate(self):
        rows=fixture()
        for r in rows:
            if r['substrate']=='Cv' and r['case'] in CONTROLS:r['scores']['comb']=99
        self.assertAlmostEqual(validate_ear(rows,{'E9':'comb'},'fixture',4)['calibration']['E9']['threshold'],.01)
        rows=[r for r in rows if not (r['substrate']=='C' and r['case']=='PCM16')]
        self.assertEqual(validate_ear(rows,{'E9':'comb'},'fixture',4)['accepted_codes'],[])


if __name__=='__main__':
    assert Path('/kaggle/input').exists(),'All tests are Kaggle-only'
    unittest.main()
