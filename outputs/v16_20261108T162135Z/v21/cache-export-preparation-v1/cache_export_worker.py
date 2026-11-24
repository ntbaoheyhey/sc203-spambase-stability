"""Copy only the three pinned private cache files into a private kernel output."""
import hashlib
import json
from pathlib import Path
import shutil


def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            value.update(block)
    return value.hexdigest()


def export(spec, inputs=Path('/kaggle/input'), output=Path('sc203-private-cache')):
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    if output.exists():
        raise ValueError('Preserve existing export evidence')
    pins = spec['files']
    if len({pin['name'] for pin in pins}) != len(pins):
        raise ValueError('Duplicate expected cache name')
    checked = []
    for pin in pins:
        if Path(pin['name']).name != pin['name']:
            raise ValueError('Unsafe cache filename')
        candidates = list(inputs.rglob(pin['name']))
        if len(candidates) != 1:
            raise ValueError('Exactly one original private mount required')
        source = candidates[0]
        if source.stat().st_size != pin['bytes'] or digest(source) != pin['sha256']:
            raise ValueError('Mounted cache differs from original pinned bytes')
        checked.append((source, pin))
    total = sum(pin['bytes'] for pin in pins)
    if shutil.disk_usage(output.parent).free < total + 1_000_000_000:
        raise ValueError('Insufficient remote output storage')
    output.mkdir()
    for source, pin in checked:
        target = output/pin['name']
        with source.open('rb') as reader, target.open('xb') as writer:
            shutil.copyfileobj(reader, writer, length=8*1024*1024)
        if target.stat().st_size != pin['bytes'] or digest(target) != pin['sha256']:
            raise ValueError('Exported cache bytes changed; preserve evidence')
    result = dict(status='VERIFIED_PRIVATE_CACHE_EXPORT', files=pins, total_bytes=total,
        metric_calls=0, model_calls=0, audio_files=0, gpu_hours=0, downloads=0,
        source_manifests=spec['source_manifests'], scientific_runtime_changed=False)
    with (output/'result.json').open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    return result


def main(spec):
    result = export(spec)
    print(json.dumps({key:result[key] for key in ('status','total_bytes','metric_calls','gpu_hours')}), flush=True)
