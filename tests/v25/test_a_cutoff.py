import copy
import unittest
from a_cutoff import require_joint_cutoff


class CutoffTests(unittest.TestCase):
    def setUp(self):
        self.sources = [str(i) for i in range(64)]
        self.rows = [dict(config_id=f'J{j:02d}', source_id=sid,
                          score_job=f'score-{j}', official_split='train',
                          result_sha256='a' * 64, table_sha256='b' * 64,
                          collected_utc='2026-11-19T17:59:59+07:00')
                     for j in range(40) for sid in self.sources]

    def rejected(self):
        with self.assertRaises((AssertionError, ValueError, TypeError)):
            require_joint_cutoff(self.rows, self.sources)

    def test_complete_before_cutoff_preserves_input(self):
        before = copy.deepcopy(self.rows)
        receipt = require_joint_cutoff(self.rows, self.sources)
        self.assertTrue(receipt['eligible'])
        self.assertEqual(receipt['score_identities'], 2560)
        self.assertEqual(receipt['latest_collection_utc'], '2026-11-19T10:59:59+00:00')
        self.assertEqual(self.rows, before)

    def test_exact_cutoff_is_not_before_deadline(self):
        for row in self.rows:
            row['collected_utc'] = '2026-11-19T11:00:00+00:00'
        self.rejected()

    def test_one_late_score_blocks(self):
        self.rows[-1]['collected_utc'] = '2026-11-19T11:00:00.000001+00:00'
        self.rejected()

    def test_naive_timestamp_blocks(self):
        self.rows[-1]['collected_utc'] = '2026-11-19T10:00:00'
        self.rejected()

    def test_one_missing_score_blocks(self):
        self.rows.pop()
        self.rejected()

    def test_duplicate_cannot_replace_missing(self):
        self.rows[-1] = self.rows[0]
        self.rejected()

    def test_test_split_blocks(self):
        self.rows[-1]['official_split'] = 'test'
        self.rejected()

    def test_conflicting_receipt_blocks(self):
        self.rows[-1]['table_sha256'] = 'c' * 64
        self.rejected()

    def test_bad_hash_blocks(self):
        self.rows[-1]['result_sha256'] = 'not-a-sha'
        self.rejected()

    def test_foreign_config_or_source_blocks(self):
        self.rows[-1]['config_id'] = 'O00'
        self.rejected()
        self.rows[-1]['config_id'] = 'J39'
        self.rows[-1]['source_id'] = 'unknown'
        self.rejected()


if __name__ == '__main__':
    unittest.main()
