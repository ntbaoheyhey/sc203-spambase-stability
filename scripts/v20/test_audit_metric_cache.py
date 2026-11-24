"""Synthetic refusal controls for the pre-analysis request audit."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from audit_metric_cache import snapshot, closeout


def entry(base, number):
    request = dict(invented=number)
    key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
    folder = Path(base)/'metrics'/key
    folder.mkdir(parents=True)
    (folder/'intent.json').write_text(json.dumps(request))
    result = json.dumps(dict(request=request, value=number)).encode()
    (folder/'result.json').write_bytes(result)
    (folder/'complete.json').write_text(json.dumps(dict(result_sha256=hashlib.sha256(result).hexdigest())))
    return folder


class Seals(unittest.TestCase):
    def test_imported_and_new(self):
        with tempfile.TemporaryDirectory() as base:
            entry(base, 1)
            prior = snapshot(base)
            entry(base, 2)
            report = closeout(prior, base)
            self.assertEqual((report['sealed_requests'], report['imported_requests'], report['new_requests']), (2, 1, 1))

    def test_unsealed_and_corrupted_refused(self):
        with tempfile.TemporaryDirectory() as base:
            folder = entry(base, 1)
            (folder/'result.json').write_text('{}')
            with self.assertRaises(AssertionError): snapshot(base)
            (folder/'result.json').unlink()
            with self.assertRaises(AssertionError): snapshot(base)

    def test_resealed_import_change_refused(self):
        with tempfile.TemporaryDirectory() as base:
            folder = entry(base, 1)
            prior = snapshot(base)
            data = json.loads((folder/'result.json').read_text())
            data['value'] = 3
            raw = json.dumps(data).encode()
            (folder/'result.json').write_bytes(raw)
            (folder/'complete.json').write_text(json.dumps(dict(result_sha256=hashlib.sha256(raw).hexdigest())))
            with self.assertRaises(AssertionError): closeout(prior, base)

    def test_request_key_mismatch_refused(self):
        with tempfile.TemporaryDirectory() as base:
            folder = entry(base, 1)
            folder.rename(folder.with_name('0'*64))
            with self.assertRaises(AssertionError): snapshot(base)


if __name__ == '__main__': unittest.main()
