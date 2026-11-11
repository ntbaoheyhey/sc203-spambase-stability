"""Mounted evidence ambiguity and runtime identity must fail before model use."""
import json
from pathlib import Path
import tempfile
import unittest

from train_ec_owner_v22 import unique_pin, check_runtime
from sonic_panel.fgd_contracts import sha256_file


class MountContracts(unittest.TestCase):
    def test_exact_mount_and_corruption(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root/'train-audio/result.json'
            path.parent.mkdir()
            path.write_text('{}\n')
            pin = dict(sha256=sha256_file(path), bytes=path.stat().st_size)
            self.assertEqual(unique_pin(root, 'train-audio/result.json', pin), path)
            path.write_text('[]\n')
            with self.assertRaises(ValueError):
                unique_pin(root, 'train-audio/result.json', pin)

    def test_ambiguous_and_symlink_mounts_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for sub in ('a', 'b'):
                (root/sub).mkdir()
                (root/sub/'weights').write_bytes(b'fixed')
            pin = dict(sha256=sha256_file(root/'a/weights'))
            with self.assertRaises(ValueError):
                unique_pin(root, 'weights', pin)
            (root/'weights-link').symlink_to(root/'a/weights')
            with self.assertRaises(ValueError):
                unique_pin(root, 'weights-link', pin)

    def test_runtime_account_binding(self):
        runtime = dict(status='PASS_OFFLINE_PINNED_BOOTSTRAP', target_account='lquangnhtt',
            runtime=dict(device_for_metrics='cpu'))
        check_runtime(runtime, 'lquangnhtt')
        with self.assertRaises(ValueError):
            check_runtime(runtime, 'sirvesta128')
        runtime['status'] = 'FAIL'
        with self.assertRaises(ValueError):
            check_runtime(runtime, 'lquangnhtt')


if __name__ == '__main__':
    unittest.main()
