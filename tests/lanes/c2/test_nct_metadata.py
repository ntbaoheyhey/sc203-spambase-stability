"""Metadata-only protections for the released NCT geometry; safe on Mac."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('nct',ROOT/'src/lanes/c2/iad/nct_contract.py')
nct=importlib.util.module_from_spec(spec);spec.loader.exec_module(nct)


class NCTMetadata(unittest.TestCase):
    def setUp(self):
        root=ROOT/'outputs/lanes/c2/c3_latent8_v33'
        self.release=json.loads((root/'result.json').read_text())
        self.item=self.release['items'][0]
        self.record=json.loads((root/'items'/self.item['row_id']/'record.json').read_text())

    def validate(self,record,split='POOL_TRAIN'):
        return nct.validate_record(record,self.item,split=split,
            split_lock_sha256=self.release['split_lock_sha256'],
            contract_sha256=self.release['contract_sha256'])

    def test_real_release_geometry(self):
        files=self.validate(self.record)
        self.assertIn('latents.npz',files)
        self.assertEqual(nct.crop_counts(self.record,96),[550,120])
        self.assertEqual(nct.crop_counts(self.record,645),[1,0])
        with self.assertRaises(ValueError): nct.crop_counts(self.record,646)

    def test_changed_geometry_or_protected_split_rejected(self):
        for key,value in [('starts',[0,1320960]),('latent_shape',[64,1290]),
                          ('score_support',[0,1323000]),('latent_dtype','float16'),
                          ('split','DEV_GATE'),('seed',1)]:
            with self.subTest(key=key):
                record=copy.deepcopy(self.record);record[key]=value
                with self.assertRaises(ValueError): self.validate(record)
        with self.assertRaises(ValueError): self.validate(self.record,'DEV_GATE')

    def test_identity_and_file_binding(self):
        record=copy.deepcopy(self.record);record['C_flac_sha256']='0'*64
        with self.assertRaises(ValueError): self.validate(record)
        record=copy.deepcopy(self.record);record['files'].append(record['files'][0])
        with self.assertRaises(ValueError): self.validate(record)
        record=copy.deepcopy(self.record);record['row_id']='wrong'
        with self.assertRaises(ValueError): self.validate(record)


if __name__=='__main__': unittest.main()
