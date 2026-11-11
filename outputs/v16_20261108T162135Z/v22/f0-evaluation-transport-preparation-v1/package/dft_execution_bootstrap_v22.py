"""Pinned CPU synthetic DFT mount/render/score certification; no real data."""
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
    runtime_path = Path('offline-bootstrap/result.json')
    runtime = json.loads(runtime_path.read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    import torch
    torch.set_num_threads(2)
    output = Path('dft-execution-bootstrap')
    output.mkdir(exist_ok=False)
    sys.path[:0] = ['tests/v22', 'tests/v21']
    suite = unittest.TestLoader().loadTestsFromNames(spec['test_modules'])
    log = io.StringIO()
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    from sonic_panel.dft_f0_execution import render_main, score_main
    guards = []
    for entry in (render_main, score_main):
        try:
            entry({})
        except ValueError as exc:
            assert 'remains gated' in str(exc)
            guards.append(dict(entry=entry.__name__, status='REFUSED_BEFORE_MOUNTS_MODEL_METRICS'))
        else:
            raise AssertionError('Unbound DFT execution accepted')
    passed = tested.wasSuccessful() and tested.testsRun == spec['expected_tests']
    record = dict(status='PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS' if passed else 'FAIL_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS',
        tests=tested.testsRun, failures=len(tested.failures), errors=len(tested.errors),
        source_hashes=spec['source_hashes'], runtime=runtime['runtime'],
        runtime_receipt_sha256=hashlib.sha256(runtime_path.read_bytes()).hexdigest(),
        test_log_sha256=hashlib.sha256((output/'tests.log').read_bytes()).hexdigest(),
        target_account=spec['account'], scientific_metric_calls=0, real_audio_used=False,
        pretrained_models_loaded=False, training_gate_opened=False, new_gpu_hours=0,
        guards=guards, wall_seconds=time.monotonic()-started)
    with (output/'result.json').open('x') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
    print(json.dumps(dict(status=record['status'], tests=tested.testsRun)), flush=True)
    assert passed, 'Preserve synthetic runtime failure; no scientific gate opens'
