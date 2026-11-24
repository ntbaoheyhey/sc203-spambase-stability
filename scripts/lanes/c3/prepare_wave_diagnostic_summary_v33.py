"""Bind C2-087 diagnostic summaries to the existing verified sidecar result."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import zlib
from package_v33 import package


def main(args):
    folder = Path('outputs/lanes/c3/jobs/c3-v33-iad-e2-wave-diag-r1')
    manifest = json.loads((folder / 'manifest.json').read_text())
    proof_path = Path('outputs/lanes/c3/provenance/c3-v33-iad-e2-wave-diag-r1_verified.json')
    proof = json.loads(proof_path.read_text())
    result_path = folder / 'collected' / manifest['result_path']
    digest = hashlib.sha256(result_path.read_bytes()).hexdigest()
    assert proof['status'] == 'VERIFIED_BOUND_WAVEFORM_DIAGNOSTICS' and proof['result_sha256'] == digest
    raw = (folder / 'run.py').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest['script_sha256']
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in node.targets))
    original = json.loads(zlib.decompress(base64.b64decode(blob)))['spec']
    worker = Path('src/lanes/c3/summarize_waveform_diagnostics_v33.py')
    spec = dict(diagnostic_result=dict(path=manifest['result_path'], sha256=digest, kernel_ref=manifest['kernel_ref'],
                                      version=manifest['version']),
                request_sha256=original['request_sha256'], split_lock_sha256=original['split_lock_sha256'],
                items=original['items'], arms=original['candidate_arms'],
                groups=sorted({group for item in original['items'] for group in item['groups']}),
                seed=20261120, bootstrap_draws=10000)
    package(args.name, args.account, {str(worker): worker.read_text()}, spec,
            [str(folder / 'run.py'), str(result_path), str(proof_path),
             'scripts/lanes/c3/prepare_wave_diagnostic_summary_v33.py', 'scripts/lanes/c3/package_v33.py',
             'docs/lanes/c3/learn/D7_waveform_diagnostics.md', 'docs/lanes/c3/learn/D4_power.md'],
            entrypoint='src.lanes.c3.summarize_waveform_diagnostics_v33', task='D.7',
            result_root='c3-v33-wave-diagnostic-summary', kernels=[manifest['kernel_ref']])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
