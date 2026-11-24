"""Boundary tests: no incomplete, overlapping or unverified extension support."""
import copy
import unittest
from extension_score_worker import validate_support, validate_summary


class ExtensionScoreTests(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(official_split='train',sources=[str(i) for i in range(60)],rows=[
            dict(id=str(i)+'_'+str(j),source_id=str(i),official_split='train',role='dev-extension')
            for i in range(60) for j in range(7)])
        self.spec = dict(source_partition=dict(sources=['0','1']),initial_sources=['initial'],
            rows=self.manifest['rows'][:14],supplement_scope='INITIAL_40_ONLY',training=False,fresh_test=False)

    def test_complete_whole_sources(self):
        self.assertEqual(validate_support(self.spec,self.manifest), {'0','1'})

    def test_no_initial_source_reuse(self):
        self.spec['initial_sources'] = ['0']
        with self.assertRaises(AssertionError): validate_support(self.spec,self.manifest)

    def test_no_partial_cluster(self):
        self.spec['rows'] = self.spec['rows'][:-1]
        with self.assertRaises(AssertionError): validate_support(self.spec,self.manifest)

    def test_no_test_source(self):
        self.manifest['rows'][0]['official_split'] = 'test'
        with self.assertRaises(AssertionError): validate_support(self.spec,self.manifest)

    def test_no_duplicate_owner_source(self):
        self.spec['source_partition']['sources'] = ['0','0']
        with self.assertRaises(AssertionError): validate_support(self.spec,self.manifest)

    def test_no_larger_or_training_owner(self):
        self.spec['training'] = True
        with self.assertRaises(AssertionError): validate_support(self.spec,self.manifest)

    def summary(self):
        return dict(status='COMPLETE_REGISTERED_EXTENSION_RENDERS',official_split='train',
            manifest_sha256='pinned',source_ids=[str(i) for i in range(10)],mode='gpu',
            metric_calls=0,model_downloads=0,training=False,sources=10,
            stages=[dict(stage='vs'),dict(stage='ablation')])

    def test_complete_original_stages(self):
        validate_summary(self.summary(),dict(status='COMPLETE_REGISTERED_EXTENSION_RENDERS',kind='gpu'),{'0'},'pinned')

    def test_no_partial_stage(self):
        value = self.summary(); value['stages'].pop()
        with self.assertRaises(AssertionError):
            validate_summary(value,dict(status=value['status'],kind='gpu'),{'0'},'pinned')

    def test_no_mismatched_manifest(self):
        with self.assertRaises(AssertionError):
            validate_summary(self.summary(),dict(status='COMPLETE_REGISTERED_EXTENSION_RENDERS',kind='gpu'),{'0'},'changed')

    def test_no_foreign_source(self):
        with self.assertRaises(AssertionError):
            validate_summary(self.summary(),dict(status='COMPLETE_REGISTERED_EXTENSION_RENDERS',kind='gpu'),{'other'},'pinned')


if __name__ == '__main__': unittest.main()
