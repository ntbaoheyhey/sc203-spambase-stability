"""Bind the exact combined mount audit to its immutable CPU package."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    m = json.loads((folder / 'manifest.json').read_text())
    assert m['status'] == 'COMPLETE' and m['private_verified']
    raw = (folder / 'run.py').read_bytes(); assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'BLOB' for target in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for name, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == source.encode()
    for output in m['outputs']:
        data = Path(output['path']).read_bytes(); assert sha(data) == output['sha256'] and len(data) == output['bytes']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'PASS'
    assert result['source_hashes'] == spec['source_hashes'] and result['request_sha256'] == spec['request_sha256']
    assert result['kernel_sources'] == spec['mount_kernel_sources']
    assert result['dataset_sources'] == spec['mount_dataset_sources']
    assert result['model_calls'] == result['metric_calls'] == result['audio_decodes'] == result['gpu_calls'] == 0
    assert result['numerical_runtime_validated'] is False
    assert [row['pin'] for row in result['rows']] == spec['assets']
    for row in result['rows']:
        assert row['status'] == 'PASS' and len(row['matching_paths']) == 1
        assert row['candidate_count'] >= 1
        if row['pin'].get('unique_path'):
            assert row['candidate_count'] == 1
    receipt = dict(status='VERIFIED_BOUND_COMBINED_MOUNT_AUDIT', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=m['kernel_ref'], version=m['version'], submission_commit=m['submission_commit'],
                   result_sha256=sha(path.read_bytes()), request_sha256=result['request_sha256'],
                   source_hashes=result['source_hashes'], assets=len(result['rows']),
                   kernel_sources=result['kernel_sources'], dataset_sources=result['dataset_sources'],
                   worker_wall_s=result['wall_s'], numerical_runtime_validated=False,
                   local_audio_or_tensor_execution=False, full_submission_authorized=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n'); print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); verify(parser.parse_args().job)
