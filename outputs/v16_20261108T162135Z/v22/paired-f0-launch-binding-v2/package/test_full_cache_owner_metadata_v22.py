"""Integrity tests for moving only hash-pinned owner metadata."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from full_cache_owner_metadata_v22 import stage_original_results


class MetadataTransport(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.inputs, self.output = root/'input', root/'output'
        self.output.mkdir()
        self.source = self.inputs/'notebooks/account/original/train-audio/result.json'
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b'{"immutable": true}\n')
        self.record = dict(owner_ref='account/original', logical_name='train-audio/result.json',
            pin=dict(path='evidence/original.json', sha256=hashlib.sha256(self.source.read_bytes()).hexdigest()))

    def stage(self, records=None):
        return stage_original_results([self.record] if records is None else records, self.inputs, self.output)

    def test_exact_and_reuse(self):
        self.assertEqual(self.stage()['created'], 1)
        self.assertEqual(self.stage()['reused'], 1)
        self.assertEqual((self.output/'evidence/original.json').read_bytes(), self.source.read_bytes())

    def test_changed_hash(self):
        self.record['pin']['sha256'] = '0'*64
        with self.assertRaises(ValueError):
            self.stage()
        self.assertFalse((self.output/'evidence').exists())

    def test_wrong_owner(self):
        self.record['owner_ref'] = 'account/another'
        with self.assertRaises(ValueError):
            self.stage()

    def test_conflict_preserved(self):
        target = self.output/'evidence/original.json'
        target.parent.mkdir()
        target.write_bytes(b'existing evidence')
        with self.assertRaises(ValueError):
            self.stage()
        self.assertEqual(target.read_bytes(), b'existing evidence')

    def test_traversal(self):
        self.record['pin']['path'] = '../escape.json'
        with self.assertRaises(ValueError):
            self.stage()

    def test_symlink(self):
        (self.output/'evidence').symlink_to(self.source.parent, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.stage()

    def test_duplicate_preflight(self):
        with self.assertRaises(ValueError):
            self.stage([self.record, copy.deepcopy(self.record)])
        self.assertFalse((self.output/'evidence').exists())


if __name__ == '__main__':
    unittest.main()
