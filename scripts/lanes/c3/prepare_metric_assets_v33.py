"""Build a private cache from exactly the public model revisions pinned by C1."""
import base64
import hashlib
import json
from pathlib import Path
import zlib
from package_v33 import package


def main():
    source = Path('src/lanes/c3/eval/c1_sources.json')
    pins_path = Path('src/lanes/c3/eval/c1_metric_pins.json')
    bundle = json.loads(source.read_text())
    files = json.loads(zlib.decompress(base64.b64decode(bundle['payload'])))
    pins = json.loads(pins_path.read_text())
    raw = files['metric-cache-manifest.json']
    assert hashlib.sha256(raw.encode()).hexdigest() == pins['metric_cache_manifest_sha256']
    original = {pin['sha256']: pin for pin in pins['metric_pins']}
    downloads = []
    for row in json.loads(raw)['files']:
        pin = original[row['sha256']]
        url = 'https://huggingface.co/' + pin['repo'] + '/resolve/' + pin['revision'] + '/' + pin['filename']
        downloads.append(dict(row, url=url))
    worker = Path('src/lanes/c3/stage_metric_assets_v33.py')
    spec = dict(files=downloads, cache_manifest_raw=raw,
                cache_manifest_sha256=pins['metric_cache_manifest_sha256'])
    folder = package('c3-v33-metric-assets-r1', 'vanthinhh', {str(worker): worker.read_text()}, spec,
        [str(source), str(pins_path), 'scripts/lanes/c3/prepare_metric_assets_v33.py',
         'scripts/lanes/c3/package_v33.py'], task='D.3', result_root='c3-v33-metric-assets',
        entrypoint='src.lanes.c3.stage_metric_assets_v33', internet=True)
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] += ['c3-v33-metric-assets/metric-cache-manifest.json']
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
