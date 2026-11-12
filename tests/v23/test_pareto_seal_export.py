"""Synthetic transport integrity checks; run in Kaggle's pinned runtime only."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sonic_panel.blend_request_plan import requests_for
from sonic_panel.pareto_seal_export import export_f0, original_root, write_export
from sonic_panel.pareto_seal_report import read_seal, sha_bytes


class CompactSealContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.owner = self.root / 'approved' / 'original'
        self.owner.mkdir(parents=True)
        bindings = requests_for('a' * 64, 'b' * 64, ['eq'], 'c' * 64, {'test': True})
        self.records, self.hashes, self.requests = [], {}, {}
        for family in ('cheap', 'visqol'):
            item = bindings[family]
            folder = self.owner / item['key']
            folder.mkdir(parents=True)
            raw = (json.dumps(dict(request=item['request'], value={'test': family}), indent=3) + '\n').encode()
            wanted = sha_bytes(raw)
            (folder / 'intent.json').write_text(json.dumps(item['request']))
            (folder / 'result.json').write_bytes(raw)
            (folder / 'complete.json').write_text(json.dumps(dict(result_sha256=wanted)))
            self.records.append(read_seal(self.owner, item['key'], wanted, item['request']))
            self.hashes[item['key']], self.requests[item['key']] = wanted, item['request']
        self.cells = [dict(requests=bindings)]
        self.audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
                          new_request_results=self.hashes)
        report_dir = self.owner / 'dft-f0-scored'
        report_dir.mkdir()
        audit_raw = json.dumps(self.audit).encode()
        (report_dir / 'metric-audit.json').write_bytes(audit_raw)
        report = dict(checkpoint_sha256='d' * 64, metric_audit_sha256=sha_bytes(audit_raw))
        report_raw = json.dumps(report).encode()
        (report_dir / 'result.json').write_bytes(report_raw)
        self.group = dict(arm='DFT', keys=list(self.hashes), checkpoint_sha256='d' * 64,
                          result={'sha256': sha_bytes(report_raw)},
                          metric_audit={'sha256': sha_bytes(audit_raw)})

    def export_f0(self, group=None):
        with patch('sonic_panel.pareto_seal_export.f0_cells', return_value=self.cells):
            return export_f0(self.owner, group or self.group, {}, 'runtime', {},
                             self.hashes, self.requests, {})

    def test_real_adapter_exports_pcm16_seals_without_array_hash_alias(self):
        from test_pareto_report_inputs import f0_fixture, manifest, RUNTIME, VISQOL
        from sonic_panel.pareto_report_inputs import f0_cells
        for arm in ('FGD', 'DFT'):
            report, render = f0_fixture(arm)
            own = self.root / arm
            own.mkdir()
            candidate, = f0_cells(report, manifest(), RUNTIME, VISQOL, arm, render)
            hashes, requests, expected = {}, {}, []
            for family in ('cheap', 'visqol'):
                binding = candidate['requests'][family]
                key, request = binding['key'], binding['request']
                target = own / key
                target.mkdir(parents=True)
                raw = (json.dumps(dict(request=request, value={'family': family}), indent=4) + '\n').encode()
                hashes[key], requests[key] = sha_bytes(raw), request
                (target / 'intent.json').write_text(json.dumps(request))
                (target / 'result.json').write_bytes(raw)
                (target / 'complete.json').write_text(json.dumps(dict(result_sha256=hashes[key])))
                expected.append(read_seal(own, key, hashes[key], request))
            audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
                         new_request_results=hashes)
            audit_raw = json.dumps(audit).encode()
            report['metric_audit_sha256'] = sha_bytes(audit_raw)
            raw = json.dumps(report).encode()
            target = own / (arm.lower() + '-f0-scored')
            target.mkdir()
            (target / 'result.json').write_bytes(raw)
            (target / 'metric-audit.json').write_bytes(audit_raw)
            group = dict(arm=arm, keys=list(hashes), checkpoint_sha256=report['checkpoint_sha256'],
                         result={'sha256': sha_bytes(raw)}, metric_audit={'sha256': sha_bytes(audit_raw)})
            exported = export_f0(own, group, manifest(), RUNTIME, VISQOL, hashes, requests, render)
            self.assertEqual(exported['records'], expected)

    def test_exact_owner_path_rejects_foreign_traversal_and_symlinks(self):
        self.assertEqual(original_root(self.root, 'approved/original'), self.owner)
        for ref in ('../original', 'approved/../original', '/approved/original', 'missing/original'):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                original_root(self.root, ref)
        (self.root / 'alias').symlink_to(self.root / 'approved', target_is_directory=True)
        with self.assertRaises(ValueError):
            original_root(self.root, 'alias/original')

    def test_original_f0_raw_bytes_survive_transport(self):
        exported = self.export_f0()
        self.assertEqual(exported['records'], self.records)
        output = self.root / 'export'
        result = write_export(output, [dict(id='original', records=exported['records'])],
                              self.hashes, self.requests, {'frozen': True})
        self.assertEqual(result['status'], 'COMPLETE_ORIGINAL_SEAL_EXPORT')
        self.assertEqual(json.loads((output / 'records.json').read_text()), self.records)

    def test_wrong_report_hash_or_checkpoint_rejected_before_seals(self):
        for field in ('result', 'checkpoint_sha256'):
            group = copy.deepcopy(self.group)
            group[field] = {'sha256': 'e' * 64} if field == 'result' else 'e' * 64
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.export_f0(group)

    def test_unowned_duplicate_or_changed_f0_request_rejected(self):
        for keys in ([], self.group['keys'] * 2, ['metrics/' + 'f' * 64]):
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                self.export_f0(dict(self.group, keys=keys))
        self.requests[self.group['keys'][0]] = {'different': True}
        with self.assertRaises(ValueError):
            self.export_f0()

    def test_incomplete_or_corrupted_union_writes_nothing(self):
        bad = copy.deepcopy(self.records)
        bad[0]['result_text'] += ' '
        for records in (self.records[:-1], bad):
            output = self.root / 'not-written'
            with self.subTest(records=records), self.assertRaises(ValueError):
                write_export(output, [dict(id='original', records=records)],
                             self.hashes, self.requests, {})
            self.assertFalse(output.exists())

    def test_duplicate_owner_or_request_writes_nothing(self):
        one = dict(id='one', records=self.records)
        for groups in ([one, one], [one, dict(id='two', records=self.records)]):
            with self.subTest(groups=groups), self.assertRaises(ValueError):
                write_export(self.root / 'not-written', groups, self.hashes, self.requests, {})
        self.assertFalse((self.root / 'not-written').exists())

    def test_partial_output_is_preserved(self):
        output = self.root / 'partial'
        output.mkdir()
        original = output / 'records.json'
        original.write_text('retained failure evidence')
        with self.assertRaises(ValueError):
            write_export(output, [dict(id='original', records=self.records)],
                         self.hashes, self.requests, {})
        self.assertEqual(original.read_text(), 'retained failure evidence')
