"""Package licensed phone IR staging without model calls or local arrays."""
import argparse
import json
from pathlib import Path
from package_v33 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='c3-v33-ext-mic-ir-r1')
    parser.add_argument('--account', default='cementtttt')
    args = parser.parse_args()
    root = Path('outputs/lanes/c3/provenance')
    mappings = root / 'ext_asset_names_from_train_v33.json'
    catalog_path = root / 'poliphone_archive_catalog_v33.json'
    license_path = root / 'poliphone_license_v33.json'
    mapping = json.loads(mappings.read_text())['mapping']['mic']
    catalog = json.loads(catalog_path.read_text())
    members = {Path(item['name']).stem: item for item in catalog['matches']}
    license_ = json.loads(license_path.read_text())
    assert license_['license']['id'] == 'cc-by-4.0'
    assert {int(k) for k in mapping} == set(range(20)) and all(len(v) == 1 for v in mapping.values())
    assert {v[0] for v in mapping.values()} == set(members)
    archive = license_['files'][0]
    spec = dict(usage='EXT_evaluation_only',
        license=dict(id='cc-by-4.0', record_api=license_['url'], doi=license_['doi'],
                     attribution='Salvi et al., POLIPHONE, IEEE Access 2025, DOI 10.1109/ACCESS.2025.3545152'),
        archive=dict(url=archive['links']['self'], bytes=archive['size'],
                     published_md5=archive['checksum'].split(':')[1], catalog_file_count=catalog['file_count']),
        assets=[dict(index=i, name=mapping[str(i)][0], member=members[mapping[str(i)][0]]) for i in range(20)])
    worker = Path('src/lanes/c3/stage_poliphone_v33.py')
    folder = package(args.name, args.account, {str(worker): worker.read_text()}, spec,
        [str(mappings), str(catalog_path), str(license_path), 'docs/lanes/c3/EXT_LICENSE_v33.md',
         'scripts/lanes/c3/prepare_poliphone_v33.py', 'scripts/lanes/c3/package_v33.py'],
        entrypoint='src.lanes.c3.stage_poliphone_v33', task='D.6',
        result_root='c3-v33-ext-mic-ir', internet=True)
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] += ['c3-v33-ext-mic-ir/items/' + a['name'] + '/record.json' for a in spec['assets']]
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
