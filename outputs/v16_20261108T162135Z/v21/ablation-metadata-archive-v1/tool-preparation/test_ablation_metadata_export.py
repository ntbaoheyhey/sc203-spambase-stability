import copy
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from ablation_metadata_worker import export_one,sha


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.mount=self.root/'input/owner'
        for relative,data in [('ablation-scored/result.json',b'{"status":"synthetic"}\n'),
                              ('metrics/key/complete.json',b'{"synthetic":true}\n'),
                              ('codec/audio.wav',b'never copy this audio')]:
            path=self.mount/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        self.output=self.root/'output';self.output.mkdir()
        self.job=dict(name='ablation-score-1-1',ref='synthetic/owner',kernel_id=1,version=1,
            original_result=dict(sha256=sha(self.mount/'ablation-scored/result.json')),
            source_receipt=dict(sha256='b'*64),
            files=[dict(path='ablation-scored/result.json'),dict(path='metrics/key/complete.json')])

    def run_export(self):return export_one(self.job,self.root/'input',self.output)

    def test_exact_bytes_and_no_audio(self):
        record=self.run_export();self.assertEqual(len(record['files']),2)
        with tarfile.open(self.output/record['archive']['path']) as archive:
            self.assertEqual(len(archive.getmembers()),2)
            for pin in record['files']:
                self.assertEqual(archive.extractfile(self.job['name']+'/'+pin['path']).read(),
                                 (self.mount/pin['path']).read_bytes())
        self.assertEqual(record['audio_files_copied'],0)

    def test_missing_metadata_refuses(self):
        self.job['files'].append(dict(path='missing.json'))
        with self.assertRaisesRegex(ValueError,'inventory'):self.run_export()
        self.assertFalse(list(self.output.iterdir()))

    def test_unknown_metadata_refuses(self):
        (self.mount/'extra.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'inventory'):self.run_export()

    def test_modified_summary_refuses(self):
        (self.mount/'ablation-scored/result.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'Unique'):self.run_export()

    def test_unsafe_or_audio_members_refuse(self):
        for path in ['../escape.json','/absolute.json','codec/../escape.json','codec/audio.wav']:
            original=copy.deepcopy(self.job);self.job['files'].append(dict(path=path))
            with self.assertRaises(ValueError):self.run_export()
            self.job=original

    def test_existing_archive_is_preserved(self):
        record=self.run_export();path=self.output/record['archive']['path'];before=path.read_bytes()
        with self.assertRaises(FileExistsError):self.run_export()
        self.assertEqual(before,path.read_bytes())


if __name__=='__main__':unittest.main(verbosity=2)
