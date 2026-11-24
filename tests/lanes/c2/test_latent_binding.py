"""Metadata tests preserve partial-shard provenance and exact selected membership."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/lanes/c2'))
from bind_latent_release import bind_manifest,validate_projection


class LatentBinding(unittest.TestCase):
    def setUp(self):
        self.selected=json.loads((ROOT/'outputs/lanes/c2/c3_latent8_v33/result.json').read_text())
        self.original=copy.deepcopy(self.selected)
        self.original.update(status='PARTIAL_CHECKPOINT',n_requested=10,remaining_ids=['pending9','pending10'])

    def test_complete_prefix_keeps_original_status(self):
        before=copy.deepcopy(self.original)
        validate_projection(self.selected,self.original)
        self.assertEqual(self.original,before)
        self.assertEqual(self.original['status'],'PARTIAL_CHECKPOINT')

    def test_no_relabel_reorder_or_changed_record(self):
        for change in ('partial','reverse','hash','protected'):
            selected=copy.deepcopy(self.selected)
            if change=='partial':selected['status']='PARTIAL_CHECKPOINT'
            if change=='reverse':selected['items'].reverse()
            if change=='hash':selected['items'][0]['record_sha256']='a'*64
            if change=='protected':selected['items'][0]['split']='DEV_GATE'
            with self.subTest(change=change),self.assertRaises(ValueError):
                validate_projection(selected,self.original)

    def test_selected_metadata_uses_original_array_root(self):
        directory=ROOT/'.qa/c2';directory.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=directory,prefix='metadata-binding-') as name:
            root=Path(name);mounted=root/'input/kernel/c3-v33-latents/result.json'
            mounted.parent.mkdir(parents=True);mounted.write_text(json.dumps(self.original))
            original_bytes=mounted.read_bytes();body=json.dumps(self.selected)
            data=dict(result_sha256=hashlib.sha256(body.encode()).hexdigest(),
                      mounted_result_sha256=hashlib.sha256(original_bytes).hexdigest())
            manifest,data_root=bind_manifest(data,{'C3_TRAIN_manifest.json':body},root/'input',root/'working')
            self.assertEqual(data_root,mounted.parent)
            self.assertEqual(manifest.read_text(),body)
            self.assertEqual(mounted.read_bytes(),original_bytes)
            data['result_sha256']='f'*64
            with self.assertRaises(ValueError):
                bind_manifest(data,{'C3_TRAIN_manifest.json':body},root/'input',root/'working')


if __name__=='__main__':unittest.main()
