"""Kaggle-only transport contracts and original dataset hash checks."""
import hashlib
import json
from pathlib import Path
import time
import unittest


def main(spec):
    started = time.monotonic()
    assert not Path('STOP').exists()
    for name, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name
    from sonic_panel.f0_gate_bound_mounts import OriginalGateMounts
    import offline_bootstrap_worker as bootstrap
    import train_ec_owner_v22 as owner
    mounts = OriginalGateMounts('/kaggle/input', spec['wheel_dataset'], spec['evidence_dataset'])
    print(json.dumps(dict(stage='BOUND_ORIGINAL_DATASETS', gate_calls=0)), flush=True)
    with mounts.installed(bootstrap, owner):
        bootstrap.main(spec['offline_bootstrap'])
    out = Path('f0-bound-mount-check')
    out.mkdir(exist_ok=False)
    stage = 'synthetic-contracts'
    try:
        with (out / 'tests.log').open('x') as stream:
            tested = unittest.TextTestRunner(stream=stream, verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromName('test_f0_gate_bound_mounts'))
        assert tested.wasSuccessful() and tested.testsRun == spec['expected_tests']
        stage = 'original-metadata-bytes'
        checked = []
        with mounts.installed(bootstrap, owner):
            for pin in spec['metadata_files']:
                tick = time.monotonic()
                path = owner.unique_pin('/kaggle/input', pin['name'], pin)
                checked.append(dict(name=pin['name'], sha256=pin['sha256'],
                                    bytes=path.stat().st_size, seconds=time.monotonic()-tick))
                print(json.dumps(dict(stage='VERIFIED_ORIGINAL_METADATA', name=pin['name'])), flush=True)
        result = dict(status='PASS_F0_BOUND_MOUNT_CONTRACTS_AND_ORIGINAL_BYTES',
            tests=tested.testsRun, failures=len(tested.failures), errors=len(tested.errors),
            source_hashes=spec['source_hashes'], original_files=checked,
            original_gate_bindings=spec['original_gate_bindings'],
            metadata_certificate=spec['metadata_certificate'],
            gate_calls=0, metric_calls=0, statistical_calls=0, model_calls=0,
            audio_bytes=0, gpu_hours=0, wall_seconds=time.monotonic()-started)
        (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
        print(json.dumps(dict(status=result['status'], tests=tested.testsRun)), flush=True)
    except BaseException as exc:
        (out/'failure.json').write_text(json.dumps(dict(stage=stage,
            error_type=type(exc).__name__, message=str(exc)[:1000],
            gate_calls=0, metric_calls=0, statistical_calls=0), indent=2)+'\n')
        raise
