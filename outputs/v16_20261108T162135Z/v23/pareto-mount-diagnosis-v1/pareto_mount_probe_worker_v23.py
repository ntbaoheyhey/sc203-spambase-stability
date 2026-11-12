"""One Kaggle standard-library mount diagnosis; no bootstrap or metric calls."""
import hashlib
import io
import json
from pathlib import Path
import time
import unittest


def main(spec):
    started = time.monotonic()
    out = Path('pareto-mount-probe')
    out.mkdir(exist_ok=False)
    assert not Path('STOP').exists()
    for name, wanted in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == wanted, name
    log = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName('test_pareto_mount_scope')
    tests = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (out / 'tests.log').write_text(log.getvalue())
    from sonic_panel.pareto_mount_scope import scoped_render_root
    observations = []
    for binding in spec['renders']:
        item = dict(binding, candidates=[])
        pattern = binding['report_directory'] + '/result.json'
        for candidate in Path('/kaggle/input').rglob(pattern):
            try:
                digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
                if digest == binding['sha256']:
                    item['candidates'].append(str(candidate))
            except OSError as exc:
                item.setdefault('read_errors', []).append(dict(path=str(candidate), error_type=type(exc).__name__, errno=exc.errno))
        try:
            root = scoped_render_root('/kaggle/input', binding['ref'], binding['report_directory'], binding['sha256'])
            item.update(status='VERIFIED_ORIGINAL_SCOPED_RENDER', root=str(root))
        except (OSError, ValueError) as exc:
            item.update(status='PRESERVED_MOUNT_FAILURE', error_type=type(exc).__name__, message=str(exc))
        observations.append(item)
    wheels = []
    for candidate in Path('/kaggle/input').rglob('offline-wheels.bin'):
        row = dict(path=str(candidate))
        try:
            row.update(bytes=candidate.stat().st_size, sha256=hashlib.sha256(candidate.read_bytes()).hexdigest())
            row['status'] = 'VERIFIED_PINNED_WHEELS' if (row['bytes'] == spec['wheels']['archive_size'] and row['sha256'] == spec['wheels']['archive_sha256']) else 'HASH_OR_SIZE_MISMATCH'
        except OSError as exc:
            row.update(status='PRESERVED_WHEEL_READ_FAILURE', error_type=type(exc).__name__, errno=exc.errno)
        wheels.append(row)
    passed = tests.wasSuccessful() and tests.testsRun == 5 and all(o['status'] == 'VERIFIED_ORIGINAL_SCOPED_RENDER' for o in observations) and len(wheels) == 1 and wheels[0]['status'] == 'VERIFIED_PINNED_WHEELS'
    result = dict(status='PASS_ORIGINAL_MOUNT_SCOPE' if passed else 'PRESERVED_MOUNT_DIAGNOSIS',
                  source_hashes=spec['source_hashes'], observations=observations, wheels=wheels,
                  tests=tests.testsRun, failures=len(tests.failures), errors=len(tests.errors),
                  bootstrap_calls=0, model_calls=0, metric_calls=0, audio_calls=0,
                  statistical_calls=0, gpu_hours=0, wall_seconds=time.monotonic()-started)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    assert passed, 'Preserve diagnosis before any recovery'
