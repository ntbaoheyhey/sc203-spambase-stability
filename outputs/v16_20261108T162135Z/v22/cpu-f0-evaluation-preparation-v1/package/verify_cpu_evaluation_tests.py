import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.v21.test_fgd_f0_assets', 'tests.v21.test_fgd_f0_render', 'tests.v21.test_fgd_f0_scoring', 'tests.v21.test_fgd_f0_bindings', 'tests.v22.test_dft_f0_execution', 'tests.v22.test_dft_f0', 'tests.v22.test_paired_decoder_training', 'test_f0_eval_transport_v22', 'test_cpu_f0_evaluation_v22.CPUFinalEvaluationTests'])
result=unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful() and result.testsRun==106
from sonic_panel.f0_plan_validation import validate_evaluation_training_plans
plans=json.loads(Path(sys.argv[1]).read_text())
budgets=validate_evaluation_training_plans(plans)
assert all(b["full_session_t4_seconds"]==0 for b in budgets.values())
print("ORIGINAL_COMMITTED_CPU_PLANS_PASS")
