"""Synthetic seal/transport contracts; run only in the pinned Kaggle runtime."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sonic_panel.blend_request_plan import requests_for
from sonic_panel.pareto_seal_report import (
    audit_new_owner, read_seal, resolve_cells, run_report, sha_bytes, verify_records,
)


class ParetoSealContracts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.runtime = 'a' * 64
        self.visqol = {'synthetic': 'same-pinned-build'}
        self.requests = requests_for('b' * 64, 'c' * 64, ['eq'], self.runtime, self.visqol)
        self.records, self.hashes = [], {}
        for kind, req in self.requests.items():
            value = {'ssim': 0.6, 'kl_x1000': -0.0001} if kind == 'cheap' else (
                7.1 if kind == 'pq' else {'value': 3.9})
            folder = self.root / req['key']
            folder.mkdir(parents=True)
            raw = (json.dumps(dict(request=req['request'], value=value), indent=2) + '\n').encode()
            wanted = sha_bytes(raw)
            (folder / 'intent.json').write_text(json.dumps(req['request']))
            (folder / 'result.json').write_bytes(raw)
            (folder / 'complete.json').write_text(json.dumps(dict(result_sha256=wanted)))
            self.hashes[req['key']] = wanted
            self.records.append(read_seal(self.root, req['key'], wanted, req['request']))

    def union(self):
        return verify_records(self.records, self.hashes,
                              {r['key']: r['request'] for r in self.requests.values()})

    def cells(self):
        manifest = dict(role='fgd-dev', sources=64, rows=[])
        cells = []
        for i in range(64):
            for j in range(7):
                meta = dict(id=f'{i}_{j}', source_id=str(i), role='fgd-dev',
                            official_split='train', specifics=['eq'])
                manifest['rows'].append(meta)
                common = dict(sample_id=meta['id'], source_id=meta['source_id'], role='fgd-dev',
                              official_split='train', attributes=['eq'], audio_sha256='b' * 64,
                              clean_sha256='c' * 64, runtime=self.runtime, visqol=self.visqol,
                              requests=self.requests)
                cells.extend(dict(common, system='blend', alpha_index=k) for k in range(11))
                cells.append(dict(common, system='FGD', alpha_index=None,
                                  reported=dict(ssim=0.6, visqol=3.9)))
        return manifest, cells

    def test_raw_bytes_and_reused_aliases_preserve_signed_metrics(self):
        union = verify_records(self.records + self.records, self.hashes)
        self.assertEqual(len(union['values']), 3)
        self.assertEqual(union['values'][self.requests['cheap']['key']]['kl_x1000'], -0.0001)

    def test_changed_result_or_complete_seal_rejected(self):
        for field in ('result_text', 'result_sha256', 'seal', 'intent'):
            records = copy.deepcopy(self.records)
            if field == 'result_text':
                records[0][field] += ' '
            elif field == 'result_sha256':
                records[0][field] = 'd' * 64
            elif field == 'seal':
                records[0][field]['result_sha256'] = 'd' * 64
            else:
                records[0][field]['runtime'] = 'd' * 64
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_records(records, self.hashes)

    def test_incomplete_unknown_and_wrong_frozen_request_rejected(self):
        with self.assertRaises(ValueError):
            verify_records(self.records[:-1], self.hashes)
        with self.assertRaises(ValueError):
            verify_records(self.records, {})
        with self.assertRaises(ValueError):
            verify_records(self.records, self.hashes, {self.records[0]['key']: {'wrong': True}})

    def test_partial_unsafe_or_symlink_seal_rejected(self):
        req = self.requests['cheap']
        with self.assertRaises(ValueError):
            read_seal(self.root, '../' + req['key'], self.hashes[req['key']])
        complete = self.root / req['key'] / 'complete.json'
        saved = self.root / 'saved-complete.json'
        complete.rename(saved)
        with self.assertRaises(ValueError):
            read_seal(self.root, req['key'], self.hashes[req['key']])
        complete.symlink_to(saved)
        with self.assertRaises(ValueError):
            read_seal(self.root, req['key'], self.hashes[req['key']])

    def test_complete_clusters_resolve_once_per_source(self):
        manifest, cells = self.cells()
        result = resolve_cells(manifest, cells, self.union(), ['FGD'])
        self.assertEqual(result['grid'].shape, (64, 11, 4))
        self.assertEqual(result['candidates']['FGD'].shape, (64, 4))
        self.assertEqual(len(result['used_keys']), 3)

    def test_missing_support_never_reaches_statistics(self):
        manifest, cells = self.cells()
        with patch('sonic_panel.pareto_seal_report.bootstrap_report') as bootstrap:
            with self.assertRaises(ValueError):
                run_report(manifest, cells[:-1], self.union(), ['FGD'])
            bootstrap.assert_not_called()

    def test_duplicate_alpha_or_arm_refused(self):
        manifest, cells = self.cells()
        for repeated in (cells[0], cells[-1]):
            with self.assertRaises(ValueError):
                resolve_cells(manifest, cells + [repeated], self.union(), ['FGD'])

    def test_changed_audio_runtime_attributes_split_and_summary_refused(self):
        manifest, cells = self.cells()
        for field, value in [('audio_sha256', 'd' * 64), ('runtime', 'e' * 64),
                             ('attributes', ['volume']), ('official_split', 'test'),
                             ('reported', {'ssim': 0.8})]:
            bad = [dict(cells[0], **{field: value}), *cells[1:]]
            with self.subTest(field=field), self.assertRaises(ValueError):
                resolve_cells(manifest, bad, self.union(), ['FGD'])

    def test_new_owner_exact_inventory_and_partial_audit(self):
        req = self.requests['pq']
        plan_pin = dict(path='original-plan.json', sha256='e' * 64)
        plan = dict(runtime=self.runtime, requests=[dict(req, disposition='SINGLE_NEW_F0_PQ_OWNER', owner='pq-owner')])
        folder = self.root / 'f0-supplemental-pq'
        folder.mkdir()
        audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
                     imported_requests=0, new_requests=1, sealed_requests=1,
                     new_request_results={req['key']: self.hashes[req['key']]})
        lock = dict(owner='pq-owner', pq_plan=plan_pin, runtime=self.runtime, expected_keys=[req['key']])
        (folder / 'run-lock.json').write_text(json.dumps(lock))

        def write_result():
            raw_audit = json.dumps(audit).encode()
            (folder / 'metric-audit.json').write_bytes(raw_audit)
            result = dict(status='COMPLETE_F0_SUPPLEMENTAL_PQ', owner='pq-owner', pq_plan=plan_pin,
                official_split='train', role='fgd-dev', selection=False, fresh_test_accessed=False,
                reused_metric_calls=0, model_generation_calls=0, training_steps=0, gpu_hours=0,
                cheap_metric_calls=0, visqol_metric_calls=0, metric_audit_sha256=sha_bytes(raw_audit),
                records=[dict(key=req['key'], result_sha256=self.hashes[req['key']], value=7.1)])
            raw = json.dumps(result).encode()
            (folder / 'result.json').write_bytes(raw)
            return sha_bytes(raw)

        result_hash = write_result()
        cert = audit_new_owner(self.root, folder.name, 'pq', 'pq-owner', plan, plan_pin, result_hash)
        self.assertEqual(cert['status'], 'VERIFIED_FROZEN_PARETO_OWNER')
        audit['pending_intents'] = 1
        with self.assertRaises(ValueError):
            audit_new_owner(self.root, folder.name, 'pq', 'pq-owner', plan, plan_pin, write_result())

    def resumed_fixture(self):
        req = self.requests['pq']
        plan_pin = dict(path='original-plan.json', sha256='e' * 64)
        plan = dict(runtime=self.runtime, requests=[dict(req, disposition='SINGLE_NEW_F0_PQ_OWNER', owner='pq-owner')])
        folder = self.root / 'f0-supplemental-pq'
        folder.mkdir()
        lock = dict(owner='pq-owner', pq_plan=plan_pin, runtime=self.runtime, expected_keys=[req['key']],
                    request_freeze={'sha256': 'freeze'}, render_result={'sha256': 'render'})
        (folder / 'run-lock.json').write_text(json.dumps(lock))
        proof = dict(status='PASS_PARTIAL_PARETO_SEALS_PRESERVED', full_metric_inventory_verified=True,
                     original_ref='lquangnhtt/sc203-original', original_version=1, render_owner='pq-owner',
                     scorer_kind='pq', request_freeze=lock['request_freeze'], render_result=lock['render_result'],
                     completed_requests=1, files=[], records=[dict(key=req['key'], request=req['request'],
                     result_sha256=self.hashes[req['key']], value=7.1)])
        for leaf in ('intent.json', 'result.json', 'complete.json'):
            relative = Path('original-seals') / req['key'] / leaf
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((self.root / req['key'] / leaf).read_bytes())
            proof['files'].append(dict(relative_path=req['key'] + '/' + leaf, path=str(relative),
                bytes=path.stat().st_size, sha256=sha_bytes(path.read_bytes())))
        audit = dict(status='PASS', pending_intents=0, changed_imported_results=0,
                     imported_requests=1, new_requests=0, sealed_requests=1, new_request_results={})
        result = dict(status='COMPLETE_F0_SUPPLEMENTAL_PQ', owner='pq-owner', pq_plan=plan_pin,
                      official_split='train', role='fgd-dev', selection=False, fresh_test_accessed=False,
                      reused_metric_calls=0, model_generation_calls=0, training_steps=0, gpu_hours=0,
                      cheap_metric_calls=0, visqol_metric_calls=0, resumed_requests=1,
                      render_result=lock['render_result'], records=[dict(key=req['key'],
                      result_sha256=self.hashes[req['key']], value=7.1)])
        def seal():
            raw = json.dumps(proof).encode()
            (self.root / 'resume.json').write_bytes(raw)
            result['postmetric_resume'] = dict(recovery_number=1, original_ref=proof['original_ref'],
                manifest=dict(path='resume.json', sha256=sha_bytes(raw)))
            raw_audit = json.dumps(audit).encode()
            (folder / 'metric-audit.json').write_bytes(raw_audit)
            result['metric_audit_sha256'] = sha_bytes(raw_audit)
            raw_result = json.dumps(result).encode()
            (folder / 'result.json').write_bytes(raw_result)
            return sha_bytes(raw_result)
        return req, plan, plan_pin, proof, audit, result, seal

    def test_resumed_owner_audits_original_hashes_without_metrics(self):
        req, plan, pin, proof, audit, result, seal = self.resumed_fixture()
        cert = audit_new_owner(self.root, 'f0-supplemental-pq', 'pq', 'pq-owner', plan, pin, seal())
        self.assertEqual(cert['status'], 'VERIFIED_FROZEN_PARETO_OWNER')
        self.assertEqual(cert['records'][0]['result_sha256'], self.hashes[req['key']])
        self.assertEqual(cert['metric_calls'], 0)

    def test_resumed_owner_overlap_binding_and_original_bytes_refused(self):
        req, plan, pin, proof, audit, result, seal = self.resumed_fixture()
        original_proof, original_audit = copy.deepcopy(proof), copy.deepcopy(audit)
        for change in ('overlap', 'missing-import', 'owner', 'count', 'freeze', 'file'):
            proof.clear(); proof.update(copy.deepcopy(original_proof))
            audit.clear(); audit.update(copy.deepcopy(original_audit))
            if change == 'overlap': audit['new_request_results'][req['key']] = self.hashes[req['key']]
            elif change == 'missing-import': audit['imported_requests'] = 0
            elif change == 'owner': proof['render_owner'] = 'foreign'
            elif change == 'count': proof['completed_requests'] = 2
            elif change == 'freeze': proof['request_freeze'] = {}
            else: (self.root / proof['files'][0]['path']).write_text('{}')
            with self.subTest(change=change), self.assertRaises(ValueError):
                audit_new_owner(self.root, 'f0-supplemental-pq', 'pq', 'pq-owner', plan, pin, seal())


if __name__ == '__main__':
    unittest.main()
