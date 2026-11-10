"""Synthetic integrity tests; no real checkpoint, metric or remote operation."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from stage_metric_cache import stage


class CacheBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inputs = self.root/'input'
        self.inputs.mkdir()
        self.target = self.root/'cache'
        self.content = b'pinned-test-checkpoint'
        self.hash = hashlib.sha256(self.content).hexdigest()
        (self.inputs/'model.bin').write_bytes(self.content)
        self.spec = dict(metric_pins=[dict(sha256=self.hash)])
        self.manifest = dict(files=[dict(name='model.bin',bytes=len(self.content),sha256=self.hash)])

    def call(self):
        return stage(self.spec,self.manifest,self.inputs,self.target)

    def test_exact_copy_then_reuse(self):
        self.assertFalse(self.call()['files'][0]['reused'])
        self.assertEqual((self.target/self.hash).read_bytes(),self.content)
        self.assertTrue(self.call()['files'][0]['reused'])

    def test_corrupt_mount_stops_before_cache_creation(self):
        (self.inputs/'model.bin').write_bytes(b'corrupt')
        with self.assertRaises(AssertionError): self.call()
        self.assertFalse(self.target.exists())

    def test_unknown_model_pin_is_rejected(self):
        self.spec['metric_pins'][0]['sha256'] = '0'*64
        with self.assertRaises(AssertionError): self.call()

    def test_existing_corrupt_cache_is_not_replaced(self):
        self.target.mkdir()
        (self.target/self.hash).write_bytes(b'keep evidence')
        with self.assertRaises(AssertionError): self.call()
        self.assertEqual((self.target/self.hash).read_bytes(),b'keep evidence')

    def test_duplicate_mount_is_rejected(self):
        (self.inputs/'another').mkdir()
        (self.inputs/'another/model.bin').write_bytes(self.content)
        with self.assertRaises(AssertionError): self.call()


if __name__ == '__main__':
    unittest.main()
