"""Protect D3 against old packages, unauthorized saves and duplicate allocation."""
import base64
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
sys.path.insert(0, str(ROOT))
from d3_gpu_budget import bounded_timeout, is_d3_bundle, reserve_before_save, validate_authority
from src.lanes.c3.d3_contract_v33 import BUDGET, KERNEL_REF, REQUEST_SHA256, validate_spec


def authority(**changes):
    record = dict(BUDGET, submission_authorized=True, authorized_by='C1',
                  authorization_message_id='C1-999', kernel_ref=KERNEL_REF,
                  script_sha256='a' * 64, request_sha256=REQUEST_SHA256,
                  audit_result_sha256='b' * 64)
    record.update(changes)
    return record


class D3BudgetTests(unittest.TestCase):
    def test_pending_allocation_cannot_authorize_save(self):
        validate_authority(authority(), 'a' * 64, 'b' * 64)
        for change in [dict(submission_authorized=False), dict(authorized_by='C4'),
                       dict(script_sha256='c' * 64), dict(audit_result_sha256='c' * 64),
                       dict(request_sha256='c' * 64), dict(server_timeout_seconds=7200),
                       dict(reserved_gpu_hours=4), dict(automatic_retry=True),
                       dict(campaign='C2-v33-E2-E3-render-eval')]:
            with self.subTest(change=change), self.assertRaises(AssertionError):
                validate_authority(authority(**change), 'a' * 64, 'b' * 64)

    def test_old_full_packages_route_to_closed_d3_guard(self):
        payload = dict(spec=dict(candidate_arms=['S', 'SEP_SM', 'SEP_SM_V']))
        source = 'BLOB=' + repr(base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode())
        metadata = dict(id='vanthinhh/sc203-c3-v33-d3-p001-full-r2', enable_gpu=True)
        self.assertTrue(is_d3_bundle(source, metadata))
        self.assertFalse(is_d3_bundle(source, dict(metadata, enable_gpu=False)))

    def test_quota_cannot_shorten_approved_session(self):
        self.assertEqual(bounded_timeout(authority(), 1), 3600)
        with self.assertRaises(AssertionError):
            bounded_timeout(authority(), .999)
        with self.assertRaises(AssertionError):
            bounded_timeout(authority(submission_authorized=False), 2)

    def test_same_allocation_is_mirrored_once_even_after_failure(self):
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/lanes/c3/process') as folder:
            ledger = Path(folder) / 'ledger.jsonl'
            manifest = dict(kernel_ref=KERNEL_REF, script_sha256='a' * 64, submission_commit='c' * 40)
            row = reserve_before_save(authority(), manifest, 3600, ledger)
            self.assertEqual(row['reserved_gpu_hours'], 2)
            with self.assertRaises(AssertionError):
                reserve_before_save(authority(), manifest, 3600, ledger)
            self.assertEqual(len(ledger.read_text().splitlines()), 1)

    def test_contract_preserves_real_request_order_and_deadlines(self):
        request = json.loads((ROOT / 'outputs/lanes/c3/requests/d3_paired_full_vocal_plan_v33.json').read_text())
        common = dict(request, request_sha256=REQUEST_SHA256)
        spec = dict(common, gpu_budget=dict(BUDGET), component_timeout_seconds=dict(main=2700, vocal=600),
                    worker_deadline_seconds=3300, components=dict(main=common, vocal=copy.deepcopy(common)))
        validate_spec(spec)
        changed = copy.deepcopy(spec)
        changed['items'].reverse()
        with self.assertRaises(AssertionError):
            validate_spec(changed)
        changed = copy.deepcopy(spec)
        changed['components']['vocal']['items'].pop()
        with self.assertRaises(AssertionError):
            validate_spec(changed)


if __name__ == '__main__':
    unittest.main()
