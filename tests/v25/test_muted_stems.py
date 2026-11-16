import unittest
from muted_stems import compare_levels


class MutedTests(unittest.TestCase):
    def test_broadband_is_not_instrument_muting(self):
        ref={n:dict(rms=1.) for n in ['vocals','bass','drums','other']}
        eligibility={n:dict(eligible=True) for n in ref}
        candidate={n:dict(rms=10**(-6/20)) for n in ref}
        self.assertAlmostEqual(compare_levels(candidate,ref,eligibility)['score'],0)
        candidate={n:dict(rms=1.) for n in ref};candidate['drums']['rms']=10**(-6/20)
        result=compare_levels(candidate,ref,eligibility)
        self.assertAlmostEqual(result['score'],6)
        self.assertEqual(result['target'],'drums')
        self.assertTrue(result['effect_at_least_3db'])

    def test_missing_coverage_stays_missing(self):
        ref={'vocals':dict(rms=1.),'drums':dict(rms=0.)}
        gate={'vocals':dict(eligible=True),'drums':dict(eligible=False)}
        result=compare_levels(ref,ref,gate)
        self.assertFalse(result['available']);self.assertIsNone(result['score'])


if __name__=='__main__':unittest.main()
