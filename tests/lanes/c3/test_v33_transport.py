"""Transport controls protect checkpoints; no scientific computation."""
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.latent.transport import retrieve,RowCache,validate_staged_record


class TransportTests(unittest.TestCase):
    def test_retry_after_and_permanent_failure(self):
        calls=[];pauses=[]
        def fetch():
            calls.append(1)
            if len(calls)==1:raise HTTPError('https://example.invalid',429,'limited',{'Retry-After':'125'},None)
            return 'ok'
        self.assertEqual(retrieve(fetch,sleep=pauses.append),'ok')
        self.assertEqual(pauses,[60,60,5])
        def forbidden():raise HTTPError('https://example.invalid',403,'denied',{},None)
        with self.assertRaises(HTTPError):retrieve(forbidden,sleep=lambda _:self.fail('must not retry'))

    def test_rows_batched_and_index_bound(self):
        rows=[dict(row_idx=i,row={'id':str(i)}) for i in range(100,200)]
        with patch('urllib.request.urlopen',return_value=io.BytesIO(json.dumps({'rows':rows}).encode())) as request:
            cache=RowCache();spec=dict(dataset='owner/data',dataset_revision='rev')
            self.assertEqual(cache.get({'global_index':125},spec)['row_idx'],125)
            self.assertEqual(cache.get({'global_index':126},spec)['row_idx'],126)
            self.assertEqual(request.call_count,1)
            self.assertIn('offset=100&length=100',request.call_args.args[0])

    def test_resume_rejects_wrong_identity_or_export(self):
        item=dict(row_id='a_deg1',source_id='a',prompt='repair',global_index=100,split='DEV_FIT')
        record=dict(item,split_lock_sha256='lock',sample_rate=44100,channels=2,frames=1323000,
            score_support=[0,1320960],C_flac_sha256='a'*64,X_flac_sha256='b'*64,
            files=[dict(name='C.flac',bytes=100,sha256='a'*64),dict(name='X.flac',bytes=100,sha256='b'*64)])
        self.assertEqual(validate_staged_record(record,item,'lock'),'a_deg1')
        for key,value in [('source_id','b'),('prompt','changed'),('frames',1320960),('split_lock_sha256','other')]:
            with self.subTest(key=key),self.assertRaises(AssertionError):
                validate_staged_record(dict(record,**{key:value}),item,'lock')


if __name__=='__main__':unittest.main()
