"""Hash and mount checks only, on Kaggle CPU; no model or audio decoding."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    root = Path('/') / 'kaggle/input'
    assert root.is_dir()
    started = time.monotonic()
    rows = []
    for pin in spec['assets']:
        candidates = [path for path in root.rglob(pin['path']) if path.is_file()]
        matching = [path for path in candidates if sha(path) == pin['sha256']]
        passed = len(matching) == 1 and (not pin.get('unique_path') or len(candidates) == 1)
        rows.append(dict(pin=pin, matching_paths=[str(path.relative_to(root)) for path in matching],
                         candidate_count=len(candidates), status='PASS' if passed else 'FAIL'))
    out = Path('c3-v33-full-runtime-audit'); out.mkdir(exist_ok=False)
    result = dict(status='PASS' if all(row['status'] == 'PASS' for row in rows) else 'MOUNT_FAILURE',
                  rows=rows, source_hashes=spec['source_hashes'], request_sha256=spec['request_sha256'],
                  kernel_sources=spec['mount_kernel_sources'], dataset_sources=spec['mount_dataset_sources'],
                  model_calls=0, metric_calls=0, audio_decodes=0, gpu_calls=0,
                  wall_s=time.monotonic() - started, numerical_runtime_validated=False,
                  scope='Exact mounted file hashes and uniqueness; model/runtime execution remains separate')
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], assets=len(rows))), flush=True)
