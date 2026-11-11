"""Synthetic integrity boundaries for extension common support."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from combined_phase_r_v22 import CORE, EXPECTED, LATENTS, validate_source, verify_collection, load_complete


class CombinedSupportTests(unittest.TestCase):
    def setUp(self):
        self.source = 'synthetic'
        self.meta = [dict(id=f'synthetic_{i}', source_id=self.source, official_split='train') for i in range(7)]
        self.rows = []
        for name, count in CORE.items():
            for i in range(count):
                self.rows.append(dict(row=name, key=f'{name}-{i}', source_id=self.source,
                    official_split='train', clean_sha256='a'*64, audio_sha256='b'*64,
                    sample_id=f'synthetic_{i}'))
        self.latents = [dict(row=name, key=f'{name}-{i}', source_id=self.source, pcm16_bit_identical=True)
                        for name, count in LATENTS.items() for i in range(count)]

    def validate(self, initial=False):
        return validate_source(self.rows, self.latents, self.source, self.meta, initial)

    def test_common_rows_unchanged(self):
        before = copy.deepcopy(self.rows)
        result = self.validate()
        self.assertEqual(result, before)
        self.assertTrue(all(a is b for a, b in zip(self.rows, result)))

    def test_initial_supplements_remain_original_only(self):
        for name in [k for k in EXPECTED if k.startswith('codec:')]+[f'sensitivity:{i}' for i in range(14)]:
            self.rows.append(dict(row=name, key=name, source_id=self.source,
                official_split='train', clean_sha256='a'*64, audio_sha256='b'*64))
        before = copy.deepcopy(self.rows)
        result = self.validate(True)
        self.assertEqual(len(result), sum(CORE.values()))
        self.assertEqual(self.rows, before)
        with self.assertRaises(AssertionError): self.validate(False)

    def test_missing_variant(self):
        self.rows = [r for r in self.rows if r['key'] != 'R7-6']
        with self.assertRaises(AssertionError): self.validate()

    def test_duplicate_metric_key(self):
        self.rows[1]['key'] = self.rows[0]['key']
        with self.assertRaises(AssertionError): self.validate()

    def test_wrong_variant_identity(self):
        next(r for r in self.rows if r['row'] == 'R5')['sample_id'] = 'foreign'
        with self.assertRaises(AssertionError): self.validate()

    def test_test_or_foreign_source(self):
        self.meta[0]['official_split'] = 'test'
        with self.assertRaises(AssertionError): self.validate()
        self.meta[0]['official_split'] = 'train'
        self.rows[0]['source_id'] = 'foreign'
        with self.assertRaises(AssertionError): self.validate()

    def test_reference_identity(self):
        self.rows[0]['clean_sha256'] = 'c'*64
        with self.assertRaises(AssertionError): self.validate()

    def test_latent_copy_or_hash_failure(self):
        self.latents.pop()
        with self.assertRaises(AssertionError): self.validate()
        self.setUp()
        next(r for r in self.latents if r['row'] == 'R7')['pcm16_bit_identical'] = False
        with self.assertRaises(AssertionError): self.validate()


class SealedCollectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.root = self.folder/'collected'
        self.result_dir = self.root/'ablation-scored'
        self.result_dir.mkdir(parents=True)
        request = {'synthetic': 'unchanged metric identity'}
        key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        self.metric = self.root/'metrics'/key
        self.metric.mkdir(parents=True)
        self.write(self.metric/'intent.json', request)
        self.write(self.metric/'result.json', {'request': request, 'synthetic_value': 1})
        result_hash = self.sha(self.metric/'result.json')
        self.write(self.metric/'complete.json', {'result_sha256': result_hash})
        self.audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
            new_request_results={'metrics/'+key: result_hash}, new_requests=1,
            sealed_requests=1, imported_requests=0)
        self.write(self.result_dir/'metric-audit.json', self.audit)
        self.write(self.result_dir/'result.json', dict(status='COMPLETE', official_split='train',
            metric_audit_sha256=self.sha(self.result_dir/'metric-audit.json')))
        self.write(self.result_dir/'run-lock.json', {'synthetic_runtime': 'pinned'})
        self.pin()

    @staticmethod
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def write(path, value):
        path.write_text(json.dumps(value))

    def pin(self):
        self.write(self.folder/'metadata-collection.json', dict(status='COMPLETE', files=[
            dict(path=str(p), sha256=self.sha(p), bytes=p.stat().st_size)
            for p in sorted(self.root.rglob('*')) if p.is_file()]))

    def verify(self):
        # Only the Git-presence operation is mocked; on-disk seals are real.
        with patch('combined_phase_r_v22.committed'):
            return verify_collection(self.folder)

    def test_complete_seal_preserved(self):
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(self.verify()[1], self.audit)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before})

    def test_changed_collected_byte(self):
        with (self.metric/'result.json').open('a') as stream:
            stream.write(' ')
        with self.assertRaises(AssertionError): self.verify()

    def test_missing_completion(self):
        # Synthetic temporary fixture only; no project evidence is removed.
        (self.metric/'complete.json').unlink()
        self.pin()
        with self.assertRaises(AssertionError): self.verify()

    def test_wrong_seal_after_repin(self):
        self.write(self.metric/'complete.json', {'result_sha256': 'f'*64})
        self.pin()
        with self.assertRaises(AssertionError): self.verify()

    def test_pending_intent_after_repin(self):
        self.audit['pending_intents'] = 1
        self.write(self.result_dir/'metric-audit.json', self.audit)
        self.write(self.result_dir/'result.json', dict(status='COMPLETE', official_split='train',
            metric_audit_sha256=self.sha(self.result_dir/'metric-audit.json')))
        self.pin()
        with self.assertRaises(AssertionError): self.verify()

    def test_incomplete_support_before_any_results_read(self):
        with patch('combined_phase_r_v22.FOLDERS', [self.folder/'missing-owner']), patch('combined_phase_r_v22.committed') as check:
            with self.assertRaisesRegex(AssertionError, 'Wait for original complete collections'):
                load_complete()
            check.assert_not_called()


if __name__ == '__main__':
    unittest.main()
