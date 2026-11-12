"""Metadata-only transport tests; execute on Kaggle, never run a gate."""
import hashlib
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sonic_panel.f0_gate_bound_mounts import OriginalGateMounts


class BoundGateMountContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.mount = OriginalGateMounts(self.root, 'allowed/wheels', 'allowed/evidence')
        self.wheel = self.root / 'datasets/allowed/wheels/offline-wheels.bin'
        self.wheel.parent.mkdir(parents=True)
        self.wheel.write_bytes(b'wheel-fixture')
        self.metadata = self.root / 'datasets/allowed/evidence/baseline-members.json'
        self.metadata.parent.mkdir(parents=True)
        self.metadata.write_bytes(b'{"fixture":true}\n')
        self.pin = dict(sha256=hashlib.sha256(self.metadata.read_bytes()).hexdigest(),
                        bytes=self.metadata.stat().st_size)

    def test_exact_original_files_without_recursive_traversal(self):
        with patch.object(Path, 'rglob', side_effect=AssertionError('No global scan')):
            self.assertEqual(list(self.mount.wheel_candidates('offline-wheels.bin')), [self.wheel])
            self.assertEqual(self.mount.unique_pin(self.root, self.metadata.name, self.pin), self.metadata)

    def test_changed_original_bytes_rejected(self):
        self.metadata.write_bytes(self.metadata.read_bytes().replace(b'true', b'null'))
        with self.assertRaises(ValueError):
            self.mount.unique_pin(self.root, self.metadata.name, self.pin)

    def test_changed_original_size_rejected(self):
        with self.assertRaises(ValueError):
            self.mount.unique_pin(self.root, self.metadata.name, dict(self.pin, bytes=0))

    def test_missing_original_file_rejected(self):
        with self.assertRaises(ValueError):
            self.mount.unique_pin(self.root, 'f0-members.json', self.pin)

    def test_unknown_or_foreign_lookup_rejected(self):
        for root, name in ((self.root, '../baseline-members.json'),
                           (self.root, 'other.json'), (self.root / 'foreign', self.metadata.name)):
            with self.assertRaises(ValueError):
                self.mount.unique_pin(root, name, self.pin)
        with self.assertRaises(ValueError):
            list(self.mount.wheel_candidates('other.bin'))

    def test_symlink_in_bound_path_rejected(self):
        alias = self.root / 'datasets/allowed/alias'
        alias.symlink_to(self.metadata.parent, target_is_directory=True)
        mount = OriginalGateMounts(self.root, 'allowed/wheels', 'allowed/alias')
        with self.assertRaises(ValueError):
            mount.unique_pin(self.root, self.metadata.name, self.pin)

    def test_invalid_reference_and_mount_root_rejected(self):
        for ref in ('allowed/../evidence', '/allowed/evidence', 'allowed'):
            with self.assertRaises(ValueError):
                OriginalGateMounts(self.root, 'allowed/wheels', ref)
        with self.assertRaises(ValueError):
            OriginalGateMounts('relative', 'allowed/wheels', 'allowed/evidence')

    def test_original_delegates_restored_after_failure(self):
        sentinel = lambda *args: None
        bootstrap = SimpleNamespace(Path=Path)
        train = SimpleNamespace(unique_pin=sentinel)
        with self.assertRaisesRegex(RuntimeError, 'preserved failure'):
            with self.mount.installed(bootstrap, train):
                self.assertEqual(list(bootstrap.Path(self.root).rglob('offline-wheels.bin')), [self.wheel])
                self.assertEqual(bootstrap.Path('ordinary-path'), Path('ordinary-path'))
                self.assertEqual(train.unique_pin(self.root, self.metadata.name, self.pin), self.metadata)
                raise RuntimeError('preserved failure')
        self.assertIs(bootstrap.Path, Path)
        self.assertIs(train.unique_pin, sentinel)
