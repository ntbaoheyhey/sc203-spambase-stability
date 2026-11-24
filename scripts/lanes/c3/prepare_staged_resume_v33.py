"""Preserve a verified latent checkpoint and consume verified missing CPU inputs."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import zlib
from package_v33 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--parent', required=True)
    parser.add_argument('--stage', required=True)
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    assert all(n.startswith('c3-v33-') and '/' not in n for n in [args.parent, args.stage, args.name])
    root = Path('outputs/lanes/c3')
    parent = root / 'jobs' / args.parent; stage = root / 'jobs' / args.stage
    old = json.loads((parent / 'manifest.json').read_text())
    staged = json.loads((stage / 'manifest.json').read_text())
    assert all(m['status'] == 'COMPLETE' and m['private_verified'] for m in [old, staged])
    result_path = parent / 'collected' / old['result_path']
    stage_path = stage / 'collected' / staged['result_path']
    result = json.loads(result_path.read_text()); stage_result = json.loads(stage_path.read_text())
    proof_paths = [root / 'provenance' / (n + '_verified.json') for n in [args.parent, args.stage]]
    proofs = [json.loads(p.read_text()) for p in proof_paths]
    assert proofs[0]['status'] == 'VERIFIED_METADATA_PARTIAL'
    assert proofs[1]['status'] == 'VERIFIED_COMPLETE'
    for proof, path in zip(proofs, [result_path, stage_path]):
        assert proof['result_sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
    tree = ast.parse((parent / 'run.py').read_text())
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec, files = payload['spec'], payload['files']
    assert result['status'] == 'PARTIAL_CHECKPOINT' and stage_result['status'] == 'COMPLETE'
    assert [r['row_id'] for r in stage_result['rows']] == result['remaining_ids']
    assert all(r['split'] == 'POOL_TRAIN' for r in spec['items'])
    for name, source in files.items():
        assert Path(name).read_text() == source
        assert hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
    spec['parent_source_hashes'] = dict(spec['source_hashes'])
    spec['parent_result'] = dict(kernel_ref=old['kernel_ref'], sha256=proofs[0]['result_sha256'])
    spec['resume_receipts'] = [dict(row_id=r['row_id'], sha256=r['record_sha256']) for r in result['items']]
    spec['verify_author_first'] = False
    spec['staged_inputs'] = dict(kernel_ref=staged['kernel_ref'], result_sha256=proofs[1]['result_sha256'],
        record_sha256={r['row_id']: hashlib.sha256((stage_path.parent / 'items' / r['row_id'] / 'record.json').read_bytes()).hexdigest()
                       for r in stage_result['rows']})
    adapter = 'src/lanes/c3/staged_latents_v33.py'; files[adapter] = Path(adapter).read_text()
    inputs = [str(parent / 'run.py'), str(result_path), str(stage_path), *map(str, proof_paths),
              'scripts/lanes/c3/prepare_staged_resume_v33.py', 'scripts/lanes/c3/package_v33.py']
    inputs += [str(result_path.parent / 'items' / r['row_id'] / 'record.json') for r in result['items']]
    inputs += [str(stage_path.parent / 'items' / r['row_id'] / 'record.json') for r in stage_result['rows']]
    folder = package(args.name, old['account'], files, spec, inputs,
        entrypoint='src.lanes.c3.staged_latents_v33', result_root='c3-v33-latents', gpu=True,
        kernels=['lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1', old['kernel_ref'], staged['kernel_ref']],
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    manifest.update(worker_checkpoint_deadline_s=spec['checkpoint_deadline_s'], checkpoint_flush_grace_s=1800)
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
