"""Kaggle fixtures for transient-only retry; no model or audio is needed."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError,HTTPError
from train_stage_worker import retrieve,RetrievalFailed


class TransportTests(unittest.TestCase):
    def test_fifth_attempt_and_backoff(self):
        seen=[]
        def operation(attempt):
            seen.append(attempt)
            if attempt<5:raise URLError('fixture')
            return 'verified'
        with tempfile.TemporaryDirectory() as d,patch('train_stage_worker.time.sleep') as wait:
            self.assertEqual(retrieve(operation,Path(d),'fixture','metadata'),'verified')
            self.assertEqual(seen,[1,2,3,4,5])
            self.assertEqual([x.args[0] for x in wait.call_args_list],[10,20,40,80])

    def test_identity_failure_is_not_retried(self):
        with tempfile.TemporaryDirectory() as d,patch('train_stage_worker.time.sleep') as wait:
            with self.assertRaises(AssertionError):
                retrieve(lambda _:(_ for _ in ()).throw(AssertionError('identity mismatch')),Path(d),'fixture','hash')
            wait.assert_not_called()

    def test_permanent_http_failure_is_not_retried(self):
        with tempfile.TemporaryDirectory() as d,patch('train_stage_worker.time.sleep') as wait:
            with self.assertRaises(HTTPError):
                retrieve(lambda _:(_ for _ in ()).throw(HTTPError('fixture',404,'missing',{},None)),Path(d),'fixture','audio')
            wait.assert_not_called()


if __name__=='__main__':
    assert Path('/kaggle/input').exists(),'Tests are Kaggle-only'
    unittest.main()
