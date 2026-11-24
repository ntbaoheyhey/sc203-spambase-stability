"""Known-answer synthetic acceptance; executed only on Kaggle."""
import unittest
import numpy as np
from artifact_features import basic_compare,pitch_profile,pitch_compare
from injections import inject


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.sr=44100;self.rng=np.random.default_rng(20261115)
        self.x=self.rng.standard_normal((6*self.sr,2))*.02

    def test_identity_and_gain_invariant_controls(self):
        scores=basic_compare(self.x,self.x,self.sr,['E3','E6','E7','E8'])
        for row in scores.values():self.assertAlmostEqual(row['score'],0,places=8)
        controls=basic_compare(self.x*.5,self.x,self.sr,['E3','E6','E7'])
        for row in controls.values():self.assertAlmostEqual(row['score'],0,places=7)

    def test_level_db_known_answer(self):
        value=basic_compare(self.x*.5,self.x,self.sr,['E8'])['E8']['score']
        self.assertAlmostEqual(value,6.020599913279624,places=6)

    def test_side_mid_known_answer(self):
        narrowed=inject(self.x,'E7',1,self.sr)
        value=basic_compare(narrowed,self.x,self.sr,['E7'])['E7']['score']
        self.assertAlmostEqual(value,6.020599913279624,places=6)

    def test_silence_unavailable(self):
        scores=basic_compare(np.zeros_like(self.x),np.zeros_like(self.x),self.sr)
        self.assertTrue(all(r['score'] is None and not r['available'] for r in scores.values()))

    def test_pitch_coverage_and_direction(self):
        t=np.arange(3*22050)/22050
        freq=220*2**((.5*np.sin(2*np.pi*5*t))/12)
        phase=2*np.pi*np.cumsum(freq)/22050
        a=np.column_stack([.1*np.sin(phase)]*2)
        b=np.column_stack([.1*np.sin(2*np.pi*220*t)]*2)
        ref=pitch_profile(a,22050);flat=pitch_profile(b,22050)
        self.assertTrue(ref['available']);self.assertTrue(flat['available'])
        result=pitch_compare(flat,ref)
        self.assertTrue(result['available']);self.assertGreater(result['score'],.5)


if __name__=='__main__':unittest.main()
