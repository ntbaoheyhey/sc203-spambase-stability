"""Prepare a new v33 readiness check; historical PREPARED jobs stay parked."""
import base64
import json
from pathlib import Path
import zlib
from package_v33 import package


def main():
    pins_path = Path('src/lanes/c3/latent/c1_metric_pins.json')
    source_path = Path('src/lanes/c3/latent/c1_sources.json')
    pins = json.loads(pins_path.read_text())['offline_bootstrap']
    bundle = json.loads(source_path.read_text())
    files = json.loads(zlib.decompress(base64.b64decode(bundle['payload'])))
    wheels = json.loads(files['wheels-expected.json'])['files']
    paths = [Path('src/lanes/c3/bootstrap_v33.py'), Path('src/lanes/c3/verify_bootstrap_archive.py')]
    spec = dict(archive_sha256=pins['archive_sha256'], archive_size=pins['archive_size'], wheels=wheels,
                purpose='C3 v33 leased GPU readiness; no scientific computation')
    package('c3-v33-bootstrap-cement-r1', 'cementtttt', {str(path): path.read_text() for path in paths},
            spec, [str(pins_path), str(source_path), 'scripts/lanes/c3/prepare_bootstrap_v33.py',
                   'scripts/lanes/c3/package_v33.py'], entrypoint='src.lanes.c3.bootstrap_v33',
            result_root='c3-v33-bootstrap', gpu=True, bootstrap=True,
            datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__':
    main()
