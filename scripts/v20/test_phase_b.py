"""Synthetic-only transport and numerical controls; no official audio."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts/v20'))
import parquet_worker as parquet

class Transport(unittest.TestCase):
    def test_header_case(self):
        payload=b'PAR1abcdefghijklPAR1'
        class Reply:
            status=206
            headers={'Content-Range':'bytes 0-3/'+str(len(payload))}
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,n):return payload[:4]
        with patch.object(parquet.urllib.request,'urlopen',return_value=Reply()):
            r=parquet.RemoteFile('https://example.invalid/test',[])
            self.assertEqual(r.size,len(payload))
    def test_no_retry(self):
        with patch.object(parquet.urllib.request,'urlopen',side_effect=OSError('fixture')) as call:
            with self.assertRaises(OSError):parquet.RemoteFile('https://example.invalid/test',[])
            self.assertEqual(call.call_count,1)

class CheapMetrics(unittest.TestCase):
    def test_identity_and_cache(self):
        import os
        import numpy as np
        import soundfile as sf
        from metric_runtime import Metrics,FRAMES
        from prepare_phase_b_jobs import metric_bundle
        previous=Path.cwd()
        files,spec=metric_bundle()
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)
            for name,path in files.items():shutil.copyfile(ROOT/path,target/name)
            try:
                os.chdir(target)
                Path('runtime-lock.json').write_text(json.dumps(dict(synthetic=True)))
                wave=np.sin(2*np.pi*440*np.arange(FRAMES)/44100)*.1
                sf.write('sine.wav',np.column_stack([wave,wave]),44100,subtype='PCM_16')
                engine=Metrics(spec,learned=False)
                a=engine.score('sine.wav','sine.wav',['volume'],'cheap')
                self.assertAlmostEqual(a['ssim'],1,12)
                self.assertAlmostEqual(a['mr_stft'],0,12)
                self.assertAlmostEqual(a['lsd'],0,12)
                self.assertAlmostEqual(a['volume'],0,12)
                count=len(list(Path('metrics').glob('*/result.json')))
                with patch.dict(engine.ns,{'scalar':lambda *x:(_ for _ in ()).throw(AssertionError('repeated'))}):
                    self.assertEqual(engine.score('sine.wav','sine.wav',['volume'],'cheap'),a)
                self.assertEqual(len(list(Path('metrics').glob('*/result.json'))),count)
            finally:os.chdir(previous)

if __name__=='__main__':unittest.main()
