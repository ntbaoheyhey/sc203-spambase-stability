"""Stage the next locked TRAIN shard on CPU ahead of latent GPU capacity."""
import argparse
import hashlib
import json
from pathlib import Path

from package_v33 import package


def main(args):
    assert args.offset >= 200 and args.offset % 200 == 0 and args.count == 200
    root = Path('outputs/lanes/c3')
    manifest = root / 'splits_v33/POOL_TRAIN_20000.jsonl'
    population = list(map(json.loads, manifest.read_text().splitlines()))
    assert args.offset + args.count <= 5000, 'Current staging is limited to the first locked 5000'
    selected = population[args.offset:args.offset + args.count]
    index_path = root / 'provenance/splits_v33_transport_index.jsonl'
    index = {r['row_id']: r for r in map(json.loads, index_path.read_text().splitlines())}
    items = [dict(row, global_index=index[row['row_id']]['global_index']) for row in selected]
    assert len(items) == len({row['row_id'] for row in items}) == args.count
    assert all(row['split'] == 'POOL_TRAIN' and row['inner_split'] == 'train' for row in items)
    lock = root / 'splits_v33/lock.json'
    spec = dict(dataset='amaai-lab/SonicMasterDataset', dataset_revision=json.loads(lock.read_text())['dataset_revision'],
                split_lock_sha256=hashlib.sha256(lock.read_bytes()).hexdigest(), items=items,
                canonical_offset=args.offset, canonical_count=args.count,
                purpose='Canonical next TRAIN shard transport only; no model, metric, training or E3 frozen membership change')
    names = ['src/lanes/c3/latent/worker.py', 'src/lanes/c3/latent/transport.py']
    files = {name: Path(name).read_text() for name in names}
    package(args.name, args.account, files, spec,
            [str(manifest), str(index_path), str(lock), 'docs/lanes/c3/LATENT_SHARDS_v33.md',
             'scripts/lanes/c3/prepare_stage_shard_v33.py', 'scripts/lanes/c3/package_v33.py'],
            entrypoint='src.lanes.c3.latent.worker', function='stage_only', task='D.2',
            result_root='c3-v33-waveforms', internet=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--offset', type=int, required=True)
    parser.add_argument('--count', type=int, default=200)
    parser.add_argument('--account', default='cementtttt')
    parser.add_argument('--name', required=True)
    main(parser.parse_args())
