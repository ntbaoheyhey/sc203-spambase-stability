"""Remote-only MSR implementation and input-policy verification."""
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    start = time.monotonic()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
    from src.lanes.c4.eval.c1_runtime import materialize
    binding = json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text())
    materialize(binding, Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import torch
    torch.set_num_threads(2)
    out = Path('c4-msr-tests'); out.mkdir(exist_ok=False)
    log = io.StringIO()
    suite = unittest.defaultTestLoader.discover('tests/lanes/c4', pattern='test_msr.py')
    assert suite.countTestCases() == 5
    result = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    observations = getattr(sys.modules.get('test_msr'), 'MSRTests').observations
    receipt = dict(status='COMPLETE_C4_MSR_TESTS' if result.wasSuccessful() else 'FAIL_C4_MSR_TESTS',
        all_pass=result.wasSuccessful(),tests=result.testsRun,errors=len(result.errors),
        failures=len(result.failures),observations=observations,
        source_hashes=spec['source_hashes'],python=platform.python_version(),
        packages={n:importlib.metadata.version(n) for n in ['torch','torchaudio','numpy','scipy']},
        wall_s=time.monotonic()-start,gpu_h=0,
        scope='Synthetic metric/input-policy tests only; no cohort or model inference',
        fad_embedding_validation='NOT_VALIDATED',zimtohrli_validation='NOT_VALIDATED')
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert result.wasSuccessful(), 'MSR tests failed; retain receipt before any use'
