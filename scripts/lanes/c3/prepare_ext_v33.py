"""Package licensed EXT clean/reference staging without training or scoring."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--name', default='c3-v33-ext-clean-r1')
    parser.add_argument('--resume-job'); args = parser.parse_args()
    metadata = Path('outputs/lanes/c3/provenance/ext_sources_v33.json')
    source = next(r for r in json.loads(metadata.read_text())['records'] if r['record'] == '3338373')
    assert source['license']['id'] == 'other-nc'
    file = source['files'][0]
    assert file['key'] == 'musdb18hq.zip' and file['checksum'] == 'md5:12d4f2ecd55245a4688754dd76363103'
    worker = Path('src/lanes/c3/stage_ext_v33.py')
    transport = Path('src/lanes/c3/ext_transport_v33.py')
    spec = dict(split='EXT', usage='evaluation_only_after_system_freeze', seed=20261120,
                dataset=dict(name='MUSDB18-HQ', doi=source['doi'], version='1.0.0', original_subset='train'),
                license=dict(id='other-nc', source=source['url'],
                             scope='Educational noncommercial research only; retain original track attribution; private storage',
                             public_audio_redistribution_authorized=False),
                archive=dict(url=file['links']['self'], bytes=file['size'], md5=file['checksum'].split(':')[1]))
    spec['short_source_policy'] = 'exclude_below_30s_before_outcomes'
    spec['transport'] = dict(chunk_bytes=64 * 1024 * 1024, max_requests=2048,
                             max_failures=8, max_seconds=36000)
    inputs = [str(metadata), 'docs/lanes/c3/EXT_LICENSE_v33.md', 'scripts/lanes/c3/prepare_ext_v33.py',
              'scripts/lanes/c3/package_v33.py']
    kernels = []
    if args.resume_job:
        assert args.resume_job.startswith('c3-v33-ext-clean-') and '/' not in args.resume_job
        prior = Path('outputs/lanes/c3/jobs') / args.resume_job
        manifest = json.loads((prior / 'manifest.json').read_text())
        path = prior / 'collected' / manifest['result_path']; result = json.loads(path.read_text())
        proof_path = Path('outputs/lanes/c3/provenance') / (args.resume_job + '_verified.json')
        proof = json.loads(proof_path.read_text())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert manifest['private_verified'] and manifest['status'] == 'COMPLETE'
        assert result['status'] == 'PARTIAL_CHECKPOINT' and result['n_complete'] > 0
        assert proof['result_sha256'] == digest
        assert proof['status'] in {'VERIFIED_EXT_METADATA_PARTIAL',
                                  'VERIFIED_EXT_PRESERVED_PREFIX_AFTER_TRANSPORT_FAILURE'}
        # All preserved record provenance stays attached to its original producer,
        # even when an intermediate transport-only resume created no new records.
        record_hashes = []
        for item in result['items']:
            record_path = path.parent / 'items' / item['source_id'] / 'record.json'
            raw = record_path.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == item['record_sha256']
            record_hashes.append(json.loads(raw)['source_hashes'])
            inputs.append(str(record_path))
        assert all(value == record_hashes[0] for value in record_hashes)
        spec['resume'] = dict(kernel_ref=manifest['kernel_ref'], result_sha256=digest,
                              source_hashes=record_hashes[0], local_result_path=str(path))
        inputs += [str(path), str(proof_path)]
        kernels.append(manifest['kernel_ref'])
    folder = package(args.name, 'vanthinhh',
                     {str(worker): worker.read_text(), str(transport): transport.read_text()}, spec, inputs,
                     task='D.6', entrypoint='src.lanes.c3.stage_ext_v33',
                     result_root='c3-v33-ext-clean', internet=True, kernels=kernels)
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    # The normal root and metadata-only collector guards still apply.
    manifest.pop('collect_paths')
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
