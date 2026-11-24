"""Kaggle-only probe with explicit original mounts and progress receipts."""
import hashlib
import json
from pathlib import Path
import time


def main(spec):
    started = time.monotonic()
    out = Path('pareto-mount-probe')
    out.mkdir(exist_ok=False)
    assert not Path('STOP').exists()
    for name, digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name
    proof = spec['prior_tests']
    assert hashlib.sha256(Path(proof['path']).read_bytes()).hexdigest() == proof['sha256']
    text = Path(proof['path']).read_text()
    assert 'Ran 5 tests' in text and '\nOK\n' in text
    (out / 'tests.log').write_text(text)
    from sonic_panel.pareto_mount_scope import scoped_render_root
    observations = []
    for i, binding in enumerate(spec['renders']):
        print(json.dumps(dict(phase='CHECK_ORIGINAL_RENDER', owner=binding['ref'])), flush=True)
        item = dict(binding)
        try:
            root = scoped_render_root('/kaggle/input', binding['ref'], binding['report_directory'], binding['sha256'])
            item.update(status='VERIFIED_ORIGINAL_SCOPED_RENDER', root=str(root))
        except (OSError, ValueError) as exc:
            item.update(status='PRESERVED_MOUNT_FAILURE', error_type=type(exc).__name__, message=str(exc))
        observations.append(item)
        (out / ('render-' + str(i) + '.json')).write_text(json.dumps(item, indent=2) + '\n')
        print(json.dumps(item), flush=True)
    wheels = []
    # The two documented Kaggle mount layouts are checked by exact path.
    # No notebook subtree or unrelated dataset is traversed.
    owner, slug = spec['wheel_dataset'].split('/')
    candidates = [Path('/kaggle/input/datasets') / owner / slug / 'offline-wheels.bin',
                  Path('/kaggle/input') / slug / 'offline-wheels.bin']
    candidates = [p for p in candidates if p.is_file() and not p.is_symlink()]
    for candidate in candidates:
        print(json.dumps(dict(phase='CHECK_PINNED_WHEELS', path=str(candidate))), flush=True)
        row = dict(path=str(candidate))
        try:
            digest = hashlib.sha256()
            with candidate.open('rb') as stream:
                for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
                    digest.update(block)
            row.update(bytes=candidate.stat().st_size, sha256=digest.hexdigest())
            row['status'] = 'VERIFIED_PINNED_WHEELS' if (row['bytes'] == spec['wheels']['archive_size'] and row['sha256'] == spec['wheels']['archive_sha256']) else 'HASH_OR_SIZE_MISMATCH'
        except OSError as exc:
            row.update(status='PRESERVED_WHEEL_READ_FAILURE', error_type=type(exc).__name__, errno=exc.errno)
        wheels.append(row)
    passed = all(o['status'] == 'VERIFIED_ORIGINAL_SCOPED_RENDER' for o in observations) and len(wheels) == 1 and wheels[0]['status'] == 'VERIFIED_PINNED_WHEELS'
    result = dict(status='PASS_ORIGINAL_MOUNT_SCOPE' if passed else 'PRESERVED_MOUNT_DIAGNOSIS',
                  source_hashes=spec['source_hashes'], observations=observations, wheels=wheels,
                  tests=5, failures=0, errors=0, tests_reused=proof, new_test_calls=0,
                  bootstrap_calls=0, model_calls=0, metric_calls=0, audio_calls=0,
                  statistical_calls=0, gpu_hours=0, wall_seconds=time.monotonic()-started)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    assert passed, 'Preserve original mount diagnosis before scoring recovery'
