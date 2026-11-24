"""Run on Kaggle: reservations cannot hide retries or duplicate allocations."""
import copy
import unittest
from a_budget import validate


class BudgetTest(unittest.TestCase):
    def setUp(self):
        self.plan=dict(n_configs=62,quality_numbers_read=0,pilot_charge_quota_hours=3.9,
            jobs=[dict(index=0,account='aajayagh',timeout_s=7200,configs=[dict(id='J01')])])
        self.first=dict(account='aajayagh',timeout_s=7200,config_ids=['J01'],attempt=1,status='ERROR',
            end_utc='2026-11-15',failure_class='CODE',script_sha256='old',phase_a_contract=dict(job_index=0))
        self.retry=dict(self.first,attempt=2,status='PREPARED',phase_a_retry=dict(previous_job='old',
            previous_script_sha256='old',no_completed_audio=True))
    def test_charge_all_attempts_and_smoke(self):
        r=validate(self.plan,[('old',self.first),('new',self.retry)],
            [dict(timeout_s=900,phase_a_extra=dict(cap_quota_hours=.25))])
        self.assertAlmostEqual(r['total_cap_quota_hours'],8.15);self.assertEqual(r['current_jobs'],['new'])
    def test_duplicate_attempt_rejected(self):
        with self.assertRaises(AssertionError):validate(self.plan,[('old',self.first),('dup',self.first)],[])
    def test_nonterminal_rejected(self):
        row=dict(self.first,status='RUNNING')
        with self.assertRaises(AssertionError):validate(self.plan,[('old',row),('new',self.retry)],[])
    def test_partial_output_rejected(self):
        row=copy.deepcopy(self.retry);row['phase_a_retry']['no_completed_audio']=False
        with self.assertRaises(AssertionError):validate(self.plan,[('old',self.first),('new',row)],[])
    def test_project_cap_removed_accounting_retained(self):
        plan=dict(self.plan,pilot_charge_quota_hours=29)
        result=validate(plan,[('old',self.first),('new',self.retry)],[])
        self.assertEqual(result['total_cap_quota_hours'],33)
        self.assertIsNone(result['project_quota_cap'])
    def test_missing_allocation_rejected(self):
        with self.assertRaises(AssertionError):validate(self.plan,[],[])
    def test_changed_config_rejected(self):
        row=dict(self.first,config_ids=['O01'])
        with self.assertRaises(AssertionError):validate(self.plan,[('old',row)],[])
    def test_fourth_attempt_rejected(self):
        row=dict(self.retry,attempt=4)
        with self.assertRaises(AssertionError):validate(self.plan,[('old',self.first),('new',row)],[])


if __name__=='__main__':unittest.main()
