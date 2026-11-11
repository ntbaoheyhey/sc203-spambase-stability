"""Verify newly prepared train-cache contracts using synthetic data only."""
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import sys
import time
import unittest

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main(spec):
    start = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest, 'Synthetic source hash changed'
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    sys.path.insert(0, 'tests/v21')
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name)
        for name in spec['test_modules'])
    stream = io.StringIO()
    tested = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    output = Path('fgd-train-cache-bootstrap')
    output.mkdir(exist_ok=False)
    (output/'tests.log').write_text(stream.getvalue())
    passed = tested.wasSuccessful() and tested.testsRun == spec['expected_tests']
    record = dict(status='PASS_SYNTHETIC_TRAIN_CACHE_CONTRACTS' if passed else 'FAIL_SYNTHETIC_TRAIN_CACHE_CONTRACTS',
        tests=tested.testsRun, failures=len(tested.failures), errors=len(tested.errors),
        source_hashes=spec['source_hashes'], target_account=spec['account'],
        test_log_sha256=sha(output/'tests.log'), runtime_receipt_sha256=sha('offline-bootstrap/result.json'),
        runtime=runtime['runtime'], packages={name:importlib.metadata.version(name)
            for name in ['numpy', 'soundfile', 'pyarrow']}, wall_seconds=time.monotonic()-start,
        real_audio_used=False, pretrained_models_loaded=False, scientific_metric_calls=0,
        new_gpu_hours=0, training_gate_opened=False)
    with (output/'result.json').open('x') as dest:
        json.dump(record, dest, indent=2)
        dest.write('\n')
    print(json.dumps(dict(status=record['status'], tests=tested.testsRun)), flush=True)
    assert passed, 'Preserve failed synthetic evidence; no scientific gate opens'
