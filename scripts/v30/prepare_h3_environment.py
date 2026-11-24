"""Prepare a single CPU build for the two new source dependencies."""
import json
from pathlib import Path
from package_h3 import package


def main():
    assets = Path('outputs/v30/provenance/h3_environment_assets.json')
    paths = [Path('scripts/v30/h3_environment_worker.py'), Path('scripts/v30/package_h3.py')]
    files = {p.name:p.read_text() for p in paths}
    package('v30-h3-environment-r1', 'environment', 'resemble', files,
        dict(source_ids=[], assets=json.loads(assets.read_text())),
        [assets, *paths, Path('scripts/v30/prepare_h3_environment.py')], [],
        'h3-environment', 'h3_environment_worker', internet=True)


if __name__ == '__main__': main()
