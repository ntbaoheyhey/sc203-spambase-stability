"""Protect historical record hashes across the transport-only resume adapter."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.staged_latents_v33 import SELF, original_resume_spec, validate_extension


class StagedProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.original = {'worker.py': 'a' * 64, 'resume.py': 'b' * 64}
        self.record = dict(row_id='retained', source_hashes=self.original)
        self.raw = json.dumps(self.record).encode()
        self.spec = dict(parent_source_hashes=self.original,
            source_hashes=dict(self.original, **{SELF: 'c' * 64}),
            items=[{'row_id': 'retained'}, {'row_id': 'missing'}],
            resume_receipts=[{'row_id': 'retained', 'sha256': hashlib.sha256(self.raw).hexdigest()}],
            staged_inputs={'record_sha256': {'missing': 'd' * 64}})

    def test_numerical_source_and_missing_membership_cannot_change(self):
        validate_extension(self.spec)
        for change in ['source', 'membership']:
            spec = copy.deepcopy(self.spec)
            if change == 'source':
                spec['source_hashes']['worker.py'] = '0' * 64
            else:
                spec['staged_inputs']['record_sha256']['retained'] = 'd' * 64
            with self.subTest(change=change), self.assertRaises(AssertionError):
                validate_extension(spec)

    def test_original_record_is_required_without_relabelling(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3') as temp:
            path = Path(temp) / 'record.json'; path.write_bytes(self.raw)
            adjusted = original_resume_spec(self.spec, path)
            self.assertEqual(adjusted['source_hashes'], self.original)
            self.assertEqual(path.read_bytes(), self.raw)
            path.write_text(json.dumps(dict(self.record, source_hashes=self.spec['source_hashes'])))
            with self.assertRaises(AssertionError):
                original_resume_spec(self.spec, path)


if __name__ == '__main__':
    unittest.main()
