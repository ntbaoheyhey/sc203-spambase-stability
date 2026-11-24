import copy
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from ablation_metadata_worker import export_one,sha
from ablation_metadata_import import import_verified


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.mount=self.root/'input/source';self.mount.mkdir(parents=True)
        for relative,data in [('ablation-scored/result.json',b'{"status":"synthetic"}\n'),('metrics/key/complete.json',b'{"sealed":true}\n')]:
            path=self.mount/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        self.exports=self.root/'exports';self.exports.mkdir()
        self.job=dict(name='ablation-score-1-1',ref='synthetic/owner',kernel_id=1,version=1,original_result=dict(sha256=sha(self.mount/'ablation-scored/result.json')),source_receipt=dict(sha256='b'*64),files=[dict(path='ablation-scored/result.json'),dict(path='metrics/key/complete.json')])
        self.record=export_one(self.job,self.root/'input',self.exports)
        self.archive=self.exports/self.record['archive']['path']
        self.output=self.root/'collected'

    def test_exact_import_and_safe_resume(self):
        first=import_verified(self.archive,self.record,self.output)
        self.assertEqual(first,import_verified(self.archive,self.record,self.output))
        for row in first:self.assertEqual(sha(row['path']),row['sha256'])

    def test_conflict_preserved_and_no_partial_write(self):
        target=self.output/'metrics/key/complete.json';target.parent.mkdir(parents=True)
        target.write_bytes(b'conflict')
        with self.assertRaisesRegex(ValueError,'Existing'):import_verified(self.archive,self.record,self.output)
        self.assertEqual(target.read_bytes(),b'conflict')
        self.assertFalse((self.output/'ablation-scored/result.json').exists())

    def test_corrupt_archive_refused(self):
        self.archive.write_bytes(self.archive.read_bytes()+b'corrupt')
        with self.assertRaisesRegex(ValueError,'Archive bytes'):import_verified(self.archive,self.record,self.output)
        self.assertFalse(self.output.exists())

    def test_member_hash_refused(self):
        self.record['files'][0]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'SHA256'):import_verified(self.archive,self.record,self.output)
        self.assertFalse(self.output.exists())

    def test_unsafe_inventory_refused(self):
        for name in ['../escape.json','/escape.json','audio.wav']:
            record=copy.deepcopy(self.record);record['files'][0]['path']=name
            with self.assertRaises(ValueError):import_verified(self.archive,record,self.output)

    def test_symlink_member_refused(self):
        changed=self.root/'link.tar.gz'
        with tarfile.open(self.archive,'r:gz') as source,tarfile.open(changed,'w:gz') as dest:
            for old in source.getmembers():
                new=tarfile.TarInfo(old.name);new.size=old.size
                if old.name.endswith('complete.json'):
                    new.type=tarfile.SYMTYPE;new.linkname='/tmp/forbidden'
                    dest.addfile(new)
                else:dest.addfile(new,io.BytesIO(source.extractfile(old).read()))
        self.record['archive'].update(sha256=sha(changed),bytes=changed.stat().st_size)
        with self.assertRaisesRegex(ValueError,'Unsafe member'):import_verified(changed,self.record,self.output)
        self.assertFalse(self.output.exists())

    def test_summary_identity_refused(self):
        self.record['original_result_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'summary identity'):import_verified(self.archive,self.record,self.output)
        self.assertFalse(self.output.exists())


if __name__=='__main__':unittest.main(verbosity=2)
