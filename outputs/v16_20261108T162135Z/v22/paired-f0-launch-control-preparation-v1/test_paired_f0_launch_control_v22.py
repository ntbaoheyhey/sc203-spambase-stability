"""Crash-window launch safety checks; no account, model or metric calls."""
import tempfile
import unittest
from pathlib import Path

from submit_paired_f0_current_v22 import require_first_attempt


class OriginalLaunchOwnership(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / 'fgd-f0-oracle-v22'
        self.folder.mkdir()
        self.ref = 'lquangnhtt/sc203-unit-fixture'

    def test_absent_attempt_permitted(self):
        require_first_attempt(self.folder, self.ref, [], [])

    def test_each_partial_submission_window_refused(self):
        for name in ('submission-intent.json', 'submission.json', 'submission-result.json'):
            with self.subTest(name=name):
                path = self.folder / name
                path.write_text('{}')
                with self.assertRaises(ValueError):
                    require_first_attempt(self.folder, self.ref, [], [])
                path.unlink()

    def test_remote_identity_without_local_submission_refused(self):
        for prefix in ('', '/code/'):
            with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                require_first_attempt(self.folder, self.ref, [{'ref': prefix + self.ref}], [])

    def test_reservation_written_before_intent_refused(self):
        with self.assertRaises(ValueError):
            require_first_attempt(self.folder, self.ref, [], [
                dict(entry_id=self.folder.name + '-reservation')])

    def test_same_kernel_under_other_ledger_id_refused(self):
        with self.assertRaises(ValueError):
            require_first_attempt(self.folder, self.ref, [], [
                dict(entry_id='historical-alias', kernel='/code/' + self.ref)])

    def test_independent_arm_does_not_block_original_arm(self):
        require_first_attempt(self.folder, self.ref,
            [{'ref': 'lquangnhtt/sc203-other-arm'}],
            [dict(entry_id='dft-f0-oracle-v22-reservation', kernel='lquangnhtt/sc203-other-arm')])


if __name__ == '__main__':
    unittest.main(verbosity=2)
