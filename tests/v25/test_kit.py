import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
from kit import build,loudness_match


class KitTests(unittest.TestCase):
    def test_loudness_and_common_peak_guard(self):
        import pyloudnorm as pyln
        sr=44100;t=np.arange(sr*2)/sr
        wave=np.column_stack([.2*np.sin(2*np.pi*440*t),.2*np.sin(2*np.pi*550*t)])
        matched,log=loudness_match({'a':wave,'b':wave*.1})
        np.testing.assert_allclose(matched['a'],matched['b'],atol=1e-12)
        for value in matched.values():
            self.assertAlmostEqual(pyln.Meter(sr).integrated_loudness(value),-23.,places=6)
        impulse=wave*.01;impulse[1000]=10.
        matched,log=loudness_match({'a':wave,'b':impulse})
        self.assertLessEqual(max(np.max(np.abs(x)) for x in matched.values()),10**(-.1/20)+1e-12)
        self.assertEqual(log['a']['common_peak_gain_db'],log['b']['common_peak_gain_db'])
        silence,log=loudness_match({'a':np.zeros((sr,2))})
        self.assertTrue(log['a']['silence']);self.assertTrue(np.all(silence['a']==0))

    def test_blinding_key_and_offline_paths(self):
        import soundfile as sf
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);rng=np.random.default_rng(2)
            versions={}
            for i,name in enumerate(['clean_secret','anchor_secret','method_secret']):
                path=root/(str(i)+'.wav');sf.write(path,rng.normal(0,.02,(44100,2)),44100,subtype='FLOAT');versions[name]=str(path)
            spec=dict(kit_id='fixture',listener='DRY_RUN',dry_run=True,seed=77,items=[
                dict(id='1',mode='ABX',pair=['clean_secret','method_secret'],versions=versions),
                dict(id='2',mode='MUSHRA-lite',reference='clean_secret',anchor='anchor_secret',versions=versions)])
            with self.assertRaisesRegex(ValueError,'outside'):
                build(spec,root/'bad',root/'bad/key.json')
            result=build(spec,root/'kit',root/'key.json')
            self.assertEqual(result['n_items'],2)
            page=(root/'kit/index.html').read_text()
            for secret in versions:self.assertNotIn(secret,page)
            self.assertNotIn('correct_abx',page)
            key=json.loads((root/'key.json').read_text());entry=key['items'][0]
            self.assertEqual(entry['mapping']['X'],entry['mapping'][entry['correct_abx']])
            for asset in (root/'kit/audio').glob('*.wav'):
                self.assertEqual(sf.info(asset).frames,44100)
            self.assertIn('new Blob',page);self.assertIn('dry_run',page)


if __name__=='__main__':unittest.main()
