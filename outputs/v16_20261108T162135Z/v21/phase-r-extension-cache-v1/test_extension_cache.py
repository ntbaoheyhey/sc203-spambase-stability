"""Integrity boundaries for the new cache-only extension materializer."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from extension_cache_worker import validate_subset, resolve_shard

class ExtensionCacheTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(id='sample-'+str(i),source_id='s1',official_split='train',role='dev-extension') for i in range(7)]
        self.manifest = dict(sources=['s1'],rows=self.rows,official_split='train')
        self.spec = dict(source_ids=['s1'],rows=self.rows)

    def test_complete_source_retained(self):
        self.assertEqual(validate_subset(self.manifest,self.spec),self.rows)

    def test_missing_variant_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest['rows'].pop()
        with self.assertRaises(AssertionError):
            validate_subset(manifest,dict(self.spec,rows=manifest['rows']))

    def test_duplicate_id_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest['rows'][-1]['id'] = manifest['rows'][0]['id']
        with self.assertRaises(AssertionError):
            validate_subset(manifest,dict(self.spec,rows=manifest['rows']))

    def test_test_row_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest['rows'][0]['official_split'] = 'test'
        with self.assertRaises(AssertionError):
            validate_subset(manifest,dict(self.spec,rows=manifest['rows']))

    def test_wrong_cohort_rejected(self):
        manifest = copy.deepcopy(self.manifest)
        manifest['rows'][0]['role'] = 'fgd-dev'
        with self.assertRaises(AssertionError):
            validate_subset(manifest,dict(self.spec,rows=manifest['rows']))

    def test_duplicate_source_rejected(self):
        with self.assertRaises(AssertionError):
            validate_subset(self.manifest,dict(self.spec,source_ids=['s1','s1']))

    def test_unregistered_source_rejected(self):
        with self.assertRaises(AssertionError):
            validate_subset(self.manifest,dict(self.spec,source_ids=['s2']))

    def test_exact_owner_and_safe_path_required(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root/'owner/fgd-audio'
            folder.mkdir(parents=True)
            result = folder/'result.json'
            result.write_text('{"status":"COMPLETE"}')
            shard = folder/'cached.parquet'
            shard.write_bytes(b'synthetic shard')
            digest = lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
            owner = dict(result=dict(sha256=digest(result)))
            pin = dict(stored_path='fgd-audio/cached.parquet')
            self.assertEqual(resolve_shard(root,pin,owner,digest),shard)
            with self.assertRaises(AssertionError):
                resolve_shard(root,pin,dict(result=dict(sha256='0'*64)),digest)
            with self.assertRaises(AssertionError):
                resolve_shard(root,dict(stored_path='../cached.parquet'),owner,digest)

if __name__ == '__main__':
    unittest.main()
