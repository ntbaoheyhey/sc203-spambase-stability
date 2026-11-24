"""Synthetic original-mount identity and preservation tests."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from train_partition_audio_reuse_v22 import original_mounts


class OriginalMountTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.payload = b'{"status":"COMPLETE_VERIFIED_TRAIN_AUDIO"}'
        self.path = self.root / 'original/fgd-audio/result.json'
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(self.payload)
        self.layout = dict(retained_owners=[dict(name='owner', result=dict(sha256=hashlib.sha256(self.payload).hexdigest()))],
                           reuse_shards={'data/00001.parquet': dict(owner='owner')})
        self.part = dict(reuse_shards=['data/00001.parquet'])

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_original_reused_without_rewrite(self):
        before = self.path.stat().st_mtime_ns
        self.assertEqual(original_mounts(self.layout, self.part, self.root), {'owner': str(self.root / 'original')})
        self.assertEqual(self.path.read_bytes(), self.payload)
        self.assertEqual(self.path.stat().st_mtime_ns, before)

    def test_changed_or_missing_original_is_not_downloaded(self):
        self.path.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Missing or ambiguous'):
            original_mounts(self.layout, self.part, self.root)

    def test_ambiguous_original_refused(self):
        second = self.root / 'other/fgd-audio/result.json'
        second.parent.mkdir(parents=True)
        second.write_bytes(self.payload)
        with self.assertRaisesRegex(ValueError, 'Missing or ambiguous'):
            original_mounts(self.layout, self.part, self.root)

    def test_symlink_refused(self):
        self.path.rename(self.path.with_suffix('.saved'))
        self.path.symlink_to(self.path.with_suffix('.saved'))
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            original_mounts(self.layout, self.part, self.root)

    def test_no_reuse_has_no_mount_dependency(self):
        self.assertEqual(original_mounts(self.layout, dict(reuse_shards=[]), self.root), {})


if __name__ == '__main__':
    unittest.main()
