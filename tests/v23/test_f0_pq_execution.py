"""Kaggle-only assignment checks for the supplemental production-quality runner."""
import copy
from pathlib import Path
import tempfile
import unittest

from sonic_panel.f0_pq_execution import main, validate_assignment
from sonic_panel.f0_pq_ownership import build_supplement
from test_f0_pq_ownership import inputs


def fixture():
    data = inputs()
    plan = build_supplement(*data)
    batches = data[1]
    for batch in batches:
        batch['status'] = ('COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE' if batch['arm'] == 'FGD'
                           else 'COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE')
    return plan, batches


class Assignment(unittest.TestCase):
    def test_both_original_render_schemas_and_order(self):
        plan, batches = fixture()
        for batch in batches:
            original = copy.deepcopy(batch)
            arm = batch['arm']
            if arm == 'FGD':
                batch.pop('arm')  # The original FGD result has no top-level arm.
            entries = validate_assignment(plan, batch, batch['owner'], arm)
            self.assertEqual(len(entries), 448)
            self.assertTrue(all(e['request']['kind'] == 'pq' for e in entries))
            batch['rows'].reverse()
            self.assertEqual(entries, validate_assignment(plan, batch, batch['owner'], arm))
            self.assertEqual(len(original['rows']), 448)

    def test_reused_requests_are_excluded(self):
        plan, batches = fixture()
        chosen = next(e for e in plan['requests'] if e['owner'] == 'fgd-pq')
        chosen['disposition'] = 'REUSE_ORIGINAL_SEAL'
        entries = validate_assignment(plan, batches[0], 'fgd-pq', 'FGD')
        self.assertEqual(len(entries), 447)
        self.assertNotIn(chosen['key'], {e['key'] for e in entries})

    def test_wrong_runtime_status_owner_arm_or_support_refused(self):
        for change in ('runtime', 'status', 'owner', 'arm', 'duplicate', 'missing'):
            plan, batches = fixture()
            batch = batches[0]
            if change == 'runtime': batch['metric_binding'] = 'changed'
            elif change == 'status': batch['status'] = 'PARTIAL'
            elif change == 'owner': plan['owners'].remove('fgd-pq')
            elif change == 'arm': batch['arm'] = 'DFT'
            elif change == 'duplicate': batch['rows'].append(batch['rows'][0])
            else: batch['rows'].pop()
            with self.assertRaises(ValueError):
                validate_assignment(plan, batch, 'fgd-pq', 'FGD')

    def test_test_split_tampered_wave_recipe_or_locator_refused(self):
        for change in ('test', 'role', 'hash', 'path', 'rate', 'label', 'locator', 'kind', 'key'):
            plan, batches = fixture()
            batch = batches[0]
            entry = next(e for e in plan['requests'] if e['owner'] == 'fgd-pq')
            row = next(r for r in batch['rows'] if r['sample_id'] == entry['locator']['sample_id'])
            if change == 'test': row['official_split'] = 'test'
            elif change == 'role': row['role'] = 'fgd-select'
            elif change == 'hash': row['waves']['oracle']['sha256'] = 'changed'
            elif change == 'path': row['waves']['oracle']['path'] = '../changed.wav'
            elif change == 'rate': row['waves']['oracle']['sample_rate'] = 48000
            elif change == 'label': entry['locator']['label'] = 'clean_condition'
            elif change == 'locator': entry['locator']['owner'] = 'dft-pq'
            elif change == 'kind': entry['request']['kind'] = 'cheap'
            else: entry['key'] = 'metrics/changed'
            with self.assertRaises(ValueError):
                validate_assignment(plan, batch, 'fgd-pq', 'FGD')

    def test_existing_output_and_gpu_refuse_before_metric_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory) / 'output'
            existing.mkdir()
            with self.assertRaises(ValueError):
                main({}, 0, output=existing)
            with self.assertRaises(ValueError):
                main({'gpu': True}, 0, output=Path(directory) / 'uncreated')
            self.assertFalse((Path(directory) / 'uncreated').exists())


if __name__ == '__main__':
    unittest.main()
