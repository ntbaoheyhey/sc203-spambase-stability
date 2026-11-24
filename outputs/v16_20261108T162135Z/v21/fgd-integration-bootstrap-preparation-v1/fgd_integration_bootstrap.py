"""Pinned-runtime synthetic F0 integration, with no scientific data or metrics."""
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import time
import unittest


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest, 'Synthetic integration source changed: '+path
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == spec['account']
    import torch
    torch.set_num_threads(2)
    output = Path('fgd-integration-bootstrap')
    output.mkdir(exist_ok=False)
    log = io.StringIO()
    suite = unittest.TestLoader().discover('tests/v21', pattern='test_fgd*.py')
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    passed = result.wasSuccessful() and result.testsRun == spec['expected_tests']
    common = dict(source_hashes=spec['source_hashes'], tests=result.testsRun,
        expected_tests=spec['expected_tests'], failures=len(result.failures), errors=len(result.errors),
        runtime=runtime['runtime'], runtime_receipt_sha256=sha('offline-bootstrap/result.json'),
        packages={name:importlib.metadata.version(name) for name in ('torch','diffusers','numpy','soundfile')},
        test_log_sha256=sha(output/'tests.log'), target_account=spec['account'],
        scientific_metric_calls=0, real_audio_used=False, pretrained_models_loaded=False,
        training_gate_opened=False, new_gpu_hours=0, synthetic_forward_and_backward=True,
        wall_seconds=time.monotonic()-started)
    for name, status in [('result','PASS_SYNTHETIC_F0_INTEGRATION_CONTRACTS'),
                         ('render-contract','PASS_SYNTHETIC_F0_RENDER_CONTRACTS'),
                         ('scoring-contract','PASS_SYNTHETIC_F0_SCORING_CONTRACTS')]:
        with (output/(name+'.json')).open('x') as stream:
            json.dump(dict(common,status=status if passed else 'FAIL_SYNTHETIC_F0_CONTRACTS'),stream,indent=2)
            stream.write('\n')
    print(json.dumps(dict(status='PASS' if passed else 'FAIL',tests=result.testsRun,
                         scientific_metric_calls=0,new_gpu_hours=0)),flush=True)
    assert passed, 'Preserve synthetic runtime failure; scientific gates remain closed'


if __name__ == '__main__':
    raise SystemExit('Use immutable bundled spec after verified offline bootstrap')
