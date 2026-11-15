import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from registry import FIELDS, import_manifest


class RegistryTests(unittest.TestCase):
    def test_retry_conflict_and_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=root/'RUN_REGISTRY.csv';target=root/'merged.csv'
            manifest=root/'manifest.json'
            rows=[dict.fromkeys(FIELDS,'') for _ in range(2)]
            for index,row in enumerate(rows):
                row.update(run_id=str(index),account='lquangnhtt',code_commit='abc',
                           other_params_json=json.dumps({'message':'comma,\nnewline'}))
            def write():
                with source.open('w',newline='') as stream:
                    writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
                manifest.write_text(json.dumps(dict(status='COMPLETE',account='lquangnhtt',code_commit='abc',
                    outputs=[dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest())])))
            write()
            self.assertEqual(import_manifest(manifest,target)['total'],2)
            original=target.read_bytes()
            self.assertEqual(import_manifest(manifest,target)['imported'],0)
            rows[0]['seed']='99';write()
            with self.assertRaisesRegex(ValueError,'Conflicting existing'):
                import_manifest(manifest,target)
            self.assertEqual(target.read_bytes(),original)
            source.write_text('tampered')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                import_manifest(manifest,target)


if __name__=='__main__':unittest.main()
