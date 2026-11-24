"""Stage original public, hash-pinned metric checkpoints on Kaggle only."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'No checkpoint downloads on Mac'
    import requests
    started = time.monotonic()
    out = Path('c3-v33-metric-assets'); out.mkdir(exist_ok=False)
    manifest = spec['cache_manifest_raw']
    assert hashlib.sha256(manifest.encode()).hexdigest() == spec['cache_manifest_sha256']
    (out / 'metric-cache-manifest.json').write_text(manifest)
    results, failures, attempts = [], [], []
    for pin in spec['files']:
        assert Path(pin['name']).name == pin['name']
        assert pin['url'].startswith('https://huggingface.co/')
        success = False
        for attempt in range(1, 4):
            partial = out / (pin['name'] + '.attempt-' + str(attempt) + '.partial')
            size = 0; digest = hashlib.sha256()
            try:
                with requests.get(pin['url'], stream=True, timeout=(30, 120)) as response:
                    response.raise_for_status()
                    with partial.open('xb') as stream:
                        for block in response.iter_content(8 * 1024 * 1024):
                            size += len(block)
                            assert size <= pin['bytes'], 'Public asset larger than immutable pin'
                            digest.update(block); stream.write(block)
                assert size == pin['bytes'] and digest.hexdigest() == pin['sha256']
                target = out / pin['name']; partial.rename(target)
                assert sha(target) == pin['sha256']
                results.append(dict(name=pin['name'], bytes=size, sha256=pin['sha256'],
                                    source_url=pin['url'], attempt=attempt))
                success = True
                break
            except Exception as error:
                attempts.append(dict(name=pin['name'], attempt=attempt, bytes=size,
                                     partial_sha256=digest.hexdigest(), error_type=type(error).__name__,
                                     http_status=getattr(getattr(error, 'response', None), 'status_code', None)))
                if attempt < 3:
                    time.sleep(5 * attempt)
        if not success:
            failures.append(pin['name'])
        print(json.dumps(dict(event='METRIC_ASSET', name=pin['name'], verified=success)), flush=True)
    result = dict(status='COMPLETE' if not failures else 'PARTIAL_CHECKPOINT',
                  campaign='v33', task='D.3', files=results, failures=failures, attempts=attempts,
                  cache_manifest_sha256=spec['cache_manifest_sha256'], source_hashes=spec['source_hashes'],
                  model_calls=0, metric_calls=0, audio_downloads=0, weights_modified=False,
                  source='Original public repository revisions; no access to the blocked private dataset',
                  wall_s=time.monotonic() - started)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
