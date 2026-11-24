"""Stage only missing canonical TRAIN inputs on CPU after a transport failure."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import zlib
from package_v33 import package


def main(job, name, account):
    assert job.startswith('c3-v33-latent-train-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    m = json.loads((folder / 'manifest.json').read_text())
    result_path = folder / 'collected' / m['result_path']
    result = json.loads(result_path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert m['status'] == 'COMPLETE' and m['private_verified']
    assert proof['status'] == 'VERIFIED_METADATA_PARTIAL' and result['status'] == 'PARTIAL_CHECKPOINT'
    digest = hashlib.sha256(result_path.read_bytes()).hexdigest()
    assert proof['result_sha256'] == digest
    tree = ast.parse((folder / 'run.py').read_text())
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    prior = json.loads(zlib.decompress(base64.b64decode(blob)))['spec']
    complete = {item['row_id'] for item in result['items']}
    items = [item for item in prior['items'] if item['row_id'] not in complete]
    assert [item['row_id'] for item in items] == result['remaining_ids']
    assert all(item['split'] == 'POOL_TRAIN' and item['inner_split'] == 'train' for item in items)
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    assert hashlib.sha256(lock.read_bytes()).hexdigest() == result['split_lock_sha256'] == prior['split_lock_sha256']
    assert json.loads(lock.read_text())['dataset_revision'] == prior['dataset_revision']
    spec = dict(items=items, dataset=prior['dataset'], dataset_revision=prior['dataset_revision'],
                split_lock_sha256=prior['split_lock_sha256'],
                parent_partial_result=dict(kernel_ref=m['kernel_ref'], sha256=digest,
                                           n_retained=len(complete), n_missing=len(items)),
                purpose='CPU-only transport repair; preserve completed latents; no model or metric calls')
    files = {path: Path(path).read_text() for path in ['src/lanes/c3/latent/worker.py', 'src/lanes/c3/latent/transport.py']}
    for path, source in files.items():
        assert hashlib.sha256(source.encode()).hexdigest() == prior['source_hashes'][path]
    package(name, account, files, spec,
            [str(result_path), str(proof_path), str(lock), str(folder / 'run.py'),
             'scripts/lanes/c3/prepare_missing_inputs_v33.py', 'scripts/lanes/c3/package_v33.py'],
            entrypoint='src.lanes.c3.latent.worker', function='stage_only', task='D.2',
            result_root='c3-v33-waveforms', internet=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh'); args = parser.parse_args()
    main(args.job, args.name, args.account)
