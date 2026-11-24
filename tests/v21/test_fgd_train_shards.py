"""Synthetic ownership/provenance attacks against prospective train-cache reuse."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sonic_panel.fgd_train_shards import gated_partition, validate_partition, verify_mounted_reuse


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class TrainShardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        revision, lfs_hash = 'a'*40, 'b'*64
        self.manifest = dict(role='fgd-train', sources=2, dataset_revision=revision, rows=[
            dict(id=f'{source}_deg{variant}', source_id=source, role='fgd-train', official_split='train',
                 shard=f'data/{number}.parquet')
            for number, source in enumerate(['source-a', 'source-b']) for variant in range(1, 8)])
        stored = self.root/'fgd-audio/verified-shards/0-attempt-1.parquet'
        stored.parent.mkdir(parents=True)
        stored.write_bytes(b'original synthetic shard')
        self.stored = stored
        self.expected = dict(dataset_revision=revision, files=[
            dict(path=f'data/{number}.parquet', size=stored.stat().st_size, expected_sha256=digest(stored),
                 whole_shard_download_allowed=True, stored_shard_official_rows={'train':7},
                 selected_row_ids=[row['id'] for row in self.manifest['rows'] if row['shard'] == f'data/{number}.parquet'])
            for number in range(2)])
        transfer = dict(shard='data/0.parquet', stored_path=str(stored.relative_to(self.root)),
                        status='VERIFIED_LFS_BYTES', size=stored.stat().st_size, sha256=digest(stored),
                        expected_manifest_sha256=lfs_hash, dataset_revision=revision)
        original = dict(status='COMPLETE_VERIFIED_TRAIN_AUDIO', test_or_validation_audio=False,
                        expected_lfs_sha256=lfs_hash, transfers=[transfer])
        self.result = self.root/'fgd-audio/result.json'
        self.result.write_text(json.dumps(original))
        owner = dict(name='original-dev-owner', ref='allowed/sc203-original', account='allowed',
                     result=dict(path='logical/fgd-audio/result.json', sha256=digest(self.result)))
        self.plan = dict(status='PREPARED_METADATA_ONLY_GATED_NOT_SUBMITTED', dataset_revision=revision,
            sources=2, samples=14, inputs=dict(lfs=dict(sha256=lfs_hash)), retained_owners=[owner],
            reuse_shards={'data/0.parquet':dict(owner=owner['name'], ref=owner['ref'], account=owner['account'],
                original_result=owner['result'], transfer=transfer)}, partitions=[])
        for number, source in enumerate(['source-a','source-b']):
            name = f'data/{number}.parquet'
            self.plan['partitions'].append(dict(index=number+1, source_ids=[source],
                sample_ids=[row['id'] for row in self.manifest['rows'] if row['source_id'] == source],
                stored_shards=[name], reuse_shards=[name] if number == 0 else [],
                expected_new_shards=[] if number == 0 else [name], total_stored_bytes=stored.stat().st_size,
                expected_new_download_bytes=0 if number == 0 else stored.stat().st_size))

    def validate(self, plan=None, manifest=None, expected=None):
        return validate_partition(plan or self.plan, manifest or self.manifest, expected or self.expected, 1)

    def reuse(self, plan=None, mounts=None):
        plan = plan or self.plan
        return verify_mounted_reuse(plan, plan['partitions'][0], self.expected,
                                   {'original-dev-owner':self.root} if mounts is None else mounts)

    def test_exact_original_bytes_reused_without_writes(self):
        part, rows = self.validate()
        before = {str(path): (digest(path), path.stat().st_mtime_ns) for path in self.root.rglob('*') if path.is_file()}
        result = self.reuse()
        self.assertEqual(len(rows),7)
        self.assertEqual(part['expected_new_download_bytes'],0)
        self.assertFalse(result['data/0.parquet']['downloaded'])
        self.assertFalse(result['data/0.parquet']['copied'])
        after = {str(path): (digest(path), path.stat().st_mtime_ns) for path in self.root.rglob('*') if path.is_file()}
        self.assertEqual(before,after)

    def test_partial_source_refused(self):
        plan=copy.deepcopy(self.plan)
        plan['partitions'][0]['sample_ids'].pop()
        with self.assertRaises(ValueError): self.validate(plan)

    def test_same_shard_cannot_have_two_owners(self):
        plan=copy.deepcopy(self.plan)
        plan['partitions'][1]['stored_shards'].append('data/0.parquet')
        with self.assertRaises(ValueError): self.validate(plan)

    def test_reused_shard_cannot_be_reclassified_as_new(self):
        plan=copy.deepcopy(self.plan)
        part=plan['partitions'][0]
        part['reuse_shards']=[];part['expected_new_shards']=['data/0.parquet']
        part['expected_new_download_bytes']=part['total_stored_bytes']
        with self.assertRaises(ValueError): self.validate(plan)

    def test_mixed_split_or_unselected_rows_refused(self):
        expected=copy.deepcopy(self.expected)
        expected['files'][0]['stored_shard_official_rows']['test']=1
        with self.assertRaises(ValueError): self.validate(expected=expected)
        expected=copy.deepcopy(self.expected)
        expected['files'][0]['selected_row_ids'].pop()
        with self.assertRaises(ValueError): self.validate(expected=expected)

    def test_missing_original_mount_never_becomes_download(self):
        with self.assertRaises(ValueError): self.reuse(mounts={})

    def test_changed_shard_refused_and_preserved(self):
        self.stored.write_bytes(b'changed synthetic shard!')
        before=self.stored.read_bytes()
        with self.assertRaises(ValueError): self.reuse()
        self.assertEqual(self.stored.read_bytes(),before)

    def test_changed_result_refused(self):
        self.result.write_text(self.result.read_text()+' ')
        with self.assertRaises(ValueError): self.reuse()

    def test_changed_original_owner_refused(self):
        plan=copy.deepcopy(self.plan)
        plan['reuse_shards']['data/0.parquet']['ref']='other/foreign'
        with self.assertRaises(ValueError): self.reuse(plan)

    def test_symlink_and_traversal_refused(self):
        alias=self.stored.with_name('alias.parquet')
        alias.symlink_to(self.stored)
        for relative in ['../outside', str(alias.relative_to(self.root))]:
            plan=copy.deepcopy(self.plan)
            transfer=plan['reuse_shards']['data/0.parquet']['transfer']
            transfer['stored_path']=relative
            value=json.loads(self.result.read_text());value['transfers']=[transfer]
            self.result.write_text(json.dumps(value))
            pin=dict(path='logical/fgd-audio/result.json',sha256=digest(self.result))
            plan['retained_owners'][0]['result']=pin
            plan['reuse_shards']['data/0.parquet']['original_result']=pin
            with self.assertRaises(ValueError): self.reuse(plan)

    def test_closed_gate_precedes_any_mount_access(self):
        with patch('sonic_panel.fgd_train_shards.verify_mounted_reuse') as mounted:
            with self.assertRaises(ValueError):
                gated_partition(dict(phase_r_audit=None,phase_r_analysis=None),{})
            mounted.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
