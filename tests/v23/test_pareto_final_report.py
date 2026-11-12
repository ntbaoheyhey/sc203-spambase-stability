"""Targeted final-assembly contracts; execute on Kaggle only."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sonic_panel.blend_request_plan import requests_for
from sonic_panel.pareto_final_report import assemble, execute
from sonic_panel.pareto_report_inputs import ARMS
from sonic_panel.pareto_seal_export import CONTRACT as EXPORT_CONTRACT
from sonic_panel.pareto_seal_report import sha_bytes


class FinalAssemblyContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.meta = self.root / 'metadata'
        self.meta.mkdir()
        runtime = 'a' * 64
        requests = requests_for('b' * 64, 'c' * 64, ['eq'], runtime, {'synthetic': True})
        records = {}
        for kind, request in requests.items():
            value = ({'ssim': 0.6, 'kl_x1000': -0.0001} if kind == 'cheap'
                     else 7.1 if kind == 'pq' else {'value': 3.9})
            raw = json.dumps(dict(request=request['request'], value=value), indent=2) + '\n'
            digest = sha_bytes(raw.encode())
            records[kind] = dict(key=request['key'], result_sha256=digest,
                                 intent=request['request'], result_text=raw,
                                 seal=dict(result_sha256=digest))
        manifest = dict(role='fgd-dev', sources=64, rows=[])
        cells = []
        for source in range(64):
            for variant in range(7):
                sample = f'{source}_{variant}'
                manifest['rows'].append(dict(id=sample, source_id=str(source), role='fgd-dev',
                                            official_split='train', specifics=['eq']))
                common = dict(sample_id=sample, source_id=str(source), role='fgd-dev',
                              official_split='train', attributes=['eq'], audio_sha256='b' * 64,
                              clean_sha256='c' * 64, runtime=runtime, visqol={'synthetic': True},
                              requests=requests)
                cells.extend(dict(common, system='blend', alpha_index=i) for i in range(11))
                cells.extend(dict(common, system=arm, alpha_index=None) for arm in ARMS)
        f0_group = dict(arm='FGD', ref='allowed/sc203-f0',
                        result=dict(path='original/result.json', sha256='d' * 64),
                        metric_audit=dict(path='original/audit.json', sha256='e' * 64))
        remaining = dict(requests={r['key']: r['request'] for r in requests.values()},
                         assigned={records['pq']['key']: dict(kind='pq', owner='render')},
                         expected_existing={records['cheap']['key']: records['cheap']['result_sha256']},
                         f0_groups=[dict(f0_group, keys=[records['cheap']['key']])])
        self.exports = []
        for kind, selected, groups, owners in (
            ('f0', [records['cheap']], [f0_group], [f0_group['ref']]),
            ('pareto', [records['pq']], [dict(kind='pq', owner='render')], ['pq:render']),
        ):
            folder = self.root / kind
            folder.mkdir()
            binding = dict(groups=groups, runtime=runtime)
            self.write(folder, 'records.json', selected)
            raw = (folder / 'records.json').read_bytes()
            result = dict(contract=EXPORT_CONTRACT, status='COMPLETE_ORIGINAL_SEAL_EXPORT',
                          binding=binding, owners=owners, requests=len(selected),
                          records_sha256=sha_bytes(raw), records_bytes=len(raw),
                          metric_calls=0, statistical_calls=0, gate_calls=0, model_calls=0,
                          gpu_hours=0, audio_bytes=0)
            pin = self.write(folder, 'result.json', result)
            self.exports.append(dict(kind=kind, root=str(folder), result_sha256=pin, binding=binding))
        objects = {'manifest.json': manifest, 'cells.json': cells,
                   'original-records.json': [records['visqol']], 'remaining-audit.json': remaining}
        self.proof = dict(status='PASS_COMPLETE_PARETO_REPORT_METADATA', sources=64, samples=448,
                          cells=6720, arms=list(ARMS), original_records=1,
                          f0_requests_pending_seal_audit=1, new_owner_requests=1,
                          metric_binding=runtime, files={name: self.write(self.meta, name, value)
                                                       for name, value in objects.items()},
                          metric_calls=0, statistical_calls=0, model_calls=0, gpu_hours=0,
                          f0_gate_repeated=False, full_seal_union_complete=False)
        self.pin = self.write(self.meta, 'result.json', self.proof)

    @staticmethod
    def write(root, name, value):
        raw = (json.dumps(value, separators=(',', ':')) + '\n').encode()
        (root / name).write_bytes(raw)
        return sha_bytes(raw)

    def repin_export(self, index, result):
        export = self.exports[index]
        export['result_sha256'] = self.write(Path(export['root']), 'result.json', result)

    def test_complete_original_union_reaches_full_source_validation(self):
        manifest, cells, union, audit = assemble(self.meta, self.pin, self.exports)
        self.assertEqual((audit['sources'], len(cells), audit['requests']), (64, 6720, 3))
        self.assertEqual(audit['statistical_calls'], 0)
        cheap = next(value for value in union['values'].values() if isinstance(value, dict) and 'ssim' in value)
        self.assertEqual(cheap['kl_x1000'], -0.0001)

    def test_missing_export_preserves_failure_and_never_calls_statistics(self):
        output = self.root / 'report'
        with patch('sonic_panel.pareto_final_report.run_report') as numerical:
            with self.assertRaises(ValueError):
                execute(output, self.meta, self.pin, self.exports[:-1], {'frozen': True})
            numerical.assert_not_called()
        self.assertTrue((output / 'intent.json').exists())
        self.assertTrue((output / 'failure.json').exists())
        before = (output / 'failure.json').read_bytes()
        with self.assertRaises(ValueError):
            execute(output, self.meta, self.pin, self.exports, {'frozen': True})
        self.assertEqual(before, (output / 'failure.json').read_bytes())

    def test_corrupt_raw_seal_rejected_even_with_new_outer_hash(self):
        export = self.exports[1]
        root = Path(export['root'])
        records = json.loads((root / 'records.json').read_text())
        records[0]['result_text'] += ' '
        result = json.loads((root / 'result.json').read_text())
        result['records_sha256'] = self.write(root, 'records.json', records)
        result['records_bytes'] = (root / 'records.json').stat().st_size
        self.repin_export(1, result)
        with self.assertRaises(ValueError):
            assemble(self.meta, self.pin, self.exports)

    def test_wrong_or_duplicate_owner_rejected(self):
        with self.assertRaises(ValueError):
            assemble(self.meta, self.pin, self.exports + [self.exports[0]])
        altered = copy.deepcopy(self.exports)
        altered[1]['binding']['groups'][0]['owner'] = 'foreign'
        result = json.loads((Path(altered[1]['root']) / 'result.json').read_text())
        result['binding'] = altered[1]['binding']
        result['owners'] = ['pq:foreign']
        altered[1]['result_sha256'] = self.write(Path(altered[1]['root']), 'result.json', result)
        with self.assertRaises(ValueError):
            assemble(self.meta, self.pin, altered)

    def test_cell_runtime_or_source_change_never_calls_statistics(self):
        cells = json.loads((self.meta / 'cells.json').read_text())
        cells[0]['official_split'] = 'test'
        self.proof['files']['cells.json'] = self.write(self.meta, 'cells.json', cells)
        pin = self.write(self.meta, 'result.json', self.proof)
        with patch('sonic_panel.pareto_final_report.run_report') as numerical:
            with self.assertRaises(ValueError):
                execute(self.root / 'report', self.meta, pin, self.exports, {})
            numerical.assert_not_called()

    def test_exactly_one_delegation_and_immutable_finished_report(self):
        output = self.root / 'report'
        with patch('sonic_panel.pareto_final_report.run_report', return_value={'synthetic': True}) as numerical:
            result = execute(output, self.meta, self.pin, self.exports, {'frozen': True})
            numerical.assert_called_once()
            self.assertEqual(result['statistical_calls'], 1)
            self.assertEqual(result['f0_gate_calls'], 0)
            self.assertEqual(result['files']['report.json'], sha_bytes((output / 'report.json').read_bytes()))
            with self.assertRaises(ValueError):
                execute(output, self.meta, self.pin, self.exports, {'frozen': True})
            numerical.assert_called_once()

    def test_changed_metadata_pin_or_export_binding_rejected(self):
        with self.assertRaises(ValueError):
            assemble(self.meta, '0' * 64, self.exports)
        self.exports[0]['binding']['runtime'] = 'wrong-runtime'
        with self.assertRaises(ValueError):
            assemble(self.meta, self.pin, self.exports)
