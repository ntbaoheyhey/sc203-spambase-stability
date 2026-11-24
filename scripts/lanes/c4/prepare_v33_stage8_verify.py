"""Prepare C4's stage8 consumer verification using only local pinned metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from package_c4 import package, sha


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', default='khanhvyk')
    parser.add_argument('--attempt', type=int, default=1)
    args = parser.parse_args()
    c3 = Path.cwd().parent/'lane-c3-verify'
    split_commit = '6a6e3847683fc79997ffba6d55fc38b2d407f97d'
    pool_path = 'outputs/lanes/c3/splits_v33/POOL_TRAIN.json'
    pool_bytes = subprocess.check_output(['git', 'show', split_commit+':'+pool_path], cwd=c3)
    pool = json.loads(pool_bytes)
    receipt = Path('outputs/lanes/c4/inputs/v33/stage8_result.json')
    assert sha(receipt) == '4438040c67648879d070c368beb965a90dd7a906b9858d2ce01fc72652f0f909'
    data = json.loads(receipt.read_text())
    ids = [row['source_id'] for row in data['rows']]
    assert len(set(ids)) == 8 and set(ids) <= set(pool['source_ids']) and pool['split'] == 'POOL_TRAIN'
    assert all(row['split'] == 'POOL_TRAIN' and row['inner_split'] == 'train' for row in data['rows'])
    source = dict(ref='vanthinhh/sc203-c3-v33-stage8-r1', version=1, private=True,
                  source_sha256='fc6e5d013d352ea23afa16fb800e8f16970a1f98da1b36fa33bd1c508e9df91d')
    binding = dict(result_sha256=sha(receipt), split_lock_sha256=data['split_lock_sha256'],
                   source_ids=ids, pool_commit=split_commit, pool_path=pool_path,
                   pool_file_sha256=hashlib.sha256(pool_bytes).hexdigest(), source=source)
    worker = Path('scripts/lanes/c4/v33_stage8_verify_worker.py')
    folder = package(f'c4-v33-stage8-verify-r{args.attempt}', args.account,
        {str(worker):worker.read_text()}, dict(binding=binding),
        [worker, receipt, Path('scripts/lanes/c4/prepare_v33_stage8_verify.py')],
        phase='smoke', result_root='c4-v33-stage8-verify', entrypoint='v33_stage8_verify_worker',
        kernels=[source['ref']], internet=False)
    path = folder/'manifest.json'; row = json.loads(path.read_text())
    row['kernel_source_pins'] = [source]
    row['collect_paths'] = ['c4-v33-stage8-verify/result.json']
    path.write_text(json.dumps(row, indent=2)+'\n')
