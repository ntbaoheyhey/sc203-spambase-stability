"""Invented metadata lineage controls; no official data, models or trials."""
import copy
import json
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import patch

import common
from b1_selection_recovery_provenance import validate_recovery, recovery_provenance


class RecoveryLineageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir='.')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.directory = self.root / 'validation-final-availability-continuation'
        self.counts = dict(allocated=150, pending=0, complete=148, failed=2, per_fold=[30]*5)
        self.summary = dict(counts=self.counts, unavailable=2)
        def pin(name):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(dict(fictional=name)))
            return common.artifact(path)
        self.selection = pin('selection.json')
        self.importance = pin('importance.json')
        self.intent = dict(parameters=dict(new_trials=0, maximum_total_trials=150,
            original_failed_slots=[0, 4], only_final_candidate_availability_changed=True,
            new_gpu_hours=0), snapshot=dict(states=dict(COMPLETE=148, FAIL=2),
            binding=pin('binding.json'), journal=pin('journal.json'), failure=pin('failure.json'),
            outer=[pin(f'outer-{f}.json') for f in range(5)],
            diagnosed_intents=[pin('lost-a/intent.json'), pin('lost-b/intent.json')]),
            sources=[pin('source.json')], diagnosis_pins=[pin('diagnosis.json')],
            controls=pin('controls.json'))
        self.result = dict(result=dict(status='SELECTION_COMPLETE_PENDING_RETENTION_AND_FREEZE',
            counts=self.counts, new_allocations=0, final=self.selection, importance=self.importance,
            frozen_selection_created=False, selected_test_scored=False, new_gpu_hours=0))

    def validate(self, intent=None, result=None):
        return validate_recovery(self.summary, self.selection, self.importance,
            intent or self.intent, result or self.result)

    def changed_result(self, **changes):
        result = copy.deepcopy(self.result)
        result['result'].update(changes)
        with self.assertRaises(RuntimeError):
            self.validate(result=result)

    def write_history(self):
        self.directory.mkdir()
        for name, value in [('intent.json', self.intent), ('result.json', self.result)]:
            (self.directory / name).write_text(json.dumps(value))

    def load(self):
        # Simulate only committed_json's successful reads; the production loader
        # still verifies every referenced metadata hash against real fixture bytes.
        def committed(path):
            return common.read(path), common.artifact(path)
        with patch.object(common, 'OUT', self.root), patch.dict('sys.modules',
                {'b1_official_plan': types.SimpleNamespace(committed_json=committed)}):
            return recovery_provenance(self.summary, self.selection, self.importance)

    def test_exact_completed_selection_is_bound(self):
        pins = self.validate()
        self.assertEqual(len(pins), 13)
        self.assertTrue(all(common.artifact(p['path']) == p for p in pins))

    def test_different_selection_refused(self):
        self.changed_result(final=dict(self.selection, sha256='0'*64))

    def test_different_importance_refused(self):
        self.changed_result(importance=dict(self.importance, sha256='0'*64))

    def test_failed_or_partial_continuation_refused(self):
        for status in ('FAIL', 'PARTIAL', 'STOPPED'):
            with self.subTest(status=status):
                self.changed_result(status=status)

    def test_new_allocations_or_early_test_refused(self):
        self.changed_result(new_allocations=1)
        self.changed_result(selected_test_scored=True)
        self.changed_result(frozen_selection_created=True)

    def test_changed_trial_counts_refused(self):
        self.changed_result(counts=dict(self.counts, failed=1, complete=149))

    def test_unresolved_original_history_refused(self):
        intent = copy.deepcopy(self.intent)
        intent['snapshot']['states']['INTENT'] = 1
        with self.assertRaises(RuntimeError):
            self.validate(intent=intent)

    def test_missing_outer_evidence_refused(self):
        intent = copy.deepcopy(self.intent)
        intent['snapshot']['outer'].pop()
        with self.assertRaises(RuntimeError):
            self.validate(intent=intent)

    def test_changed_scope_or_failed_slots_refused(self):
        for change in (dict(new_trials=1), dict(original_failed_slots=[0, 5]), dict(new_gpu_hours=1)):
            intent = copy.deepcopy(self.intent)
            intent['parameters'].update(change)
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                self.validate(intent=intent)

    def test_conflicting_or_nonportable_pin_refused(self):
        intent = copy.deepcopy(self.intent)
        intent['sources'].append(dict(intent['controls'], sha256='0'*64))
        with self.assertRaises(RuntimeError):
            self.validate(intent=intent)
        intent['sources'] = [dict(path='../outside.json', sha256='0'*64)]
        with self.assertRaises(RuntimeError):
            self.validate(intent=intent)

    def test_no_continuation_is_not_invented(self):
        self.assertIsNone(self.load())

    def test_lost_history_cannot_be_silently_omitted(self):
        study = self.root / 'local-only/b1-official-validation/study'
        study.mkdir(parents=True)
        (study/'final-fictional.json').write_text(json.dumps(dict(
            reason='KNOWN_AMBIGUOUS_METRIC_NOT_REPEATED; fictional receipt')))
        with self.assertRaises(RuntimeError):
            self.load()

    def test_incomplete_continuation_refused(self):
        self.directory.mkdir()
        with self.assertRaises(FileNotFoundError):
            self.load()

    def test_completed_fixture_pins_all_recovery_evidence(self):
        self.write_history()
        saved = self.load()
        self.assertEqual(saved['unavailable_configurations'], 2)
        self.assertEqual(len(saved['pins']), 15)
        self.assertEqual(saved['original_failed_slots'], [0, 4])

    def test_changed_dependency_refused(self):
        self.write_history()
        Path(self.intent['snapshot']['journal']['path']).write_text('changed')
        with self.assertRaises(RuntimeError):
            self.load()

    def test_lost_call_completed_later_refused(self):
        self.write_history()
        lost = Path(self.intent['snapshot']['diagnosed_intents'][0]['path']).parent
        (lost / 'complete.json').write_text('{}')
        with self.assertRaises(RuntimeError):
            self.load()


if __name__ == '__main__':
    unittest.main()
