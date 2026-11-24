"""Prepare bounded, resumable canonical TRAIN or DEV_FIT latent shards."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--split', choices=['POOL_TRAIN', 'DEV_FIT'], required=True)
    parser.add_argument('--offset', type=int, required=True)
    parser.add_argument('--count', type=int, default=200)
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    parser.add_argument('--resume-job')
    args = parser.parse_args()
    assert 0 <= args.offset and 1 <= args.count <= 200
    if args.split == 'DEV_FIT':
        assert args.offset % 7 == 0 and args.count % 7 == 0
    root = Path('outputs/lanes/c3')
    manifest = root / 'splits_v33' / ('POOL_TRAIN_20000.jsonl' if args.split == 'POOL_TRAIN' else 'DEV_FIT_rows.jsonl')
    population = list(map(json.loads, manifest.read_text().splitlines()))
    assert args.offset + args.count <= len(population)
    items = population[args.offset:args.offset + args.count]
    assert all(item['split'] == args.split and item['inner_split'] == 'train' for item in items)
    index_path = root / 'provenance/splits_v33_transport_index.jsonl'
    index = {item['row_id']: item for item in map(json.loads, index_path.read_text().splitlines())}
    items = [dict(item, global_index=index[item['row_id']]['global_index']) for item in items]
    lock = root / 'splits_v33/lock.json'
    contract = Path('docs/lanes/c3/LATENT_CONTRACT_v33.md')
    inputs = [str(manifest), str(index_path), str(lock), str(contract),
              'scripts/lanes/c3/prepare_latent_shard_v33.py', 'scripts/lanes/c3/package_v33.py']
    files = {str(path): path.read_text() for path in Path('src/lanes/c3/latent').rglob('*')
             if path.is_file() and path.suffix in {'.py', '.json', '.yaml', '.md', '.txt'} or path.is_file() and path.name == 'LICENSE'}
    bootstrap = json.loads(Path('src/lanes/c3/latent/c1_metric_pins.json').read_text())['offline_bootstrap']
    spec = dict(items=items, dataset='amaai-lab/SonicMasterDataset',
                dataset_revision=json.loads(lock.read_text())['dataset_revision'],
                split_lock_sha256=hashlib.sha256(lock.read_bytes()).hexdigest(),
                contract_sha256=hashlib.sha256(contract.read_bytes()).hexdigest(),
                engine='SM5_PR5_FP32', offline_bootstrap=dict(bootstrap, account=args.account),
                runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb',
                verify_author_first=True, checkpoint_deadline_s=3600, max_artifact_bytes=12_000_000_000,
                canonical_offset=args.offset, canonical_count=args.count,
                purpose='Canonical latent data generation only; no model training or metric evaluation')
    kernels = ['lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1']
    if args.resume_job:
        prior = root / 'jobs' / args.resume_job
        old = json.loads((prior / 'manifest.json').read_text())
        assert old['status'] == 'COMPLETE' and old['private_verified'] and old['account'] == args.account
        result_path = prior / 'collected' / old['result_path']
        result = json.loads(result_path.read_text())
        assert result['status'] == 'PARTIAL_CHECKPOINT' and 0 < result['n_complete'] < args.count
        spec['resume_receipts'] = []
        expected_hashes = {name: hashlib.sha256(source.encode()).hexdigest() for name, source in files.items()}
        requested = {item['row_id']: item for item in items}
        for summary in result['items']:
            record_path = result_path.parent / 'items' / summary['row_id'] / 'record.json'
            raw = record_path.read_bytes()
            record = json.loads(raw)
            assert hashlib.sha256(raw).hexdigest() == summary['record_sha256']
            assert record['source_hashes'] == expected_hashes
            assert record['contract_sha256'] == spec['contract_sha256']
            assert record['split_lock_sha256'] == spec['split_lock_sha256']
            for key, value in requested[record['row_id']].items():
                assert record[key] == value
            spec['resume_receipts'].append(dict(row_id=record['row_id'], sha256=summary['record_sha256']))
            inputs.append(str(record_path))
        spec['verify_author_first'] = False
        inputs.append(str(result_path))
        kernels.append(old['kernel_ref'])
    folder = package(args.name, args.account, files, spec, inputs,
        entrypoint='src.lanes.c3.latent.worker', result_root='c3-v33-latents', gpu=True, internet=True,
        kernels=kernels, datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    path = folder / 'manifest.json'
    record = json.loads(path.read_text())
    record.update(worker_checkpoint_deadline_s=spec['checkpoint_deadline_s'], checkpoint_flush_grace_s=1800)
    path.write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    main()
