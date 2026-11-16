import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from registry import FIELDS, import_manifest, read_registry, registry_paths


class RegistryTests(unittest.TestCase):
    def test_spill_preserves_rows_and_conflict_is_atomic(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=root/'RUN_REGISTRY.csv';target=root/'merged.csv';manifest=root/'manifest.json'
            rows=[]
            for index in range(12):
                row=dict.fromkeys(FIELDS,'')
                row.update(run_id=str(index),account='lquangnhtt',code_commit='abc',
                    other_params_json=json.dumps({'message':'comma,\nnewline '+str(index)}))
                rows.append(row)
            def write():
                with source.open('w',newline='') as stream:
                    writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
                manifest.write_text(json.dumps(dict(status='COMPLETE',account='lquangnhtt',code_commit='abc',
                    outputs=[dict(path=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest())])))
            write()
            self.assertEqual(import_manifest(manifest,target,max_bytes=900)['total'],12)
            self.assertGreater(len(registry_paths(target)),1)
            self.assertTrue(all(p.stat().st_size<=900 for p in registry_paths(target)))
            self.assertEqual(read_registry(target),rows)
            before={str(p):p.read_bytes() for p in registry_paths(target)}
            self.assertEqual(import_manifest(manifest,target,max_bytes=900)['imported'],0)
            self.assertEqual(before,{str(p):p.read_bytes() for p in registry_paths(target)})
            rows[-1]['seed']='999';write()
            with self.assertRaisesRegex(ValueError,'Conflicting existing'):
                import_manifest(manifest,target,max_bytes=900)
            self.assertEqual(before,{str(p):p.read_bytes() for p in registry_paths(target)})
            index=json.loads(target.with_suffix('.index.json').read_text())
            self.assertEqual(index['total_rows'],12)
            self.assertEqual(sum(r['rows'] for r in index['files']),12)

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
