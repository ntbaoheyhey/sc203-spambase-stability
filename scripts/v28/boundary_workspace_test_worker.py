"""Synthetic file-lifecycle checks on Kaggle, without project metric calls."""
from pathlib import Path
import json
import time
import unittest


def main(spec):
    assert Path('/kaggle/input').exists()
    begin = time.perf_counter(); out = Path('boundary-workspace-tests'); out.mkdir()
    with (out/'tests.log').open('w') as stream:
        r = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromName('test_boundary_workspace'))
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_BOUNDARY_WORKSPACE_TESTS',
        all_pass=r.wasSuccessful(), tests=r.testsRun, failures=len(r.failures), errors=len(r.errors),
        wall_s=time.perf_counter()-begin, gpu_h=0, project_audio_accessed=False, model_weights_loaded=False), indent=2)+'\n')
    assert r.wasSuccessful() and r.testsRun == 3
