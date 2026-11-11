"""Pinned synthetic paired training and DFT evaluation checks, no real data."""
import hashlib
import io
import json
from pathlib import Path
import sys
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
    output = Path('paired-f0-bootstrap')
    output.mkdir(exist_ok=False)
    sys.path[:0] = ['tests/v22', 'tests/v21']
    suite = unittest.TestLoader().loadTestsFromNames(
        ['test_paired_decoder_training', 'test_dft_f0'])
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    from paired_oracle_worker_v22 import main as worker
    guards = []
    for arm in ('FGD', 'DFT'):
        try:
            worker({'arm': arm})
        except RuntimeError as exc:
            assert str(exc).startswith('F0 remains gated:')
            guards.append({'arm': arm, 'status': 'REFUSED_BEFORE_MODEL_OR_GPU'})
        else:
            raise AssertionError('Missing prerequisite was accepted')
    passed = result.wasSuccessful() and result.testsRun == spec['expected_tests']
    record = dict(status='PASS_SYNTHETIC_PAIRED_F0_CONTRACTS' if passed else 'FAIL_SYNTHETIC_PAIRED_F0_CONTRACTS',
        tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
        source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
        runtime_receipt_sha256=hashlib.sha256(Path('offline-bootstrap/result.json').read_bytes()).hexdigest(),
        test_log_sha256=hashlib.sha256((output/'tests.log').read_bytes()).hexdigest(),
        target_account=spec['account'], scientific_metric_calls=0, real_audio_used=False,
        pretrained_models_loaded=False, training_gate_opened=False, new_gpu_hours=0,
        synthetic_forward_and_backward=True, guards=guards, wall_seconds=time.monotonic()-started)
    with (output/'result.json').open('x') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
    print(json.dumps(dict(status=record['status'], tests=result.testsRun)), flush=True)
    assert passed, 'Preserve synthetic runtime failure; scientific gates remain closed'
