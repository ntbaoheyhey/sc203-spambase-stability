"""Pinned CPU synthetic control-arm contracts; no scientific data or metrics."""
import hashlib
import io
import json
from pathlib import Path
import time
import unittest


def main(spec):
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    import torch
    torch.set_num_threads(2)
    output = Path('dft-bootstrap')
    output.mkdir(exist_ok=False)
    log = io.StringIO()
    suite = unittest.TestLoader().discover('tests/v22', pattern='test_dft.py')
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed = result.wasSuccessful() and result.testsRun == spec['expected_tests']
    record = dict(status='PASS_SYNTHETIC_DFT_CONTRACTS' if passed else 'FAIL_SYNTHETIC_DFT_CONTRACTS',
        tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
        source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
        runtime_receipt_sha256=hashlib.sha256(Path('offline-bootstrap/result.json').read_bytes()).hexdigest(),
        test_log_sha256=hashlib.sha256((output/'tests.log').read_bytes()).hexdigest(),
        target_account=spec['account'], scientific_metric_calls=0, real_audio_used=False,
        pretrained_models_loaded=False, training_gate_opened=False, new_gpu_hours=0,
        synthetic_forward_and_backward=True, wall_seconds=time.monotonic()-started)
    with (output/'result.json').open('x') as stream:
        json.dump(record, stream, indent=2)
    print(json.dumps(dict(status=record['status'], tests=result.testsRun, scientific_metric_calls=0)), flush=True)
    assert passed, 'Preserve synthetic runtime failure; scientific gates remain closed'
