import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from codec_score_owners import replacement_owner


class OwnerGuards(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.original, self.failed, self.replacement = [self.base/n for n in ['original', 'failed', 'replacement']]
        self.spec = dict(script_sha256='script-pin', payload_sha256='payload-pin', kernels=['owner/input'], datasets=[], gpu=False, timeout_s=43200)
        for folder in [self.original, self.failed, self.replacement]:
            folder.mkdir()
            self.put(folder/'spec.json', self.spec)
            self.put(folder/'inputs.json', {'rows': [{'source_id': 'source1'}]})
            self.put(folder/'latest-status.json', {'status': 'ERROR'})
            self.put(folder/'metadata-collection.json', {'status': 'ERROR', 'files': []})
        self.put(self.replacement/'latest-status.json', {'status': 'COMPLETE'})
        self.put(self.replacement/'metadata-collection.json', {'status': 'COMPLETE', 'files': ['sealed-output']})
        bootstrap = self.base/'bootstrap.json'
        self.put(bootstrap, {'status': 'PASS'})
        self.record = dict(original=str(self.original), failed_recovery=str(self.failed), replacement=str(self.replacement),
            immutable_script_sha256='script-pin', immutable_payload_sha256='payload-pin',
            bootstrap=dict(path=str(bootstrap), sha256=hashlib.sha256(bootstrap.read_bytes()).hexdigest()))

    def put(self, path, value):
        path.write_text(json.dumps(value))

    def test_explicit_completed_recovery(self):
        self.assertEqual(replacement_owner(self.original, self.record), self.replacement)

    def test_running_or_complete_original_cannot_be_replaced(self):
        for status in ['RUNNING', 'QUEUED', 'COMPLETE']:
            self.put(self.original/'latest-status.json', {'status': status})
            with self.assertRaises(ValueError):
                replacement_owner(self.original, self.record)

    def test_existing_failed_output_requires_reconciliation(self):
        self.put(self.failed/'metadata-collection.json', {'status': 'ERROR', 'files': ['partial-metric']})
        with self.assertRaises(ValueError):
            replacement_owner(self.original, self.record)

    def test_runtime_source_and_pending_guards(self):
        self.put(self.replacement/'spec.json', dict(self.spec, payload_sha256='changed'))
        with self.assertRaises(ValueError):
            replacement_owner(self.original, self.record)
        self.put(self.replacement/'spec.json', self.spec)
        self.put(self.replacement/'inputs.json', {'rows': [{'source_id': 'different'}]})
        with self.assertRaises(ValueError):
            replacement_owner(self.original, self.record)
        self.put(self.replacement/'inputs.json', json.loads((self.original/'inputs.json').read_text()))
        self.put(self.replacement/'latest-status.json', {'status': 'RUNNING'})
        with self.assertRaises(ValueError):
            replacement_owner(self.original, self.record)
