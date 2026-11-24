"""Integrity boundaries for all-partition assembly; no real model or audio."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from fgd_train_cache_v22 import assemble_train_cache


class CompleteCacheTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rows = []
        for source in range(570):
            for variant in range(7):
                self.rows.append(dict(id=f's{source}_deg{variant}', source_id=f's{source}',
                    official_split='train', role='fgd-train', metadata_row_sha256=f'{source:064x}',
                    prompt='fixed prompt'))
        manifest = dict(rows=self.rows, sources=570, role='fgd-train', dataset_revision='pinned-revision')
        m = self.write('manifest.json', manifest)
        lfs = self.write('lfs.json', dict(dataset_revision='pinned-revision'))
        layout = dict(inputs=dict(manifest=m, lfs=lfs), dataset_revision='pinned-revision',
            sources=570, samples=3990, partitions=[dict(index=i+1,
            source_ids=[f's{s}' for s in range(i,570,21)]) for i in range(21)])
        self.spec = dict(manifest=m, expected_lfs=lfs, layout=self.write('layout.json', layout),
            phase_r_audit=dict(path='audit',sha256='a'*64),
            phase_r_analysis=dict(path='analysis',sha256='b'*64),
            model_files=dict(vae_config=dict(name='config',sha256='c'*64),
                             vae_weights=dict(name='weights',sha256='d'*64)), partitions=[])
        for part in layout['partitions']:
            cache = {key:self.spec[key] for key in ('manifest','expected_lfs','phase_r_audit','phase_r_analysis')}
            cache.update(source_ids=part['source_ids'], audio_result=dict(path=f'audio{part["index"]}',sha256='e'*64))
            self.spec['partitions'].append(dict(index=part['index'], io_spec=dict(cache=cache,
                ec_result=dict(path=f'ec{part["index"]}',sha256='f'*64), model_files=self.spec['model_files'])))

    def write(self, name, value):
        path = self.root/name
        path.write_text(json.dumps(value))
        return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def resolve(self, spec, root):
        rows = [copy.deepcopy(row) for row in self.rows if row['source_id'] in spec['cache']['source_ids']]
        for row in rows:
            digest = hashlib.sha256(row['source_id'].encode()).hexdigest()
            row.update(EC=dict(path='mounted/EC.npy',sha256=digest),
                clean_latent_receipt=dict(path='mounted/receipt.json',sha256=digest))
        return {row['id']:row for row in rows}

    def assemble(self, resolver=None):
        with patch('fgd_train_cache_v22.require_codec_branch', return_value='CODEC_G2_ALLOWED'):
            return assemble_train_cache(self.spec, self.root, resolver or self.resolve)

    def test_full_support_once_without_model(self):
        resolver=Mock(side_effect=self.resolve)
        result=self.assemble(resolver)
        self.assertEqual(resolver.call_count,21)
        self.assertEqual((result['sources'],len(result['rows'])),(570,3990))
        self.assertEqual(result['model_calls'],0)
        self.assertTrue(result['full_train_cache'])

    def test_missing_or_duplicate_partition_refuses_before_mounts(self):
        resolver=Mock()
        self.spec['partitions'][-1]=copy.deepcopy(self.spec['partitions'][0])
        with self.assertRaisesRegex(ValueError,'21 original'):
            self.assemble(resolver)
        resolver.assert_not_called()

    def test_reassigned_source_refuses_before_mounts(self):
        resolver=Mock()
        self.spec['partitions'][0]['io_spec']['cache']['source_ids']=['s1']
        with self.assertRaisesRegex(ValueError,'source ownership'):
            self.assemble(resolver)
        resolver.assert_not_called()

    def test_changed_model_or_gate_pin_refuses_before_mounts(self):
        resolver=Mock()
        self.spec['partitions'][0]['io_spec']['cache']['phase_r_analysis']=dict(path='other',sha256='0'*64)
        with self.assertRaisesRegex(ValueError,'provenance'):
            self.assemble(resolver)
        resolver.assert_not_called()

    def test_missing_mounted_variant_refuses(self):
        def incomplete(spec,root):
            rows=self.resolve(spec,root)
            rows.pop(next(iter(rows)))
            return rows
        with self.assertRaisesRegex(ValueError,'support'):
            self.assemble(incomplete)

    def test_altered_prompt_refuses(self):
        def changed(spec,root):
            rows=self.resolve(spec,root)
            rows[next(iter(rows))]['prompt']='tuned prompt'
            return rows
        with self.assertRaisesRegex(ValueError,'metadata'):
            self.assemble(changed)

    def test_multiple_latents_for_one_source_refuses(self):
        def changed(spec,root):
            rows=self.resolve(spec,root)
            rows[next(iter(rows))]['EC']['sha256']='0'*64
            return rows
        with self.assertRaisesRegex(ValueError,'clean-latent owner'):
            self.assemble(changed)

    def test_manifest_hash_and_closed_gate_refuse(self):
        resolver=Mock()
        with patch('fgd_train_cache_v22.require_codec_branch',side_effect=ValueError('closed gate')):
            with self.assertRaisesRegex(ValueError,'closed gate'):
                assemble_train_cache(self.spec,self.root,resolver)
        resolver.assert_not_called()
        Path(self.spec['manifest']['path']).write_text('{}')
        with self.assertRaises((ValueError,RuntimeError)):
            self.assemble(resolver)
        resolver.assert_not_called()


if __name__=='__main__':
    unittest.main()
