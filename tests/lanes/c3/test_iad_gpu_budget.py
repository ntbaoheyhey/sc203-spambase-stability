"""Protect real IAD GPU caps and failed-save reservations; no model calls."""
import base64
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
from iad_gpu_budget import CAMPAIGN, bounded_timeout, budget_from_bundle, reserve_before_save


def budget(**changes):
    value = dict(campaign=CAMPAIGN, stage='E2', reservation_id='test-e2-1',
                 submission_authorized=True, authorized_by='C2', authorization_message_id='C2-999',
                 allocated_gpu_count=2, server_timeout_seconds=7200,
                 reserved_gpu_hours=4, failure_refund_allowed=False)
    value.update(changes)
    return value


class BudgetTests(unittest.TestCase):
    def test_full_iad_cannot_use_legacy_focus_without_approval(self):
        source = 'BLOB=' + repr(base64.b64encode(zlib.compress(json.dumps({'spec': {}}).encode())).decode())
        metadata = dict(enable_gpu=True, kernel_sources=['hngnguynqucc/sc203-c2-iad-render-e2-p001-r1'])
        with self.assertRaises(AssertionError):
            budget_from_bundle(source, metadata)
        metadata['enable_gpu'] = False
        self.assertIsNone(budget_from_bundle(source, metadata))

    def test_server_cap_and_actual_quota_both_apply(self):
        self.assertEqual(bounded_timeout(budget(), 12), 7200)
        self.assertEqual(bounded_timeout(budget(), .5), 1800)
        with self.assertRaises(AssertionError):
            bounded_timeout(budget(submission_authorized=False), 12)
        with self.assertRaises(AssertionError):
            bounded_timeout(budget(reserved_gpu_hours=2), 12)

    def test_failed_or_unknown_save_keeps_reservation(self):
        parent = ROOT / 'outputs/lanes/c3/process'; parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            ledger = Path(directory) / 'ledger.jsonl'
            manifest = dict(kernel_ref='vanthinhh/sc203-c3-iad-a', script_sha256='a'*64, submission_commit='b'*40)
            reserve_before_save(budget(), manifest, 7200, ledger)
            with self.assertRaises(AssertionError):
                reserve_before_save(budget(), manifest, 7200, ledger)
            with self.assertRaises(AssertionError):
                reserve_before_save(budget(reservation_id='test-e2-retry'), dict(manifest, kernel_ref='vanthinhh/sc203-c3-iad-b'), 7200, ledger)
            reserve_before_save(budget(stage='E3', reservation_id='test-e3-1'), dict(manifest, kernel_ref='vanthinhh/sc203-c3-iad-c'), 7200, ledger)
            self.assertEqual(sum(json.loads(x)['reserved_gpu_hours'] for x in ledger.read_text().splitlines()), 8)


if __name__ == '__main__':
    unittest.main()
