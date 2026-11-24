"""Infrastructure fixture: nested wheel ZIP must not replace the outer TAR."""
import hashlib
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/lanes/c3'))
from verify_bootstrap_archive import verify_archive


class ArchiveContract(unittest.TestCase):
    def test_tar_containing_wheel_and_pinned_hash(self):
        wheel = io.BytesIO()
        with zipfile.ZipFile(wheel,'w') as archive:
            archive.writestr('example/__init__.py','# infrastructure fixture')
        wheel_bytes = wheel.getvalue()
        raw = io.BytesIO()
        with tarfile.open(fileobj=raw,mode='w') as archive:
            member = tarfile.TarInfo('wheels/example.whl')
            member.size = len(wheel_bytes)
            archive.addfile(member,io.BytesIO(wheel_bytes))
        body = raw.getvalue()
        spec = dict(archive_size=len(body),archive_sha256=hashlib.sha256(body).hexdigest(),
            wheels=[dict(filename='example.whl',size=len(wheel_bytes),
                sha256=hashlib.sha256(wheel_bytes).hexdigest())])
        directory = ROOT/'.qa/c3'
        directory.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=directory) as temporary:
            path = Path(temporary)/'offline-wheels.bin'
            path.write_bytes(body)
            self.assertTrue(zipfile.is_zipfile(path))
            got = verify_archive(path,spec)
            self.assertEqual(got['wheel_count'],1)
            self.assertEqual(got['archive_format'],'tar')
            broken = dict(spec,archive_sha256='0'*64)
            with self.assertRaises(AssertionError):
                verify_archive(path,broken)


if __name__ == '__main__':
    unittest.main()
