"""Synthetic tests for metadata transport integrity and evidence preservation."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

from stage_original_metadata_v22 import restore, sha


class Staging(unittest.TestCase):
    def fixture(self, root, members=None, pins=None):
        members = members or [('outputs/original/result.json', b'{"sealed":true}\n', 'file')]
        archive = root/'metadata.tar.gz'
        listing = root/'members.json'
        with tarfile.open(archive,'w:gz') as stream:
            for name, body, kind in members:
                info = tarfile.TarInfo(name)
                if kind == 'link':
                    info.type, info.linkname = tarfile.SYMTYPE, '/tmp/forbidden'
                    stream.addfile(info)
                else:
                    info.size = len(body)
                    stream.addfile(info,io.BytesIO(body))
        if pins is None:
            pins = [dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for n,b,k in members]
        listing.write_text(json.dumps(dict(schema='sc203-original-train-dev-metadata-v22',files=pins,
            scientific_metric_calls=0,audio_files=0,model_files=0)))
        return archive,dict(bytes=archive.stat().st_size,sha256=sha(archive)),listing,dict(sha256=sha(listing))

    def test_restore_reuse_preserves_mtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); args = self.fixture(root); out=root/'out'
            self.assertEqual(restore(*args,out)['created'],1)
            target=out/'outputs/original/result.json'; before=target.stat().st_mtime_ns
            self.assertEqual(restore(*args,out)['reused'],1)
            self.assertEqual(target.stat().st_mtime_ns,before)

    def test_conflict_no_partial_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); args=self.fixture(root,[('a.json',b'1','file'),('b.json',b'2','file')]); out=root/'out';out.mkdir()
            (out/'b.json').write_bytes(b'original')
            with self.assertRaisesRegex(ValueError,'Existing evidence'):
                restore(*args,out)
            self.assertFalse((out/'a.json').exists())
            self.assertEqual((out/'b.json').read_bytes(),b'original')

    def test_traversal_absolute_audio_and_symlink_refused(self):
        for name,kind in [('../escape.json','file'),('/escape.json','file'),('audio.wav','file'),('link.json','link')]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);args=self.fixture(root,[(name,b'1',kind)]);out=root/'out'
                with self.assertRaises(ValueError):restore(*args,out)
                self.assertFalse(out.exists())

    def test_duplicate_and_missing_members_refused(self):
        for members,pins in [([('a.json',b'1','file')]*2,None),
            ([('a.json',b'1','file')],[dict(path='b.json',bytes=1,sha256=hashlib.sha256(b'1').hexdigest())])]:
            with self.subTest(members=members), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);args=self.fixture(root,members,pins)
                with self.assertRaises(ValueError):restore(*args,root/'out')
                self.assertFalse((root/'out').exists())

    def test_archive_and_listing_and_member_corruption(self):
        for which in ('archive','listing','member'):
            with self.subTest(which=which), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);args=list(self.fixture(root))
                if which=='archive':args[1]['sha256']='0'*64
                elif which=='listing':args[3]['sha256']='0'*64
                else:
                    data=json.loads(args[2].read_text());data['files'][0]['sha256']='0'*64
                    args[2].write_text(json.dumps(data));args[3]['sha256']=sha(args[2])
                with self.assertRaises(ValueError):restore(*args,root/'out')
                self.assertFalse((root/'out').exists())

    def test_stop_and_destination_symlink(self):
        for stop in (True,False):
            with self.subTest(stop=stop), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);args=self.fixture(root);out=root/'out';out.mkdir()
                if stop:(out/'STOP').write_text('pause')
                else:(out/'outputs').symlink_to(root/'outside',target_is_directory=True)
                with self.assertRaises(ValueError):restore(*args,out)
                self.assertFalse((root/'outside').exists())


if __name__=='__main__':
    unittest.main()
