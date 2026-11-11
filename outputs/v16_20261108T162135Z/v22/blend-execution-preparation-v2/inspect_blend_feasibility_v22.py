"""Read original CPU timings and exact seal sizes, with zero metric calls."""
import json
from pathlib import Path
import sys
import zlib

sys.path[:0] = ['src', 'scripts/v20']
from sonic_panel.fgd_contracts import sha256_file
from sonic_panel.fgd_f0_bindings import verify_baseline_owner
from sonic_panel.blend_frontier_execution import verify_metric_values

base = Path('outputs/v16_20261108T162135Z/v20b')
owners = []
global_files = {}
timings = {'cheap': [], 'pq': [], 'visqol': []}
validation_failures = []
for folder in sorted(base.glob('baseline-score-dev*')):
    root = folder/'collected'
    result = root/'fgd-baseline-scored/result.json'
    if not result.exists():
        continue
    paths = dict(collection=folder/'metadata-collection.json', result=result,
        run_lock=result.with_name('run-lock.json'), metric_audit=result.with_name('metric-audit.json'))
    owner = {key: dict(path=str(path), sha256=sha256_file(path)) for key, path in paths.items()}
    data, lock, requests = verify_baseline_owner(owner)
    for row in data['rows']:
        for branch in ('input', 'sonicmaster', 'M1', 'B1-0'):
            try:
                verify_metric_values(root, row, branch, lock['metric_binding'], lock['visqol'])
            except ValueError as exc:
                validation_failures.append(dict(result=str(result), sample=row['sample_id'],
                    branch=branch, error=str(exc), kl_x1000=row['scores'][branch]['kl_x1000']))
    for pin in json.loads(paths['collection'].read_text())['files']:
        path = Path(pin['path'])
        relative = path.relative_to(root)
        if relative.parts[0] not in ('metrics', 'visqol-metrics'):
            continue
        body = path.read_text()
        key = str(relative)
        if key in global_files:
            assert global_files[key] == body
        else:
            global_files[key] = body
        if path.name == 'result.json':
            record = json.loads(body)
            kind = record['request'].get('kind', 'visqol')
            if kind in timings and 'seconds' in record:
                timings[kind].append(record['seconds'])
    owners.append(dict(folder=str(folder), sources=data['sources'], samples=data['samples'],
        wall_s=data['wall_s'], owner=owner))
payload = json.dumps(global_files).encode()
print(json.dumps(dict(owners=owners, endpoint_values_verified=not validation_failures,
    validation_failures=validation_failures,
    timing_counts={k:len(v) for k,v in timings.items()},
    timing_max_seconds={k:max(v) if v else None for k,v in timings.items()},
    original_cache_files=len(global_files), raw_bytes=len(payload),
    compressed_bytes=len(zlib.compress(payload)), metric_calls=0), indent=2))
