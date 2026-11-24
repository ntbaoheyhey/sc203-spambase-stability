"""Synthetic acceptance tests; execute on Kaggle only."""
import unittest
from w2_w4_stats import ear_decision,fuse,wilson,prevalence,agreement,attribution,select_groups


class PresenceTaxonomyTests(unittest.TestCase):
    def test_threshold_boundary_and_severity(self):
        c=dict(complete=True,provisional=False,fit_split='official_train_C_harmless_controls_only',
               threshold=1.,severity_boundaries=[2.,3.])
        self.assertEqual(ear_decision(1.,c,True,True),dict(threshold_exceeded=False,severity=0))
        self.assertEqual([ear_decision(x,c,True,True)['severity'] for x in [1.1,2.,2.1,3.,3.1]],[1,1,2,2,3])

    def test_missing_unvalidated_domain_stays_na(self):
        for score,adopted,eligible in [(None,True,True),(float('nan'),True,True),(1.,False,True),(1.,True,False)]:
            self.assertIsNone(ear_decision(score,{},adopted,eligible)['threshold_exceeded'])

    def test_unlocked_calibration_rejected(self):
        with self.assertRaises(AssertionError):
            ear_decision(2.,dict(complete=True,provisional=True),True,True)

    def test_fusion_preserves_disagreement_and_gates(self):
        self.assertTrue(fuse(True,True,True,True))
        self.assertFalse(fuse(False,False,True,True))
        for a,b,p,g in [(True,False,True,True),(True,None,True,True),(True,True,False,True),(True,True,True,False)]:
            self.assertIsNone(fuse(a,b,p,g))

    def test_wilson_and_missing_denominator(self):
        self.assertIsNone(wilson(0,0)['rate'])
        a,b=wilson(0,10),wilson(10,10)
        self.assertAlmostEqual(a['ci95'][1],1-b['ci95'][0])
        p=prevalence([True,False,None],5)
        self.assertEqual((p['rate'],p['n_valid'],p['n_missing_eligible'],p['n_ineligible']),(.5,2,1,2))

    def rows(self,constant=False):
        return [dict(source_id=str(i),score_a=1. if constant else float(i),score_b=1. if constant else float(i),
                     present_a=False if constant else i>=5,present_b=False if constant else i>=5) for i in range(10)]

    def test_agreement_perfect_and_constant(self):
        result=agreement(self.rows(),draws=100)
        self.assertEqual((result['kappa'],result['spearman'],result['passed']),(1.,1.,True))
        result=agreement(self.rows(True),draws=100)
        self.assertEqual((result['kappa'],result['spearman'],result['passed']),(None,None,False))

    def test_agreement_rejects_repeats_and_duplicate_sources(self):
        rows=self.rows()
        with self.assertRaises(AssertionError):
            agreement(rows+rows[:1],draws=100)
        rows[0]['repeat_id']='rep'
        with self.assertRaises(AssertionError):
            agreement(rows,draws=100)

    def test_attribution_priority_and_missing(self):
        for values,match,want in [([True,False,False,True],True,'not-fixed'),([True,False,False,True],False,'pre-existing'),
                                   ([False,False,True,True],False,'codec'),([False,True,False,True],False,'codec×degradation'),
                                   ([False,False,False,True],False,'generator'),([False,True,None,True],False,'NA'),
                                   ([None,False,True,True],False,'NA'),([False,False,False,False],False,'not_present_in_S')]:
            self.assertEqual(attribution(dict(zip(['X','V','Cv','S'],values)),match),want)

    def candidate(self,p,nv=None,valid=True):
        return dict(train_pair=valid,agreement_pass=True,overall={'rate':p},no_vocal={'rate':nv})

    def test_selection_excludes_failed_and_preserves_novocal(self):
        codes={'E1':self.candidate(.3),'E3':self.candidate(.8),'E4':self.candidate(.7),
               'E5':self.candidate(.4,.2),'E6':self.candidate(.99,.9,False)}
        result=select_groups(codes)
        self.assertEqual(result['selected'],['E1','E3','E5'])
        self.assertTrue(result['three_group_requirement_met'])
        self.assertFalse(result['relaxed'])

    def test_selection_fallback_and_unfilled(self):
        result=select_groups({'E3':self.candidate(.2,.2),'E4':self.candidate(.11),'E5':self.candidate(.12)})
        self.assertEqual(result['selected'],['E3','E5','E4'])
        self.assertTrue(result['relaxed'])
        result=select_groups({'E1':self.candidate(.3),'E3':self.candidate(.2)})
        self.assertFalse(result['three_group_requirement_met'])
        self.assertEqual(len(result['selected']),2)


if __name__=='__main__':
    unittest.main()
