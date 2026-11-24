"""Synthetic metadata only; execute on Kaggle, never on the Mac."""
import hashlib
from pathlib import Path
import tempfile
import unittest

from sonic_panel.pareto_mount_scope import scoped_render_root


class MountScope(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.ref = 'approved/original-render'
        self.directory = 'blend-parallel-render'
        self.raw = b'{"synthetic":"metadata only"}\n'
        self.digest = hashlib.sha256(self.raw).hexdigest()
        self.original = self.base / 'notebooks' / self.ref / self.directory / 'result.json'
        self.original.parent.mkdir(parents=True)
        self.original.write_bytes(self.raw)
        self.echo = self.base / 'notebooks/approved/planner/echo' / self.directory / 'result.json'
        self.echo.parent.mkdir(parents=True)
        self.echo.write_bytes(self.raw)

    def resolve(self, ref=None):
        return scoped_render_root(self.base, self.ref if ref is None else ref, self.directory, self.digest)

    def test_planner_echo_cannot_select_waveform_owner(self):
        before = [(p, p.read_bytes(), p.stat().st_mtime_ns) for p in (self.original, self.echo)]
        self.assertEqual(self.resolve(), self.original.parent.parent)
        for p, raw, mtime in before:
            self.assertEqual(p.read_bytes(), raw)
            self.assertEqual(p.stat().st_mtime_ns, mtime)

    def test_missing_or_changed_original_never_uses_echo(self):
        self.original.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            self.resolve()
        self.original.unlink()
        with self.assertRaises(ValueError):
            self.resolve()

    def test_symlink_cannot_impersonate_original(self):
        self.original.unlink()
        self.original.symlink_to(self.echo)
        with self.assertRaises(ValueError):
            self.resolve()

    def test_duplicate_inside_bound_owner_is_rejected(self):
        extra = self.original.parent.parent / 'echo' / self.directory / 'result.json'
        extra.parent.mkdir(parents=True)
        extra.write_bytes(self.raw)
        with self.assertRaises(ValueError):
            self.resolve()

    def test_traversal_foreign_owner_and_wrong_directory_are_rejected(self):
        for ref in ('../planner', '/approved/original-render', 'approved/absent', 'a/b/c'):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                self.resolve(ref)
        with self.assertRaises(ValueError):
            scoped_render_root(self.base, self.ref, '../blend-parallel-render', self.digest)


if __name__ == '__main__':
    unittest.main()
