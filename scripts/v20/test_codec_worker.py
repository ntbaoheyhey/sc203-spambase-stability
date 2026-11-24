"""Invented multi-variant codec IO fixture; no model or real audio."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import soundfile as sf
import codec_worker
import dev_worker
from metric_runtime import sha


class FakeMetrics:
    binding='invented-fixture'
    ns={'scalar':lambda *args:dict(ssim=1.)}
    def __init__(self,*args):self.cache={}
    def score(self,a,b,attrs,kind):
        key=(sha(a),sha(b) if b else None,tuple(attrs),kind)
        if key not in self.cache:
            self.cache[key]=7. if kind=='pq' else dict(ssim=1.,kl_x1000=0.,lsd=0.,mr_stft=0.,**{a:0. for a in attrs})
        return json.loads(json.dumps(self.cache[key]))


class CodecIO(unittest.TestCase):
    def test_two_variants_one_source(self):
        cwd=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);inputs=root/'input';inputs.mkdir()
            gen=inputs/'codec-generated'/'1';gen.mkdir(parents=True)
            rng=np.random.default_rng(8);wave=rng.normal(0,.1,(2205,2))
            sf.write(gen/'Cv.wav',wave,44100,subtype='PCM_16')
            (gen/'receipt.json').write_text(json.dumps(dict(source_id='1',sha256=sha(gen/'Cv.wav'))))
            rows=[]
            for sid in ('1_deg1','1_deg2'):
                pins={}
                for branch in ('input','vae','sonicmaster','clean'):
                    p=inputs/(sid+'_'+branch+'.wav');sf.write(p,wave,44100,subtype='PCM_16')
                    pins[branch]=dict(sha256=sha(p))
                rows.append(dict(sample_id=sid,source_id='1',attributes=['volume'],audio=pins,official_split='test'))
            def path(value):
                return inputs if str(value)=='/kaggle/input' else Path(value)
            try:
                os.chdir(root)
                with patch.object(codec_worker,'Path',side_effect=path), patch.object(codec_worker,'FRAMES',2205), patch.object(codec_worker,'Metrics',FakeMetrics), patch.object(dev_worker,'imported_cache',return_value=0):
                    codec_worker.main(dict(mode='score',cohort='run1400',rows=rows))
                result=json.loads((root/'codec/result.json').read_text())
                self.assertEqual(result['samples'],2);self.assertEqual(result['sources'],1)
                self.assertEqual(result['means']['Cv']['ssim'],1.)
                self.assertFalse(result['selection'])
                self.assertEqual(len(list((root/'alignment-metrics').glob('*/result.json'))),1)
            finally:os.chdir(cwd)


if __name__=='__main__':unittest.main()
