"""Metadata-only adoption fixtures; executed on Kaggle."""
import copy,unittest
from ear_adoption import review_ear


def fixture():
    return dict(phase='validation',accepted_codes=['E4'],calibration={'E4':{'complete':True}},
        rows=[dict(code='E4',level=1,substrate=s,n_pairs=40,n_self_valid=40,auc=.85,
            order_swap_consistency=.90,identical_false_alarm_rate=.10,harmless_false_alarm_rate=.10) for s in ['C','Cv']])


class AdoptionTests(unittest.TestCase):
    def test_boundaries_pass(self):
        self.assertTrue(review_ear(fixture(),'E4')['accepted'])

    def test_harmless_failure_on_either_substrate_blocks(self):
        for i in [0,1]:
            v=fixture();v['rows'][i]['harmless_false_alarm_rate']=.10001
            self.assertFalse(review_ear(v,'E4')['accepted'])

    def test_missing_and_nonfinite_are_not_pass(self):
        for value in [None,float('nan'),float('inf')]:
            v=fixture();v['rows'][1]['harmless_false_alarm_rate']=value
            self.assertFalse(review_ear(v,'E4')['accepted'])

    def test_pilot_and_incomplete_sources_do_not_pass(self):
        v=fixture();v['phase']='pilot'
        self.assertFalse(review_ear(v,'E4')['accepted'])
        v=fixture();v['rows'][0]['n_pairs']=39
        self.assertFalse(review_ear(v,'E4')['accepted'])

    def test_duplicate_C_cannot_replace_Cv(self):
        v=fixture();v['rows'][1]['substrate']='C'
        self.assertFalse(review_ear(v,'E4')['accepted'])

    def test_worker_rejection_cannot_be_overridden(self):
        v=fixture();v['accepted_codes']=[]
        self.assertFalse(review_ear(v,'E4')['accepted'])

    def test_input_statistics_remain_unchanged(self):
        v=fixture();before=copy.deepcopy(v);review_ear(v,'E4')
        self.assertEqual(v,before)


if __name__=='__main__':unittest.main()
