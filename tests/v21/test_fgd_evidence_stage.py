"""Synthetic integrity tests for staging original sealed metadata."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from sonic_panel.fgd_evidence_stage import digest, stage_evidence


class StagingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.payload, self.mount, self.out = [root/name for name in ('payload','mount','out')]
        self.payload.mkdir(); self.mount.mkdir(); self.out.mkdir()
        self.prefix = 'outputs/synthetic/owner/collected'
        files = []
        for name, data in [('scored/result.json',b'{"status":"COMPLETE"}'),
                           ('metrics/request/result.json',b'{"synthetic":true}'),
                           ('metrics/request/complete.json',b'{"sealed":true}')]:
            path = self.mount/'kernel'/name
            path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
            files.append(dict(path=self.prefix+'/'+name,sha256=digest(data),bytes=len(data)))
        data = json.dumps(dict(status='COMPLETE',files=files)).encode()
        (self.payload/'collection.json').write_bytes(data)
        collection = dict(path='outputs/synthetic/owner/metadata-collection.json',sha256=digest(data))
        self.plan = dict(schema='sc203-fgd-evidence-stage-v1',metric_calls=0,model_calls=0,
            embedded=[dict(collection,payload_path='collection.json')],
            owners=[dict(collection=collection,logical_root=self.prefix,
                marker_relative='scored/result.json',marker_sha256=files[0]['sha256'])])

    def run_stage(self):
        return stage_evidence(self.plan,self.payload,self.mount,self.out)

    def test_exact_bytes_and_reuse_do_not_rewrite_seals(self):
        first = self.run_stage()
        times = {p:p.stat().st_mtime_ns for p in self.out.rglob('*') if p.is_file()}
        second = self.run_stage()
        self.assertEqual((first['files'],len(second['reused'])),(4,4))
        self.assertFalse(second['created'])
        self.assertFalse(first['scientific_gate_opened'])
        self.assertEqual(times,{p:p.stat().st_mtime_ns for p in times})

    def test_changed_member_refuses_before_any_write(self):
        (self.mount/'kernel/metrics/request/complete.json').write_text('changed')
        with self.assertRaisesRegex(ValueError,'hash mismatch'): self.run_stage()
        self.assertFalse(list(self.out.rglob('*')))

    def test_existing_conflict_is_preserved(self):
        target = self.out/self.prefix/'metrics/request/result.json'
        target.parent.mkdir(parents=True); target.write_text('original evidence')
        with self.assertRaisesRegex(ValueError,'preserved unchanged'): self.run_stage()
        self.assertEqual(target.read_text(),'original evidence')
        self.assertFalse((self.out/'outputs/synthetic/owner/metadata-collection.json').exists())

    def test_ambiguous_mount_refuses(self):
        import shutil
        shutil.copytree(self.mount/'kernel',self.mount/'duplicate')
        with self.assertRaisesRegex(ValueError,'Exactly one'): self.run_stage()

    def test_traversal_and_audio_refuse(self):
        for value in ['../outside.json','/absolute.json','outputs/audio.wav']:
            with self.subTest(value=value):
                original = copy.deepcopy(self.plan)
                self.plan['embedded'][0]['path'] = value
                with self.assertRaises(ValueError): self.run_stage()
                self.plan = original
        self.assertFalse(list(self.out.rglob('*')))

    def test_changed_collection_and_duplicate_owner_refuse(self):
        self.plan['owners'][0]['collection']['sha256'] = '0'*64
        with self.assertRaisesRegex(ValueError,'Collection binding'): self.run_stage()
        self.plan['owners'][0]['collection']['sha256'] = self.plan['embedded'][0]['sha256']
        self.plan['owners'] *= 2
        with self.assertRaisesRegex(ValueError,'Duplicate logical'): self.run_stage()

    def test_missing_member_and_stop_refuse(self):
        missing = self.mount/'kernel/metrics/request/result.json'
        missing.rename(missing.with_suffix('.retained'))
        with self.assertRaisesRegex(ValueError,'missing'): self.run_stage()
        (self.out/'STOP').write_text('synthetic stop')
        with self.assertRaisesRegex(ValueError,'Root STOP'): self.run_stage()

    def test_destination_symlink_refuses_even_identical(self):
        target = self.out/self.prefix/'scored/result.json'
        target.parent.mkdir(parents=True)
        target.symlink_to(self.mount/'kernel/scored/result.json')
        with self.assertRaises(ValueError): self.run_stage()
        self.assertTrue(target.is_symlink())


if __name__ == '__main__':
    unittest.main(verbosity=2)
