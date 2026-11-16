import unittest
import numpy as np
from intelligibility import normalize, distance, transcript_scores, mask_vocal


class IntelligibilityTests(unittest.TestCase):
    def test_unicode_and_known_edits(self):
        self.assertEqual(normalize('Xin cha\u0300o, VIỆT NAM!'),'xin chào việt nam')
        self.assertEqual(distance('abc','axc'),1)
        self.assertEqual(distance('abc',''),3)
        self.assertIsNone(transcript_scores('','anything')['cer'])
        self.assertIsNone(transcript_scores('hi','hi')['cer'])
        self.assertEqual(transcript_scores('one two three four five','one two three four five')['cer'],0)
        self.assertAlmostEqual(transcript_scores('one two three four five','one two three four')['wer'],.2)

    def test_mask_nested_and_repeatable(self):
        wave=np.ones((44100*4,2),dtype=np.float64)*.2
        variants=[mask_vocal(wave,i,123) for i in range(3)]
        self.assertTrue(set(variants[0][1]['selected_windows']) <= set(variants[1][1]['selected_windows']))
        self.assertTrue(set(variants[1][1]['selected_windows']) <= set(variants[2][1]['selected_windows']))
        again,detail=mask_vocal(wave,1,123)
        np.testing.assert_array_equal(variants[1][0],again)
        self.assertEqual(detail,variants[1][1])
        silence,_=mask_vocal(np.zeros_like(wave),1,123)
        self.assertEqual(float(np.max(np.abs(silence))),0)


if __name__=='__main__':unittest.main()
