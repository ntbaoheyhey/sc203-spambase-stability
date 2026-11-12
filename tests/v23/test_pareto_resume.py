"""Kaggle-only regression for post-metric report failures and missing-only resume."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from audit_metric_cache import snapshot, closeout
from sonic_panel.blend_parallel_score import execute_one
from sonic_panel.fgd_contracts import sha256_file
from sonic_panel.pareto_resume import restore_owned, record_owned
import test_blend_parallel_score as blend_tests


class Resume(unittest.TestCase):
    def fixture(self, root, kind='cheap'):
        original = root / 'original'
        render, row, entry, engine, calls = blend_tests.Execution().prepare(original, kind)
        record = execute_one(entry, row, render, engine, engine, original)
        spec = dict(render_owner='render-owner', scorer_kind='blend',
                    request_freeze={'sha256': 'frozen'}, render_result={'sha256': 'render'})
        proof = dict(status='PASS_PARTIAL_PARETO_SEALS_PRESERVED', full_metric_inventory_verified=True,
                     original_ref='lquangnhtt/sc203-original', original_version=1,
                     render_owner=spec['render_owner'], scorer_kind=spec['scorer_kind'],
                     request_freeze=spec['request_freeze'], render_result=spec['render_result'],
                     completed_requests=1, records=[dict(record, request=entry['request'])], files=[])
        for name in ('intent.json', 'result.json', 'complete.json'):
            path = original / entry['key'] / name
            proof['files'].append(dict(path=str(path), relative_path=entry['key'] + '/' + name,
                                       sha256=sha256_file(path), bytes=path.stat().st_size))
        manifest = root / 'receipt.json'
        def seal_proof():
            manifest.write_text(json.dumps(proof))
            spec['postmetric_resume'] = dict(manifest=dict(path=str(manifest), sha256=sha256_file(manifest)),
                 recovery_number=1, original_ref=proof['original_ref'])
        seal_proof()
        return spec, proof, seal_proof, entry, record, calls

    def test_report_directory_exists_before_metric_and_duplicate_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'report'
            entry = {'key': 'metrics/synthetic'}
            calls = []
            def evaluate():
                self.assertTrue((out / 'owned').is_dir())
                calls.append(1)
                return dict(key=entry['key'], result_sha256='fake', value={})
            record_owned(entry, {}, evaluate, out)
            self.assertEqual(len(calls), 1)
            with self.assertRaises(ValueError):
                record_owned(entry, {}, evaluate, out)
            self.assertEqual(len(calls), 1)

    def test_each_metric_kind_resumes_without_one_extra_call(self):
        for kind in ('cheap', 'pq', 'visqol'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                spec, proof, seal, entry, record, calls = self.fixture(root, kind)
                recovery = root / 'recovery'
                recovery.mkdir()
                restored = restore_owned(spec, [entry], recovery)
                def forbidden():
                    self.fail('Sealed metric executed again')
                self.assertEqual(record_owned(entry, restored, forbidden, recovery / 'report'), record)
                self.assertEqual(len(calls), 1)
                audit = closeout({entry['key']: record['result_sha256']}, recovery)
                self.assertEqual(audit['new_requests'], 0)
                self.assertEqual(audit['changed_imported_results'], 0)

    def test_completed_prefix_reused_and_missing_suffix_executes_once(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, proof, seal, first, record, old_calls = self.fixture(root)
            recovery = root / 'recovery'
            render, row, second, engine, new_calls = blend_tests.Execution().prepare(recovery, 'pq')
            restored = restore_owned(spec, [first, second], recovery)
            imported = snapshot(recovery)
            def forbidden():
                self.fail('Original request replayed')
            record_owned(first, restored, forbidden, recovery / 'report')
            record_owned(second, restored, lambda: execute_one(second, row, render, engine, engine, recovery), recovery / 'report')
            audit = closeout(imported, recovery)
            self.assertEqual(len(old_calls), 1)
            self.assertEqual(len(new_calls), 1)
            self.assertEqual(audit['imported_requests'], 1)
            self.assertEqual(set(audit['new_request_results']), {second['key']})

    def test_incomplete_or_changed_proof_refused_before_copy(self):
        for change in ('owner', 'freeze', 'render', 'version', 'kind', 'count', 'missing', 'extra', 'request', 'value', 'seal', 'bytes'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                spec, proof, seal, entry, record, calls = self.fixture(root)
                if change == 'owner': proof['render_owner'] = 'other'
                elif change == 'freeze': proof['request_freeze'] = {}
                elif change == 'render': proof['render_result'] = {}
                elif change == 'version': proof['original_version'] = 2
                elif change == 'kind': proof['scorer_kind'] = 'pq'
                elif change == 'count': proof['completed_requests'] = 2
                elif change == 'missing': proof['files'].pop()
                elif change == 'extra': proof['files'].append(copy.deepcopy(proof['files'][0]))
                elif change == 'request': proof['records'][0]['request'] = {}
                elif change == 'value': proof['records'][0]['value'] = {'changed': True}
                elif change == 'seal': proof['records'][0]['result_sha256'] = '0' * 64
                else: Path(proof['files'][0]['path']).write_text('{}')
                seal()
                recovery = root / 'recovery'
                recovery.mkdir()
                with self.assertRaises(ValueError):
                    restore_owned(spec, [entry], recovery)
                self.assertEqual(snapshot(recovery), {})
                self.assertEqual(len(calls), 1)

    def test_second_recovery_or_unassigned_request_refused(self):
        for change in ('second', 'unassigned', 'duplicate'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                spec, proof, seal, entry, record, calls = self.fixture(root)
                entries = [entry]
                if change == 'second': spec['postmetric_resume']['recovery_number'] = 2
                elif change == 'unassigned': entries = []
                else: entries.append(entry)
                with self.assertRaises(ValueError):
                    restore_owned(spec, entries, root / 'empty')

    def test_existing_seal_or_partial_intent_blocks_import(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec, proof, seal, entry, record, calls = self.fixture(root)
            with self.assertRaises(ValueError):
                restore_owned({}, [entry], root / 'original')
            target = root / 'partial' / entry['key']
            target.mkdir(parents=True)
            (target / 'intent.json').write_text('{}')
            with self.assertRaises(AssertionError):
                restore_owned(spec, [entry], root / 'partial')
            self.assertEqual(restore_owned({}, [entry], root / 'empty'), {})


if __name__ == '__main__':
    unittest.main()
