"""Seed the unchanged metric runtime from exact private mounted model bytes."""
import hashlib
import json
from pathlib import Path
import shutil


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def stage(spec, manifest, inputs=Path('/kaggle/input'), target=Path('/kaggle/temp/v20-metric-models')):
    pins = {p['sha256'] for p in spec['metric_pins']}
    files = manifest['files']
    assert len(files) == len(pins) and {p['sha256'] for p in files} == pins
    checked = []
    for pin in files:
        assert Path(pin['name']).name == pin['name']
        candidates = list(inputs.rglob(pin['name']))
        assert len(candidates) == 1, 'Exactly one original private model mount required'
        source = candidates[0]
        assert source.stat().st_size == pin['bytes'] and digest(source) == pin['sha256']
        checked.append((source, pin))
    target.mkdir(parents=True, exist_ok=True)
    result = []
    for source, pin in checked:
        dest = target/pin['sha256']
        reused = dest.exists()
        if not reused:
            with source.open('rb') as reader, dest.open('xb') as writer:
                shutil.copyfileobj(reader, writer, length=8*1024*1024)
        assert dest.stat().st_size == pin['bytes'] and digest(dest) == pin['sha256']
        result.append(dict(name=pin['name'],sha256=pin['sha256'],bytes=pin['bytes'],reused=reused))
    return dict(status='VERIFIED_PRIVATE_METRIC_CACHE',files=result,downloads=0,metric_calls=0,
                metric_runtime_unchanged=True)


def main(spec):
    path = Path('metric-cache-manifest.json')
    assert digest(path) == spec['metric_cache_manifest_sha256']
    result = stage(spec, json.loads(path.read_text()))
    with Path('metric-cache-mount-verification.json').open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    raise SystemExit('Call main only from the immutable scoring bundle')
