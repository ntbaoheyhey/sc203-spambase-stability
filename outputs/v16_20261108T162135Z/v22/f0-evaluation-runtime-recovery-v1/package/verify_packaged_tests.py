import importlib,sys,unittest
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),sys.argv[1]]
names=['tests.v21.test_fgd_f0_assets', 'tests.v21.test_fgd_f0_render', 'tests.v21.test_fgd_f0_scoring', 'tests.v21.test_fgd_f0_bindings', 'tests.v22.test_dft_f0_execution', 'tests.v22.test_dft_f0', 'tests.v22.test_paired_decoder_training', 'test_f0_eval_transport_v22']
for name in names:
 module=importlib.import_module(name)
 assert Path(module.__file__).resolve()==(Path.cwd()/(name.replace(".","/")+".py")).resolve()
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in names)
result=unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful() and result.testsRun==98
