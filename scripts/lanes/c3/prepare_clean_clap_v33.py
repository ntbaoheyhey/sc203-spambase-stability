"""Package four clean source embeddings and matched S anchors on Kaggle CPU."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from package_v33 import package


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(args):
    job = 'c3-v33-reference28-full-r3'
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    metadata = json.loads((folder / 'kernel-metadata.json').read_text())
    result_path = folder / 'collected' / manifest['result_path']
    result = json.loads(result_path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS'
    assert proof['result_sha256'] == sha(result_path.read_bytes())
    source = (folder / 'run.py').read_bytes()
    assert sha(source) == manifest['script_sha256']
    assert source == subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    tree = ast.parse(source)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'BLOB' for target in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    original = payload['spec']
    assert original['request_sha256'] == result['request_sha256']
    files = payload['files']
    for path, text in files.items():
        assert sha(text.encode()) == original['source_hashes'][path]
        assert Path(path).read_bytes() == text.encode()
    membership = {row['row_id']: row for row in original['membership']}
    by_source = {}
    for item in original['items']:
        if item['source_id'] in by_source:
            first = by_source[item['source_id']]['arms']['C']
            assert all(first[key] == item['arms']['C'][key] for key in ['sha256', 'pcm_float32_sha256'])
        else:
            by_source[item['source_id']] = item
    assert len(by_source) == result['n_sources'] == 4
    worker = Path('src/lanes/c3/eval/clean_clap_v33.py')
    files[str(worker)] = worker.read_text()
    spec = dict(items=list(by_source.values()),
                membership=[membership[item['row_id']] for item in by_source.values()],
                split_lock_sha256=original['split_lock_sha256'],
                numerical_source_hashes=original['source_hashes'],
                reference_request_sha256=result['request_sha256'],
                reference_result=dict(path=manifest['result_path'], sha256=sha(result_path.read_bytes())),
                anchor_policy='Repeat first canonical S of each source; report exactness and all discrepancies')
    package(args.name, args.account, files, spec,
            [str(folder / 'run.py'), str(result_path), str(proof_path),
             'scripts/lanes/c3/prepare_clean_clap_v33.py', 'scripts/lanes/c3/package_v33.py',
             'docs/lanes/c3/learn/D3_harness.md'],
            entrypoint='src.lanes.c3.eval.clean_clap_v33', result_root='c3-v33-clean-clap', task='D.3',
            kernels=sorted(set(metadata['kernel_sources'] + [manifest['kernel_ref']])),
            datasets=metadata['dataset_sources'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
