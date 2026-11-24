"""Execute the authority tests on Kaggle; emit a small receipt only."""
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir(), 'Runtime tests run on Kaggle only'
    started=time.monotonic()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    sys.path.insert(0,str(Path.cwd()/'scripts/lanes/c4'))
    out=Path('c4-guards');out.mkdir(exist_ok=False)
    log=io.StringIO()
    suite=unittest.defaultTestLoader.discover('tests/lanes/c4',pattern='test_*guard*.py')
    assert suite.countTestCases() == 19, 'All nineteen authority tests must be discovered'
    result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    (out/'tests.log').write_text(log.getvalue())
    receipt=dict(status='COMPLETE_C4_GUARDS' if result.wasSuccessful() else 'FAIL_C4_GUARDS',
        all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),
        errors=len(result.errors),source_hashes=spec['source_hashes'],python=platform.python_version(),
        wall_s=time.monotonic()-started,gpu_h=0,scientific_compute=False,
        credential_access=False,kaggle_mutations_in_tests=False)
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert result.wasSuccessful(), 'C4 authority tests failed; inspect tests.log'
