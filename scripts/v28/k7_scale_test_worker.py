"""Run only the new K7 scale contracts, without project data or model weights."""
from pathlib import Path
import json
import time
import unittest


def main(spec):
    assert Path('/kaggle/input').exists()
    from threadpoolctl import threadpool_limits
    out = Path('k7-scale-tests'); out.mkdir(); begin = time.perf_counter()
    with threadpool_limits(limits=2), (out/'tests.log').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromName('test_k7_scale_contract'))
    row = dict(status='COMPLETE_K7_SCALE_STAT_FIXTURES', tests=result.testsRun,
        all_pass=result.wasSuccessful(), failures=len(result.failures), errors=len(result.errors),
        project_audio_accessed=False, model_weights_loaded=False, wall_s=time.perf_counter()-begin, gpu_h=0)
    (out/'result.json').write_text(json.dumps(row, indent=2)+'\n')
    assert result.wasSuccessful() and result.testsRun == 13
