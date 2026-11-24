"""Metadata-only packaging of fixed saved TRAIN source-record validation."""
import argparse
import json
from pathlib import Path
from package_c4 import package, sha


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--account', required=True)
    parser.add_argument('--part', type=int, choices=[0, 1], required=True); args = parser.parse_args()
    base = Path('src/lanes/c4/eval'); prov = Path('outputs/lanes/c4/provenance')
    pp = prov/('parity_source_'+str(args.part)+'.json'); fixture = json.loads(pp.read_text())
    ep = prov/'c4-extractors-smoke-r1_verified.json'; proof = json.loads(ep.read_text())
    assert proof['all_pass'] and proof['private_verified'] and proof['version'] == 1
    rp = Path(proof['result_path']); result = json.loads(rp.read_text())
    assert sha(rp) == proof['result_sha256'] and result['all_pass']
    paths = [base/name for name in ['source_records.py','c1_runtime.py','c1_sources.json',
                                  'c1_metric_pins.json','extractors.py','parity.py']]
    paths += [Path('scripts/lanes/c4/source_records_worker.py'), Path('tests/lanes/c4/test_source_records.py')]
    pins = json.loads((base/'c1_metric_pins.json').read_text())
    spec = {k: pins[k] for k in ['offline_bootstrap','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']}
    spec.update(entry=fixture['entry'], parity_reference=fixture,
        extractor_result=dict(kernel_ref=proof['kernel_ref'], version=proof['version'],
            sha256=proof['result_sha256'], source_hashes=result['source_hashes']))
    folder = package('c4-source-records-p'+str(args.part)+'-r1', args.account,
        {str(p):p.read_text() for p in paths}, spec,
        [*paths, pp, ep, rp, Path('scripts/lanes/c4/prepare_source_records.py'),
         Path('scripts/lanes/c4/package_c4.py'), Path('docs/lanes/c4/SOURCE_RECORD_CONTRACT.md')],
        phase='smoke', result_root='c4-source-records', entrypoint='source_records_worker',
        kernels=[*fixture['mounts']['kernel_sources'],fixture['source_kernel'],proof['kernel_ref']],
        datasets=fixture['mounts']['dataset_sources'])
    path = folder/'manifest.json'; manifest = json.loads(path.read_text())
    manifest['collect_paths'] = ['c4-source-records/result.json','c4-source-records/records.jsonl',
        'c4-source-records/endpoints.json','c4-source-records/unit-tests.log','runtime-lock.json']
    path.write_text(json.dumps(manifest, indent=2)+'\n')
