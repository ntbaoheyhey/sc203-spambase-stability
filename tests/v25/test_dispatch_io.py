"""Safety properties for read-only recovery; executed only in Kaggle fixtures."""
import json,tempfile,threading,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from requests.exceptions import ConnectionError,Timeout,HTTPError
from dispatch_io import read_json,read_status,write_json,exact_ref_before_submit


class RecoveryTests(unittest.TestCase):
    def test_existing_exact_ref_never_treated_as_absent(self):
        for state in ['QUEUED','RUNNING','COMPLETE','ERROR']:
            with patch('dispatch_io.read_status',return_value=state),patch('dispatch_io.owned_sc203_refs') as listing:
                self.assertEqual(exact_ref_before_submit('aajayagh','aajayagh/sc203-fixture')[0],state)
                listing.assert_not_called()

    def test_403_alone_is_not_absence(self):
        error=HTTPError(response=SimpleNamespace(status_code=403))
        with patch('dispatch_io.read_status',side_effect=error),patch('dispatch_io.owned_sc203_refs',side_effect=RuntimeError('listing denied')):
            with self.assertRaises(RuntimeError):exact_ref_before_submit('aajayagh','aajayagh/sc203-fixture')

    def test_absence_requires_authenticated_profile(self):
        for code in [403,404]:
            error=HTTPError(response=SimpleNamespace(status_code=code))
            with patch('dispatch_io.read_status',side_effect=error),patch('dispatch_io.owned_sc203_refs',return_value=({'aajayagh/sc203-existing'},{'fully_paginated':True})):
                state,proof=exact_ref_before_submit('aajayagh','aajayagh/sc203-fixture')
                self.assertIsNone(state)
                self.assertEqual(proof['status_http'],code)
                self.assertTrue(proof['profile']['fully_paginated'])

    def test_existing_ref_with_denied_status_is_blocked(self):
        error=HTTPError(response=SimpleNamespace(status_code=403))
        with patch('dispatch_io.read_status',side_effect=error),patch('dispatch_io.owned_sc203_refs',return_value=({'aajayagh/sc203-fixture'},{})):
            with self.assertRaises(RuntimeError):exact_ref_before_submit('aajayagh','aajayagh/sc203-fixture')

    def test_platform_error_does_not_fall_through_to_absence(self):
        error=HTTPError(response=SimpleNamespace(status_code=500))
        with patch('dispatch_io.read_status',side_effect=error),patch('dispatch_io.owned_sc203_refs') as listing:
            with self.assertRaises(RuntimeError):exact_ref_before_submit('aajayagh','aajayagh/sc203-fixture')
            listing.assert_not_called()

    def call(self,sequence):
        calls=[];delays=[];seq=iter(sequence)
        class API:
            def kernels_status(self,ref):
                calls.append(ref);value=next(seq)
                if isinstance(value,Exception):raise value
                return SimpleNamespace(status=SimpleNamespace(name=value))
            def save_kernel(self,*args):raise AssertionError('Mutation forbidden')
        result=read_status('aajayagh','aajayagh/sc203-fixture',authenticate=lambda _:API(),sleep=delays.append)
        return result,calls,delays

    def test_connection_recovery_preserves_status(self):
        result,calls,delays=self.call([ConnectionError(),Timeout(),'RUNNING'])
        self.assertEqual((result,len(calls),delays),('RUNNING',3,[5,15]))

    def test_persistent_failure_bounded(self):
        with self.assertRaises(ConnectionError):
            self.call([ConnectionError(),ConnectionError(),ConnectionError(),'COMPLETE'])

    def test_http_rate_limit_recovers(self):
        error=HTTPError(response=SimpleNamespace(status_code=429))
        self.assertEqual(self.call([error,'QUEUED'])[0],'QUEUED')

    def test_http_auth_not_retried(self):
        with self.assertRaises(HTTPError):
            self.call([HTTPError(response=SimpleNamespace(status_code=403)),'COMPLETE'])

    def test_guard_failure_not_retried(self):
        with self.assertRaises(AssertionError):
            self.call([AssertionError('Guard failure'),'COMPLETE'])

    def test_scope_guard_before_api(self):
        with self.assertRaises(AssertionError):
            read_status('aajayagh','foreign/sc203-fixture',
                authenticate=lambda _:self.fail('API must not be called'),sleep=lambda _:None)

    def test_atomic_snapshot_during_concurrent_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'manifest.json';write_json(path,dict(generation=0,mirror=0,payload='x'*4096))
            errors=[];done=threading.Event()
            def reader():
                while not done.is_set():
                    try:
                        row=json.loads(path.read_text())
                        if row['generation']!=row['mirror']:errors.append('mixed snapshot')
                    except Exception as error:errors.append(type(error).__name__)
            thread=threading.Thread(target=reader);thread.start()
            try:
                for i in range(100):write_json(path,dict(generation=i,mirror=i,payload='x'*4096))
            finally:done.set();thread.join()
            self.assertEqual(errors,[])
            self.assertEqual(list(Path(directory).glob('*.tmp')),[])
            self.assertEqual(read_json(path)['generation'],99)

    def test_legacy_partial_read_is_bounded(self):
        with patch.object(Path,'read_text',side_effect=['','{"status":"COMPLETE"}']),patch('dispatch_io.time.sleep'):
            self.assertEqual(read_json('manifest.json')['status'],'COMPLETE')
        with patch.object(Path,'read_text',return_value=''),patch('dispatch_io.time.sleep') as sleep:
            with self.assertRaises(json.JSONDecodeError):read_json('manifest.json')
            self.assertEqual(sleep.call_count,5)


if __name__=='__main__':unittest.main()
