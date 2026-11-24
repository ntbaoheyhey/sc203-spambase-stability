import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from registry import FIELDS, import_manifest, read_registry


class E2mCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        fixture = json.loads(Path('e2m-ledger-fixture.json').read_text())
        self.manifest = fixture['manifest']
        self.manifest['outputs'] = []
        self.files = {}
        for name, payload in fixture['files'].items():
            path = self.root/'ear-pair'/name
            path.parent.mkdir(exist_ok=True)
            path.write_text(payload)
            self.files[name] = path
            self.manifest['outputs'].append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        self.path = self.root/'manifest.json'
        self.target = self.root/'merged.csv'
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.manifest))

    def rehash(self, name):
        path = self.files[name]
        entry = next(r for r in self.manifest['outputs'] if r['path'] == str(path))
        entry['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.save()

    def run_import(self):
        return import_manifest(self.path,self.target,allow_e2m_checkpoint=True)

    def test_real_checkpoint_immutable_deduplicated_and_accounted(self):
        before = {p:p.read_bytes() for p in [self.path,*self.files.values()]}
        result = self.run_import()
        self.assertEqual(result['imported'],114)
        self.assertTrue(result['partial_checkpoint'])
        self.assertEqual(result['job_status'],'CANCEL_ACKNOWLEDGED')
        with self.files['RUN_REGISTRY.csv'].open() as f:raw = {r['run_id']:r for r in csv.DictReader(f)}
        for row in read_registry(self.target):
            self.assertAlmostEqual(float(row['gpu_h']),2*float(row['wall_s'])/3600)
            self.assertTrue(row['metrics_ref'].endswith('/ear-pair/records.jsonl'))
            extra = json.loads(row['other_params_json'])['checkpoint_ledger']
            self.assertEqual(extra['raw_gpu_h'],raw[row['run_id']]['gpu_h'])
            self.assertEqual(extra['raw_registry_sha256'],hashlib.sha256(before[self.files['RUN_REGISTRY.csv']]).hexdigest())
        canonical = self.target.read_bytes()
        self.assertEqual(self.run_import()['imported'],0)
        self.assertEqual(self.target.read_bytes(),canonical)
        self.assertEqual(before,{p:p.read_bytes() for p in before})

    def test_requires_explicit_optin_and_cancelled_pilot(self):
        with self.assertRaisesRegex(ValueError,'only COMPLETE'):import_manifest(self.path,self.target)
        self.manifest['status'] = 'RUNNING';self.save()
        with self.assertRaisesRegex(ValueError,'cancelled pilot'):self.run_import()
        self.assertFalse(self.target.exists())

    def test_hash_and_source_rejected_before_write(self):
        p = self.files['records.jsonl'];original = p.read_bytes();p.write_bytes(original+b'\n')
        with self.assertRaisesRegex(ValueError,'hash mismatch'):self.run_import()
        p.write_bytes(original)
        self.manifest['source_ids'] = ['unrelated'];self.save()
        with self.assertRaisesRegex(ValueError,'identity mismatch'):self.run_import()
        self.assertFalse(self.target.exists())

    def test_missing_registry_row_rejected(self):
        p = self.files['RUN_REGISTRY.csv']
        with p.open() as f:rows = list(csv.DictReader(f))
        with p.open('w',newline='') as f:
            w = csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows[:-1])
        self.rehash('RUN_REGISTRY.csv')
        with self.assertRaisesRegex(ValueError,'coverage mismatch'):self.run_import()
        self.assertFalse(self.target.exists())

    def test_duplicate_measurement_rejected(self):
        p = self.files['records.jsonl'];lines = p.read_text().splitlines()
        p.write_text('\n'.join(lines+[lines[0]])+'\n');self.rehash('records.jsonl')
        with self.assertRaisesRegex(ValueError,'Duplicate'):self.run_import()
        self.assertFalse(self.target.exists())

    def test_allocation_and_finalized_fields_rejected(self):
        self.manifest['precision_policy']['allocated_gpus'] = 1;self.save()
        with self.assertRaisesRegex(ValueError,'two-GPU'):self.run_import()
        self.manifest['precision_policy']['allocated_gpus'] = 2;self.save()
        p = self.files['RUN_REGISTRY.csv']
        with p.open() as f:rows = list(csv.DictReader(f))
        rows[0]['metrics_ref'] = 'invalid/finalized/validation.json'
        with p.open('w',newline='') as f:
            w = csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
        self.rehash('RUN_REGISTRY.csv')
        with self.assertRaisesRegex(ValueError,'finalized resource'):self.run_import()
        self.assertFalse(self.target.exists())


if __name__ == '__main__':unittest.main()
