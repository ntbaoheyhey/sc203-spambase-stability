"""Reject unsafe continuation states using fabricated journal metadata only."""
from common import *
import copy
import io
import unittest
from unittest.mock import patch

import continue_validation_bounded as target
import b1_val_controller
import b1_val_trial_journal


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.root = self.directory / self._testMethodName
        self.root.mkdir()
        self.official = self.root / 'official'
        self.local = self.root / 'local'
        self.official.mkdir()
        self.counts = dict(allocated=9, per_fold=[9, 0, 0, 0, 0], complete=7,
                           failed=2, pending=0, real_trials=9, scope='official_val')
        self.binding = dict(scope='official_val', synthetic_fixture=True)
        put(self.official / 'binding.json', self.binding)
        put(self.root / 'validation-pending-resume/result.json', dict(result=dict(
            status='FAIL', error='Pending-only continuation changed allocation or did not resolve slot7')))
        put(self.official / 'attempts/0004/result.json', dict(
            status='PARTIAL', new_allocations=1, counts=self.counts))
        self.journal = self.local / 'study/journal/events.jsonl'
        self.journal.parent.mkdir(parents=True)
        self.journal.write_text(json.dumps(dict(spec=dict(specification_hash='a' * 64))) + '\n')
        self.old = []
        for number in range(2):
            path = self.local / f'execution/metrics/old-{number}/intent.json'
            put(path, dict(synthetic=True, number=number))
            self.old.append(artifact(path))
        put(self.root / 'validation-second-budget-recovery-v2/result.json',
            dict(preserved_lost_intents=self.old))
        owner = self
        class FakeJournal:
            def __init__(self, *args, **kwargs):
                self.state = dict(slots=[dict(slot_id=i, status='FAIL' if i in (0, 4) else 'COMPLETE')
                                        for i in range(9)])
                self.closed = False
                owner.instance = self
            def counts(self): return copy.deepcopy(owner.counts)
            def close(self): self.closed = True
        self.patches = [patch.object(target, 'OUT', self.root), patch.object(target, 'ROOT', self.official),
            patch.object(target, 'LOCAL', self.local),
            patch.object(b1_val_controller, 'prepare', return_value=(self.binding, [])),
            patch.object(b1_val_trial_journal, 'TrialJournal', FakeJournal)]
        for item in self.patches: item.start()
        for item in reversed(self.patches): self.addCleanup(item.stop)

    def replace(self, path, value):
        path.write_text(json.dumps(value))  # Fabricated fixture only.

    def test_resolved_original_state_allowed(self):
        result = target.inspect_resolved_pending()
        self.assertEqual(result['counts'], self.counts)
        self.assertEqual(150 - result['counts']['allocated'], 141)
        self.assertEqual(result['preserved_ambiguous_intents'], self.old)
        self.assertTrue(self.instance.closed)

    def test_unknown_previous_failure_refused(self):
        self.replace(self.root / 'validation-pending-resume/result.json',
                     dict(result=dict(status='FAIL', error='Unknown worker failure')))
        with self.assertRaisesRegex(RuntimeError, 'diagnosed allocation error'):
            target.inspect_resolved_pending()

    def test_pending_slot_refused(self):
        self.counts.update(complete=6, pending=1)
        with self.assertRaisesRegex(RuntimeError, 'nine original slots'):
            target.inspect_resolved_pending()
        self.assertTrue(self.instance.closed)

    def test_changed_binding_refused(self):
        self.replace(self.official / 'binding.json', dict(scope='different'))
        with self.assertRaisesRegex(RuntimeError, 'binding changed'):
            target.inspect_resolved_pending()

    def test_new_ambiguous_call_refused(self):
        put(self.local / 'execution/metrics/new/intent.json', dict(synthetic=True))
        with self.assertRaisesRegex(RuntimeError, 'New unresolved metric intent'):
            target.inspect_resolved_pending()
        self.assertTrue(self.instance.closed)

    def test_changed_old_intent_refused(self):
        self.replace(Path(self.old[0]['path']), dict(synthetic=True, altered=True))
        with self.assertRaisesRegex(RuntimeError, 'unresolved metric intent|intent changed'):
            target.inspect_resolved_pending()

    def test_nonpartial_controller_refused(self):
        self.replace(self.official / 'attempts/0004/result.json',
                     dict(status='FAIL', new_allocations=1, counts=self.counts))
        with self.assertRaisesRegex(RuntimeError, 'completed its one extra slot'):
            target.inspect_resolved_pending()


def main():
    name = 'bounded-validation-preflight-controls-v2'
    ctx = launch(name, __file__, parameters=dict(
        synthetic=True, new_metrics=0, new_real_trials=0, new_gpu_hours=0))
    dest = OUT / name
    dest.mkdir()
    PreflightTests.directory = OUT / 'local-only' / name
    PreflightTests.directory.mkdir()
    put(dest / 'intent.json', dict(utc=now(),
        implementation=artifact('scripts/v16/continue_validation_bounded.py')))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(PreflightTests))
    (dest / 'tests.redacted.log').write_text(redact(stream.getvalue()))
    report = dict(utc=now(), status='PASS' if result.wasSuccessful() else 'FAIL',
                  tests_run=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                  new_metrics=0, new_real_trials=0, new_gpu_hours=0, official_audio_read=False)
    put(dest / 'result.json', report)
    record(ctx, 'v16_bounded_validation_preflight_controls_v2',
           [dest / 'intent.json', dest / 'result.json', dest / 'tests.redacted.log'],
           status=report['status'], split='synthetic')
    print(json.dumps(report))
    if not result.wasSuccessful(): raise RuntimeError('Preflight regression controls failed')


if __name__ == '__main__':
    main()
