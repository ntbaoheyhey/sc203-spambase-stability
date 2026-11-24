"""Protect one-redownload provenance and non-replay of scientific inputs."""
import hashlib
import io
from pathlib import Path
import tempfile
import time
import unittest
from train_partition_audio_v22 import download_new_shard


class Response(io.BytesIO):
    status=200
    def geturl(self):
        return 'https://huggingface.co/datasets/amaai-lab/SonicMasterDataset/resolve/test/data/00001.parquet'


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.expected=dict(dataset='amaai-lab/SonicMasterDataset',dataset_revision='a'*40)
        self.pin=dict(path='data/00001.parquet',size=4,expected_sha256=hashlib.sha256(b'data').hexdigest(),
            whole_shard_download_allowed=True,stored_shard_official_rows={'train':1})

    def tearDown(self):
        self.temp.cleanup()

    def test_bad_bytes_preserved_one_redownload_then_refuse_replay(self):
        values=iter([b'bad!',b'data'])
        path,receipt=download_new_shard(self.expected,self.pin,self.root,time.monotonic()+60,
            opener=lambda *a,**k:Response(next(values)))
        self.assertEqual(receipt['attempt'],2)
        self.assertEqual(Path(path).read_bytes(),b'data')
        self.assertEqual((self.root/'00001-attempt-1.parquet').read_bytes(),b'bad!')
        with self.assertRaises(FileExistsError):
            download_new_shard(self.expected,self.pin,self.root,time.monotonic()+60,
                opener=lambda *a,**k:self.fail('Cannot replay completed or interrupted input intent'))

    def test_second_mismatch_parks_and_retains_both(self):
        calls=[]
        def fetch(*a,**k):
            calls.append(True)
            return Response(b'bad!')
        with self.assertRaises(ValueError):
            download_new_shard(self.expected,self.pin,self.root,time.monotonic()+60,opener=fetch)
        self.assertEqual(len(calls),2)
        self.assertEqual(len(list(self.root.glob('*.mismatch.json'))),2)

    def test_network_failure_not_retried(self):
        calls=[]
        def fetch(*a,**k):
            calls.append(True)
            raise TimeoutError('Synthetic timeout')
        with self.assertRaises(TimeoutError):
            download_new_shard(self.expected,self.pin,self.root,time.monotonic()+60,opener=fetch)
        self.assertEqual(len(calls),1)
        self.assertTrue((self.root/'00001-attempt-1.intent.json').exists())

    def test_mixed_split_refuses_before_network(self):
        pin=dict(self.pin,stored_shard_official_rows={'train':1,'test':1})
        with self.assertRaises(ValueError):
            download_new_shard(self.expected,pin,self.root,time.monotonic()+60,
                opener=lambda *a,**k:self.fail('Mixed split network request'))
        self.assertEqual(list(self.root.iterdir()),[])


if __name__=='__main__':
    unittest.main()
