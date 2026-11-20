"""Package licensed EXT clean/reference staging without training or scoring."""
import json
from pathlib import Path
from package_v33 import package


def main():
    metadata = Path('outputs/lanes/c3/provenance/ext_sources_v33.json')
    source = next(r for r in json.loads(metadata.read_text())['records'] if r['record'] == '3338373')
    assert source['license']['id'] == 'other-nc'
    file = source['files'][0]
    assert file['key'] == 'musdb18hq.zip' and file['checksum'] == 'md5:12d4f2ecd55245a4688754dd76363103'
    worker = Path('src/lanes/c3/stage_ext_v33.py')
    spec = dict(split='EXT', usage='evaluation_only_after_system_freeze', seed=20261120,
                dataset=dict(name='MUSDB18-HQ', doi=source['doi'], version='1.0.0', original_subset='train'),
                license=dict(id='other-nc', source=source['url'],
                             scope='Educational noncommercial research only; retain original track attribution; private storage',
                             public_audio_redistribution_authorized=False),
                archive=dict(url=file['links']['self'], bytes=file['size'], md5=file['checksum'].split(':')[1]))
    folder = package('c3-v33-ext-clean-r1', 'vanthinhh', {str(worker): worker.read_text()}, spec,
                     [str(metadata), 'docs/lanes/c3/EXT_LICENSE_v33.md', 'scripts/lanes/c3/prepare_ext_v33.py',
                      'scripts/lanes/c3/package_v33.py'], task='D.6', entrypoint='src.lanes.c3.stage_ext_v33',
                     result_root='c3-v33-ext-clean', internet=True)
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    # The normal root and metadata-only collector guards still apply.
    manifest.pop('collect_paths')
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
