"""Transport controls for immutable metadata intake; no numerical execution."""
import hashlib
import io
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
from contextlib import redirect_stdout

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c4'))
import intake_v33_dft0_renderer as reader
import requests


class BoundedMetadataReadTests(unittest.TestCase):
    def run_read(self, responses, payload=b'verified metadata', pages=None):
        page = SimpleNamespace(files=[SimpleNamespace(file_name='result.json', url='private-url')])
        with patch.object(reader, 'output_pages', side_effect=pages or [[page]] * 3) as listing, \
             patch('requests.get', side_effect=responses) as get, patch('time.sleep'), redirect_stdout(io.StringIO()):
            value = reader.remote_small(None, 'owner/sc203-result', 'result.json', hashlib.sha256(payload).hexdigest())
        return value, listing.call_count, get.call_count

    def response(self, chunks):
        response = MagicMock()
        response.__enter__.return_value = response
        response.iter_content.side_effect = lambda _: iter(chunks)
        return response

    def test_refreshes_url_after_read_timeout(self):
        broken = self.response([])
        broken.iter_content.side_effect = requests.exceptions.ConnectionError('read timeout')
        value, listings, requests_count = self.run_read([broken, self.response([b'verified metadata'])])
        self.assertEqual(value, b'verified metadata')
        self.assertEqual((listings, requests_count), (2, 2))

    def test_hash_mismatch_is_not_retried(self):
        with self.assertRaisesRegex(AssertionError, 'hash mismatch'):
            self.run_read([self.response([b'wrong'])])

    def test_size_limit_is_not_relaxed(self):
        with self.assertRaisesRegex(AssertionError, 'exceeded'):
            self.run_read([self.response([b'x' * 5_000_000])])

    def test_duplicate_output_rejected_before_download(self):
        entry = SimpleNamespace(file_name='result.json', url='private-url')
        with self.assertRaisesRegex(AssertionError, 'exactly one'):
            self.run_read([], pages=[[SimpleNamespace(files=[entry, entry])]])

    def test_transport_failures_are_bounded(self):
        with self.assertRaises(requests.exceptions.Timeout):
            self.run_read([requests.exceptions.Timeout('timeout')] * 3)


if __name__ == '__main__':
    unittest.main()
