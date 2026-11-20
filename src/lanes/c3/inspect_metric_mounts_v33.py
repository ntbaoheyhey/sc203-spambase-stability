"""Inspect the actual metric-checkpoint mount layout on Kaggle without models."""
import hashlib
import json
import os
from pathlib import Path


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    inputs = Path('/') / 'kaggle/input'
    assert inputs.is_dir(), 'Mount diagnostics execute only on Kaggle'
    output = Path('c3-v33-mount-audit'); output.mkdir(exist_ok=False)
    names = {pin['name'] for pin in spec['assets']}
    found = {name: [] for name in names}
    visited = set()
    for root, directories, files in os.walk(inputs, followlinks=True):
        resolved = str(Path(root).resolve())
        if resolved in visited:
            directories[:] = []
            continue
        visited.add(resolved)
        for name in names.intersection(files):
            path = Path(root) / name
            found[name].append(path)
    rows = []
    for pin in spec['assets']:
        normal = list(inputs.rglob(pin['name']))
        candidates = sorted(set(normal + found[pin['name']]))
        rows.append(dict(pin=pin, rglob_count=len(normal), walk_followlinks_count=len(found[pin['name']]),
                         candidates=[dict(path=str(p.relative_to(inputs)), resolved=str(p.resolve()),
                                          bytes=p.stat().st_size, sha256=sha(p), is_symlink=p.is_symlink())
                                     for p in candidates]))
    result = dict(status='COMPLETE', campaign='v33', task='D.3', rows=rows,
                  top_level=[dict(name=p.name, is_dir=p.is_dir(), is_symlink=p.is_symlink()) for p in inputs.iterdir()],
                  source_hashes=spec['source_hashes'], model_calls=0, metric_calls=0, audio_reads=0)
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
