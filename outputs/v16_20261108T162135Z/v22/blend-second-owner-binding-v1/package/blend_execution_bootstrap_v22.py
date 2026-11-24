"""Pinned CPU synthetic blend certification; no real audio or metrics."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import unittest


def main(spec):
    started = time.monotonic()
    for path, wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == wanted
    runtime_path = Path('offline-bootstrap/result.json')
    runtime = json.loads(runtime_path.read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account'] == spec['account']
    output = Path('blend-execution-bootstrap'); output.mkdir(exist_ok=False)
    sys.path.insert(0, 'tests/v22')
    suite = unittest.TestLoader().loadTestsFromNames(spec['test_modules'])
    log = io.StringIO()
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    from sonic_panel.blend_frontier_execution import main as execute
    try:
        execute({})
    except ValueError as exc:
        assert 'bindings missing' in str(exc)
    else:
        raise AssertionError('Unbound scientific execution accepted')
    passed = tested.wasSuccessful() and tested.testsRun == spec['expected_tests']
    record = dict(status='PASS_SYNTHETIC_BLEND_EXECUTION_CONTRACTS' if passed else 'FAIL_SYNTHETIC_BLEND_EXECUTION_CONTRACTS',
        tests=tested.testsRun, failures=len(tested.failures), errors=len(tested.errors),
        source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
        runtime_receipt_sha256=hashlib.sha256(runtime_path.read_bytes()).hexdigest(),
        test_log_sha256=hashlib.sha256((output/'tests.log').read_bytes()).hexdigest(),
        target_account=spec['account'], scientific_metric_calls=0, real_audio_used=False,
        pretrained_models_loaded=False, training_gate_opened=False, new_gpu_hours=0,
        guard='REFUSED_BEFORE_MOUNTS_MODEL_METRICS', wall_seconds=time.monotonic()-started)
    with (output/'result.json').open('x') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
    print(json.dumps(dict(status=record['status'], tests=tested.testsRun)), flush=True)
    assert passed, 'Preserve synthetic runtime failure; no scientific result exists'

