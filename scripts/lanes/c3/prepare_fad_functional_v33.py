"""Bind existing verified clean and reference vectors; no local statistics."""
import argparse
import hashlib
import json
from pathlib import Path

from package_v33 import package


def main(args):
    pins, inputs, kernels, bodies = {}, [], [], {}
    for label, job in [('clean', 'c3-v33-clean-clap-r1'), ('score', 'c3-v33-reference28-full-r3')]:
        folder = Path('outputs/lanes/c3/jobs') / job
        manifest = json.loads((folder / 'manifest.json').read_text())
        proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
        proof = json.loads(proof_path.read_text())
        path = folder / 'collected' / manifest['result_path']
        raw = path.read_bytes(); body = json.loads(raw)
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
        assert body['status'] == 'COMPLETE' and hashlib.sha256(raw).hexdigest() == proof['result_sha256']
        pins[label + '_result'] = dict(path=manifest['result_path'], sha256=proof['result_sha256'],
                                      kernel_ref=manifest['kernel_ref'], version=manifest['version'])
        bodies[label] = body
        inputs += [str(path), str(proof_path)]
        kernels.append(manifest['kernel_ref'])
    clean, scores = bodies['clean'], bodies['score']
    assert clean['reference_result']['sha256'] == pins['score_result']['sha256']
    sources = sorted(row['source_id'] for row in clean['rows'])
    assert len(sources) == len(set(sources)) == 4 and len(scores['rows']) == 84
    membership = {source: sorted(row['row_id'] for row in scores['rows']
                                if row['source_id'] == source and row['arm'] == 'S') for source in sources}
    assert all(len(values) == len(set(values)) == 7 for values in membership.values())
    assert all(row['clap_embedding'] is not None and len(row['clap_embedding']) == 512 for row in scores['rows'])
    files = {name: Path(name).read_text() for name in [
        'src/lanes/c3/fad_functional_v33.py', 'src/lanes/c3/fad_cutoff_diagnostic.py',
        'src/lanes/c3/independent_fad.py']}
    spec = dict(**pins, source_ids=sources, row_ids_by_source=membership,
                split_lock_sha256=scores['split_lock_sha256'], request_sha256=scores['request_sha256'],
                arms=['X', 'S', 'Cv_FLOAT'], seed=20261120, bootstrap_draws=10000,
                design_definitions=dict(
                    paired_variants='Primary: one clean vector repeated for each of seven variants; equal source mass; ddof1',
                    deduplicated_clean='Sensitivity: four clean vectors versus 28 candidate vectors; reference covariance changes',
                    source_mean='Sensitivity: one mean candidate embedding per source; changes the distributional estimand'))
    inputs += ['scripts/lanes/c3/prepare_fad_functional_v33.py', 'scripts/lanes/c3/package_v33.py',
               'docs/lanes/c3/FAD_FUNCTIONAL_PLAN_v33.md', 'docs/lanes/c3/learn/D4_FAD_functional.md']
    package(args.name, args.account, files, spec, inputs, entrypoint='src.lanes.c3.fad_functional_v33',
            result_root='c3-v33-fad-functional', task='D.4', kernels=kernels)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='c3-v33-fad-functional-r1')
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
