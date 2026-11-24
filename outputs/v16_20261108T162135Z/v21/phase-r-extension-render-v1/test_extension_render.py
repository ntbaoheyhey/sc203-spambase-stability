"""Synthetic input-boundary tests for extension rendering; no models or metrics."""
import copy
import tempfile
from pathlib import Path
import unittest
from extension_render_worker import sha, strict_assets, validate_rows


class ExtensionRenderTests(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(official_split='train',dataset_revision='pin',sources=['s'],
            rows=[dict(id='s-'+str(i),source_id='s',official_split='train',role='dev-extension') for i in range(7)])
        self.spec = dict(dataset_revision='pin',source_ids=['s'],rows=copy.deepcopy(self.manifest['rows']))

    def test_complete_support(self):
        self.assertEqual(len(validate_rows(self.spec,self.manifest)),7)

    def test_missing_variant(self):
        self.spec['rows'].pop()
        with self.assertRaises(AssertionError): validate_rows(self.spec,self.manifest)

    def test_test_source_rejected(self):
        self.manifest['rows'][0]['official_split']='test'
        self.spec['rows']=copy.deepcopy(self.manifest['rows'])
        with self.assertRaises(AssertionError): validate_rows(self.spec,self.manifest)

    def test_fgd_source_rejected(self):
        for row in self.manifest['rows']: row['role']='fgd-train'
        self.spec['rows']=copy.deepcopy(self.manifest['rows'])
        with self.assertRaises(AssertionError): validate_rows(self.spec,self.manifest)

    def test_duplicate_sources(self):
        self.spec['source_ids']=['s','s']
        with self.assertRaises(AssertionError): validate_rows(self.spec,self.manifest)

    def test_asset_reuse_and_wrong_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); inputs=root/'inputs'; inputs.mkdir()
            asset=inputs/'asset'; asset.write_bytes(b'checkpoint')
            spec=dict(assets=dict(files=[dict(role='vae',path='model.bin',bytes=asset.stat().st_size,sha256=sha(asset))]))
            out=strict_assets(spec,inputs,root/'out')
            self.assertEqual((out/'vae/model.bin').read_bytes(),b'checkpoint')
            self.assertEqual(strict_assets(spec,inputs,out),out)
            asset.write_bytes(b'wrongbytes')
            with self.assertRaises(AssertionError): strict_assets(spec,inputs,out)

    def test_missing_asset_never_downloaded(self):
        with tempfile.TemporaryDirectory() as folder:
            spec=dict(assets=dict(files=[dict(role='vae',path='model.bin',bytes=1,sha256='0'*64)]))
            with self.assertRaises(AssertionError): strict_assets(spec,folder,Path(folder)/'out')

    def test_unsafe_checkpoint_path(self):
        with tempfile.TemporaryDirectory() as folder:
            spec=dict(assets=dict(files=[dict(role='vae',path='../bad',bytes=1,sha256='0'*64)]))
            with self.assertRaises(AssertionError): strict_assets(spec,folder,Path(folder)/'out')


if __name__ == '__main__': unittest.main()
