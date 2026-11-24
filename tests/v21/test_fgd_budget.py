"""Synthetic accounting errors must not authorize an over-budget F0 session."""
import copy
import unittest

from sonic_panel.fgd_budget import validate_f0_budget, validate_f0_devices, training_step_fits


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.feasibility=dict(status='PASS',account='mnhcutephoomaique',t4_count=2,
            session_limit_seconds=4800,prior_f0_t4_seconds=600,other_f0_reserved_t4_seconds=4200,
            prior_f0_accounting_complete=True,available_t4_hours=10,required_t4_hours=4800*2/3600,
            setup_seconds_bound=600,finalization_seconds_bound=300,step_seconds_bound=60,
            projected_session_seconds=4560)
        self.execution=dict(total_t4_hour_cap=4,t4_count=2,remote_timeout_seconds=4800)
        self.training=dict(max_training_seconds=3600,max_steps=10000,checkpoint_seconds=1200)

    def run_plan(self):
        return validate_f0_budget(self.feasibility,self.execution,self.training)

    def test_two_allocated_gpus_count_even_when_only_one_used(self):
        result=self.run_plan()
        self.assertEqual(result['full_session_t4_seconds'],9600)
        self.assertEqual(result['maximum_total_f0_t4_hours'],4)
        self.assertFalse(result['quota_checked_here'])
        self.assertFalse(result['reservation_created'])

    def test_exact_cap_allowed_but_one_second_over_refused(self):
        self.run_plan()
        self.feasibility['prior_f0_t4_seconds']+=1
        with self.assertRaisesRegex(ValueError,'Cumulative allocated'):self.run_plan()

    def test_old_one_device_assumption_refused_on_two_devices(self):
        result=self.run_plan()
        self.assertEqual(validate_f0_devices(result,['Tesla T4','Tesla T4']),2)
        for names in [['Tesla T4'],['Tesla T4','P100'],['P100','P100']]:
            with self.assertRaisesRegex(ValueError,'Observed allocation'):validate_f0_devices(result,names)

    def test_real_quota_and_reservation_cover_whole_timeout(self):
        self.feasibility['available_t4_hours']=2.6
        with self.assertRaisesRegex(ValueError,'Real quota'):self.run_plan()
        self.setUp();self.feasibility['required_t4_hours']=1.3
        with self.assertRaisesRegex(ValueError,'understates'):self.run_plan()

    def test_unreconciled_prior_attempts_refuse(self):
        self.feasibility['prior_f0_accounting_complete']=False
        with self.assertRaisesRegex(ValueError,'Unreconciled'):self.run_plan()

    def test_setup_checkpoint_and_final_step_must_fit(self):
        self.training['max_training_seconds']=4000
        with self.assertRaisesRegex(ValueError,'do not fit'):self.run_plan()

    def test_nonfinite_negative_and_bool_budget_values_refuse(self):
        for value in [float('nan'),float('inf'),-1,True]:
            for field in ['available_t4_hours','prior_f0_t4_seconds','other_f0_reserved_t4_seconds']:
                with self.subTest(value=value,field=field):
                    self.setUp();self.feasibility[field]=value
                    with self.assertRaises(ValueError):self.run_plan()

    def test_remote_timeout_or_account_mismatch_refuses(self):
        self.execution['remote_timeout_seconds']=4801
        with self.assertRaisesRegex(ValueError,'hard timeout'):self.run_plan()
        self.setUp();self.feasibility['account']='foreign'
        with self.assertRaisesRegex(ValueError,'allowed-account'):self.run_plan()

    def test_training_stops_with_finalization_headroom(self):
        budget=self.run_plan()
        self.assertTrue(training_step_fits(budget,4440,3500))
        self.assertFalse(training_step_fits(budget,4441,3500))
        self.assertFalse(training_step_fits(budget,4000,3600))

    def test_single_device_plan_supported_if_actually_allocated(self):
        self.feasibility['t4_count']=self.execution['t4_count']=1
        result=self.run_plan()
        self.assertEqual(validate_f0_devices(result,['Tesla T4']),1)
        self.assertEqual(result['full_session_t4_seconds'],4800)


if __name__=='__main__':
    unittest.main(verbosity=2)
