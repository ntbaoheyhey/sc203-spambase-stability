"""Package a CPU consumer of the immutable DEV_FIT196 release."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(args):
    release_path = Path('outputs/lanes/c3/releases/dev_fit_p001_r2_v33.json')
    release = json.loads(release_path.read_text())
    proof_path = Path(release['proof_path']); assert sha(proof_path) == release['proof_sha256']
    proof = json.loads(proof_path.read_text())
    folder = Path('outputs/lanes/c3/jobs/c3-v33-latent-fit-p001-r2')
    result_path = folder / 'collected' / release['result_path']
    assert sha(result_path) == release['result_sha256'] == proof['result_sha256']
    result = json.loads(result_path.read_text())
    assert result['status'] == 'COMPLETE' and result['n_complete'] == 196
    assert result['items'] == release['items']
    rows_path = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    all_items = list(map(json.loads, rows_path.read_text().splitlines()))
    items = all_items[release['canonical_offset']:release['canonical_offset'] + release['n_items']]
    assert [item['row_id'] for item in items] == [row['row_id'] for row in result['items']]
    records = [result_path.parent / 'items' / row['row_id'] / 'record.json' for row in result['items']]
    for path, pin in zip(records, result['items']):
        assert sha(path) == pin['record_sha256']
    spec = dict(items=items, record_pins=result['items'], canonical_offset=release['canonical_offset'],
                split_lock_sha256=result['split_lock_sha256'], contract_sha256=result['contract_sha256'],
                dataset_revision=json.loads(records[0].read_text())['dataset_revision'],
                input_result=dict(kernel_ref=release['kernel_ref'], path=release['result_path'], sha256=release['result_sha256']))
    worker = Path('src/lanes/c3/latent_consumer_v33.py')
    inputs = [str(release_path), str(proof_path), str(result_path), str(rows_path), *map(str, records),
              'scripts/lanes/c3/prepare_latent_consumer_v33.py', 'scripts/lanes/c3/package_v33.py',
              'docs/lanes/c3/learn/D2_latents.md']
    package(args.name, args.account, {str(worker): worker.read_text()}, spec, inputs,
            entrypoint='src.lanes.c3.latent_consumer_v33', result_root='c3-v33-latent-consumer',
            task='D.2', kernels=[release['kernel_ref']], gpu=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='cementtttt'); main(parser.parse_args())
