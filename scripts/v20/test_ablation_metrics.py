"""Invented controls for intervention and immutable-cache integrity."""
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from ablation_metrics import latent_distance,sealed,request_key
from sensitivity_worker import perturbations,shelf


class Controls(unittest.TestCase):
    def test_latent_geometries(self):
        a=np.array([1.,0.])
        self.assertEqual(latent_distance(a,a)['l2'],0)
        self.assertAlmostEqual(latent_distance(-a,a)['cosine_distance'],2)
        self.assertAlmostEqual(latent_distance(2*a,a)['relative_l2'],1)
        self.assertIsNone(latent_distance(a,np.zeros(2))['relative_l2'])

    def test_seal_reuse_and_corruption_refusal(self):
        with tempfile.TemporaryDirectory(dir='.qa') as temp:
            calls=[];request={'invented':1}
            def calc(folder):
                calls.append(1);return {'value':7}
            self.assertEqual(sealed(temp,request,calc),sealed(temp,request,calc))
            self.assertEqual(len(calls),1)
            path=Path(temp)/request_key(request)/'result.json'
            path.write_text('{}')
            with self.assertRaises(AssertionError):sealed(temp,request,calc)

    def test_ambiguous_intent_refusal(self):
        with tempfile.TemporaryDirectory(dir='.qa') as temp:
            request={'invented':2};folder=Path(temp)/request_key(request);folder.mkdir()
            (folder/'intent.json').write_text(json.dumps(request))
            with self.assertRaises(AssertionError):sealed(temp,request,lambda _:None)

    def test_perturbations(self):
        wave=np.random.default_rng(7).normal(size=(44100,2))*.02
        values=dict(perturbations(wave,11))
        self.assertEqual(len(values),12)
        np.testing.assert_array_equal(values['shift-1ms'][:44],0)
        np.testing.assert_array_equal(values['shift-1ms'][44:],wave[:-44])
        noise=values['noise-40dB']-wave
        self.assertAlmostEqual(10*np.log10(np.mean(wave**2)/np.mean(noise**2)),40)
        for kind in ('low','high'):
            np.testing.assert_allclose(shelf(wave,0,kind),wave,atol=1e-12)
        np.testing.assert_allclose(values['gain-3dB'],wave*10**(.15),atol=1e-12)


if __name__=='__main__':unittest.main()
