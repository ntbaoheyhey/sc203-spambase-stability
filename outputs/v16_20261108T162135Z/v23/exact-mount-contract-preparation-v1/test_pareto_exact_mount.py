import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from pareto_exact_mount import exact_report

class Contracts(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.owner='owner/original'
        self.name='blend-parallel-render'
        self.p=self.root/'notebooks'/self.owner/self.name/'result.json'
        self.p.parent.mkdir(parents=True)
        self.data=b'{"status":"original"}'
        self.p.write_bytes(self.data)
        self.digest=hashlib.sha256(self.data).hexdigest()
    def locate(self,**kw):
        return exact_report(self.root,self.owner,self.name,self.digest,**kw)
    def test_exact_owner_without_traversal(self):
        echo=self.root/'notebooks'/'planner'/'echo'/self.name/'result.json'
        echo.parent.mkdir(parents=True); echo.write_bytes(self.data)
        with patch.object(Path,'rglob',side_effect=AssertionError('Unrelated tree traversed')), patch.object(Path,'glob',side_effect=AssertionError('Unrelated tree traversed')):
            self.assertEqual(self.locate(),self.p)
    def test_changed_original_does_not_use_echo(self):
        echo=self.root/'notebooks'/'planner'/'echo'/self.name/'result.json'
        echo.parent.mkdir(parents=True); echo.write_bytes(self.data)
        self.p.write_bytes(b'changed')
        with self.assertRaises(ValueError): self.locate()
    def test_invalid_identity_or_path(self):
        for owner in ('../original','owner/../original','/owner/original','owner'):
            with self.assertRaises(ValueError): exact_report(self.root,owner,self.name,self.digest)
        with self.assertRaises(ValueError): exact_report(self.root,self.owner,'../report',self.digest)
        with self.assertRaises(ValueError): exact_report(self.root,self.owner,self.name,'not-a-hash')
    def test_report_symlink_refused(self):
        target=self.root/'echo.json';target.write_bytes(self.data)
        self.p.unlink();self.p.symlink_to(target)
        with self.assertRaises(ValueError):self.locate()
    def test_parent_symlink_refused(self):
        old=self.p.parent;new=old.with_name('saved')
        old.rename(new);old.symlink_to(new,target_is_directory=True)
        with self.assertRaises(ValueError):self.locate()
    def test_missing_owner_never_falls_back(self):
        self.p.unlink()
        with self.assertRaises(ValueError):self.locate()
    def test_bounded_metadata(self):
        with self.assertRaises(ValueError):self.locate(max_bytes=len(self.data)-1)
        with self.assertRaises(ValueError):self.locate(max_bytes=0)
        self.assertEqual(self.locate(max_bytes=len(self.data)),self.p)
    def test_reuse_preserves_original(self):
        before=self.p.stat().st_mtime_ns
        self.locate();self.locate()
        self.assertEqual(self.p.read_bytes(),self.data)
        self.assertEqual(self.p.stat().st_mtime_ns,before)
