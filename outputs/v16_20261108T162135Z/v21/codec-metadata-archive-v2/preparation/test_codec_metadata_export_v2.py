"""Transport recovery preserves exact original members and fails closed."""
import tarfile
import unittest
from unittest.mock import patch
import codec_metadata_export_worker_v2 as recovery
from test_codec_metadata_export import ExportTests as OriginalTests


class RecoveryTests(OriginalTests):
    def run_export(self):
        return recovery.export_one(self.job, self.root/'input', self.output)

    def add_auxiliary(self):
        self.job['diagnosed_mount_extras'] = ['__output__.json']
        self.job['inventory_diagnosis'] = {'path':'original/diagnosis.json', 'sha256':'c'*64}
        extra = self.mount/'__output__.json'
        extra.write_text('{"platform":true}')
        return extra

    def test_diagnosed_auxiliary_preserved_but_not_original_member(self):
        extra = self.add_auxiliary()
        before = extra.read_bytes()
        record = self.run_export()
        self.assertEqual(extra.read_bytes(), before)
        self.assertEqual(record['mounted_auxiliary'][0]['sha256'], recovery.sha(extra))
        self.assertEqual({p['path'] for p in record['files']}, {p['path'] for p in self.job['files']})
        with tarfile.open(self.output/record['archive']['path']) as archive:
            self.assertFalse(any(m.name.endswith('__output__.json') for m in archive))

    def test_undiagnosed_auxiliary_refuses(self):
        self.add_auxiliary()
        self.job.pop('diagnosed_mount_extras')
        with self.assertRaisesRegex(ValueError, 'inventory'):
            self.run_export()

    def test_auxiliary_never_masks_missing_original(self):
        self.add_auxiliary()
        (self.mount/'metrics/key/complete.json').unlink()
        with self.assertRaisesRegex(ValueError, 'inventory'):
            self.run_export()
        self.assertFalse(list(self.output.iterdir()))

    def test_unexpected_extra_is_still_refused(self):
        self.add_auxiliary()
        (self.mount/'extra.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'inventory'):
            self.run_export()

    def test_auxiliary_allowlist_cannot_expand(self):
        self.add_auxiliary()
        self.job['diagnosed_mount_extras'].append('metrics/unknown.json')
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            self.run_export()


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RecoveryTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
