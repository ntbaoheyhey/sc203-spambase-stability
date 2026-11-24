"""Synthetic byte transport only: never load audio, metrics or model tensors."""
import hashlib
from pathlib import Path
import tempfile
import unittest

import requests
from src.lanes.c3.ext_transport_v33 import download_verified, RangeIntegrityError


class Reply:
    def __init__(self, status, headers, blocks):
        self.status_code, self.headers, self.blocks = status, headers, blocks

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(response=self)

    def iter_content(self, chunk_size):
        for block in self.blocks:
            if isinstance(block, Exception):
                raise block
            yield block


class ArchiveTransportTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[3] / 'outputs/lanes/c3'
        self.temp = tempfile.TemporaryDirectory(dir=root, prefix='transport-test-')
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'archive.bin'
        self.data = b'0123456789ABCDEF'
        self.requests = []

    def run_download(self, replies, **kwargs):
        iterator = iter(replies)
        def get(url, **options):
            self.requests.append(options['headers'])
            return next(iterator)
        return download_verified('https://example.invalid/archive', self.path, len(self.data),
                                 hashlib.md5(self.data).hexdigest(), get=get,
                                 sleep=lambda _: None, chunk_bytes=8, **kwargs)

    def reply(self, start, end, blocks=None, etag='"fixed"'):
        return Reply(206, {'Content-Range': f'bytes {start}-{end}/16',
                          'Content-Length': str(end - start + 1), 'ETag': etag},
                     blocks if blocks is not None else [self.data[start:end + 1]])

    def test_interrupted_range_resumes_exact_written_prefix(self):
        result = self.run_download([
            self.reply(0, 7, [self.data[:3], requests.exceptions.ChunkedEncodingError()]),
            self.reply(3, 10), self.reply(11, 15)])
        self.assertEqual(self.path.read_bytes(), self.data)
        self.assertEqual([r['Range'] for r in self.requests], ['bytes=0-7', 'bytes=3-10', 'bytes=11-15'])
        self.assertEqual(self.requests[1]['If-Range'], '"fixed"')
        self.assertEqual(result['sha256'], hashlib.sha256(self.data).hexdigest())
        self.assertEqual(result['transport']['events'][0]['bytes_preserved'], 3)

    def test_wrong_content_range_never_appends(self):
        with self.assertRaises(RangeIntegrityError):
            self.run_download([self.reply(0, 7), self.reply(7, 14)])
        self.assertEqual(self.path.read_bytes(), self.data[:8])

    def test_ignored_resume_range_never_appends_full_body(self):
        with self.assertRaises(RangeIntegrityError):
            self.run_download([self.reply(0, 7), Reply(200, {'ETag': '"fixed"'}, [self.data])])
        self.assertEqual(self.path.read_bytes(), self.data[:8])

    def test_changed_etag_never_mixes_representations(self):
        with self.assertRaises(RangeIntegrityError):
            self.run_download([self.reply(0, 7), self.reply(8, 15, etag='"changed"')])
        self.assertEqual(self.path.read_bytes(), self.data[:8])

    def test_weak_etag_cannot_authorize_combining_ranges(self):
        with self.assertRaises(RangeIntegrityError):
            self.run_download([self.reply(0, 7, etag='W/"weak"')])
        self.assertEqual(self.path.stat().st_size, 0)

    def test_old_last_modified_and_origin_date_allow_resume_without_etag(self):
        replies = [self.reply(0, 7), self.reply(8, 15)]
        for reply in replies:
            reply.headers.pop('ETag')
            reply.headers.update({'Last-Modified': 'Sat, 20 Dec 2025 02:36:39 GMT',
                                  'Date': 'Fri, 20 Nov 2026 14:00:00 GMT'})
        result = self.run_download(replies)
        self.assertEqual(self.requests[1]['If-Range'], 'Sat, 20 Dec 2025 02:36:39 GMT')
        self.assertEqual(result['transport']['validator'][0], 'last_modified')

    def test_recent_date_is_not_assumed_strong(self):
        reply = self.reply(0, 7)
        reply.headers.pop('ETag')
        reply.headers.update({'Last-Modified': 'Fri, 20 Nov 2026 13:59:59 GMT',
                              'Date': 'Fri, 20 Nov 2026 14:00:00 GMT'})
        with self.assertRaises(RangeIntegrityError):
            self.run_download([reply])
        self.assertEqual(self.path.stat().st_size, 0)

    def test_full_checksum_rejects_same_length_corruption(self):
        with self.assertRaises(RangeIntegrityError):
            self.run_download([self.reply(0, 7), self.reply(8, 15, [b'xxxxxxxx'])])
        self.assertEqual(self.path.stat().st_size, 16)

    def test_transient_http_is_retried_without_writing_error_body(self):
        result = self.run_download([Reply(503, {'Retry-After': '1'}, [b'error']),
                                    self.reply(0, 7), self.reply(8, 15)])
        self.assertEqual(result['bytes'], 16)
        self.assertEqual(self.requests[0]['Range'], self.requests[1]['Range'])

    def test_retry_limit_preserves_prefix(self):
        failures = [Reply(503, {}, []) for _ in range(2)]
        with self.assertRaises(RuntimeError):
            self.run_download([self.reply(0, 7), *failures], max_failures=2)
        self.assertEqual(self.path.read_bytes(), self.data[:8])

    def test_existing_file_is_never_overwritten(self):
        self.path.write_bytes(b'evidence')
        with self.assertRaises(FileExistsError):
            self.run_download([])
        self.assertEqual(self.path.read_bytes(), b'evidence')


if __name__ == '__main__':
    unittest.main()
