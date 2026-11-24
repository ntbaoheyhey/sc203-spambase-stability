import tempfile
from pathlib import Path
import unittest
from cache_export_worker import digest, export


class CacheExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inputs = self.root/'inputs'
        self.inputs.mkdir()
        self.source = self.inputs/'a.bin'
        self.source.write_bytes(b'original model bytes')
        self.spec = dict(files=[dict(name='a.bin', bytes=self.source.stat().st_size,
                              sha256=digest(self.source))], source_manifests=[])

    def test_exact_copy_and_exclusive_output(self):
        output = self.root/'output'
        result = export(self.spec, self.inputs, output)
        self.assertEqual(result['status'], 'VERIFIED_PRIVATE_CACHE_EXPORT')
        self.assertEqual((output/'a.bin').read_bytes(), self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, 'Preserve'):
            export(self.spec, self.inputs, output)

    def test_corrupt_source_rejected_before_copy(self):
        self.source.write_bytes(b'changed')
        output = self.root/'output'
        with self.assertRaisesRegex(ValueError, 'pinned bytes'):
            export(self.spec, self.inputs, output)
        self.assertFalse(output.exists())

    def test_duplicate_mount_rejected(self):
        duplicate = self.inputs/'duplicate'
        duplicate.mkdir()
        (duplicate/'a.bin').write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, 'Exactly one'):
            export(self.spec, self.inputs, self.root/'output')


if __name__ == '__main__':
    unittest.main(verbosity=2)
