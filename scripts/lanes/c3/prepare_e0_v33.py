"""Package E0 only from independently verified complete DEV_FIT score outputs."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('jobs', nargs='+'); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    args = parser.parse_args()
    pins, kernels, inputs = [], [], []
    for job in args.jobs:
        assert job.startswith('c3-v33-') and '/' not in job
        folder = Path('outputs/lanes/c3/jobs') / job
        manifest = json.loads((folder / 'manifest.json').read_text())
        proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
        proof = json.loads(proof_path.read_text())
        path = folder / 'collected' / manifest['result_path']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS' and proof['result_sha256'] == digest
        pins.append(dict(job=job, path=manifest['result_path'], sha256=digest))
        kernels.append(manifest['kernel_ref']); inputs += [str(path), str(proof_path)]
    lock = Path('outputs/lanes/c3/splits_v33/lock.json')
    membership = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    population = list(map(json.loads, membership.read_text().splitlines()))
    assert all(row['split'] == 'DEV_FIT' for row in population)
    worker = Path('src/lanes/c3/e0_power_v33.py')
    spec = dict(score_results=pins, split_lock_sha256=hashlib.sha256(lock.read_bytes()).hexdigest(),
                seed=20261120, bootstrap_draws=10000,
                strata=dict(group=sorted({g for r in population for g in r['groups']}),
                            type=sorted({t for r in population for t in r['types']}),
                            vocal_label=sorted({r['vocal_label'] for r in population})))
    assert len(spec['strata']['group']) == 5 and len(spec['strata']['type']) == 19
    package(args.name, args.account, {str(worker): worker.read_text()}, spec,
            inputs + [str(lock), str(membership), 'scripts/lanes/c3/prepare_e0_v33.py', 'scripts/lanes/c3/package_v33.py',
                      'docs/lanes/c3/learn/D4_power.md'],
            entrypoint='src.lanes.c3.e0_power_v33', task='D.4', result_root='c3-v33-e0', kernels=kernels)


if __name__ == '__main__':
    main()
