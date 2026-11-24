import unittest
from types import SimpleNamespace

from b1_val_budget import StudyBudget
from budget_report import report


def fixture(snapshot):
    return SimpleNamespace(audit=lambda:dict(snapshot), limits={'validation':200},
        headroom=15,used={'validation':20},max_charged={'validation':24},
        write_checks=4,audit_count=3,minimum_free=100)


class BudgetReportControls(unittest.TestCase):
    def test_original_duplicate_is_reproduced(self):
        with self.assertRaisesRegex(TypeError,'headroom_bytes'):
            StudyBudget.report(fixture({'headroom_bytes':15,'output_deleted':False}))

    def test_identical_fields_merge_without_loss(self):
        result=report(fixture({'headroom_bytes':15,'output_deleted':False,'free_bytes':100}))
        self.assertEqual(result['headroom_bytes'],15)
        self.assertFalse(result['output_deleted'])
        self.assertEqual(result['free_bytes'],100)
        self.assertEqual(result['before_write_checks'],4)

    def test_disjoint_snapshot_matches_original(self):
        value={'free_bytes':100,'required_free_bytes':90}
        self.assertEqual(report(fixture(value)),StudyBudget.report(fixture(value)))

    def test_conflicting_headroom_refuses(self):
        with self.assertRaisesRegex(RuntimeError,'Conflicting'):
            report(fixture({'headroom_bytes':14}))

    def test_deletion_conflict_refuses(self):
        with self.assertRaisesRegex(RuntimeError,'Conflicting'):
            report(fixture({'output_deleted':True}))

    def test_capacity_failure_propagates(self):
        value=fixture({})
        def fail():
            raise RuntimeError('capacity failed')
        value.audit=fail
        with self.assertRaisesRegex(RuntimeError,'capacity failed'):
            report(value)


if __name__=='__main__':
    unittest.main()
