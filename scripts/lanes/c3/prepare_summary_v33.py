"""Package the complete baseline curve requested by C4-069, no new scores."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main(job, name, account):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS' and proof['result_sha256'] == digest
    assert manifest['private_verified'] and result['profile'] == 'fast'
    arms = {'S': 0.0, **{f'BLEND_{i:02}': i / 10 for i in range(1, 10)}, 'X': 1.0, 'M1': None}
    assert set(arms) == set(result['candidate_arms'])
    rows_path = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    rows = list(map(json.loads, rows_path.read_text().splitlines()))
    worker = Path('src/lanes/c3/aggregate_scores_v33.py')
    spec = dict(score_result=dict(job=job, path=manifest['result_path'], sha256=digest),
                split_lock_sha256=result['split_lock_sha256'], arms=arms, seed=20261120, bootstrap_draws=10000,
                requested_harness_commit='aa1b21ce3106d75e6d771af9cf671dc9d2008ecc',
                strata=dict(group=sorted({g for row in rows for g in row['groups']}),
                            type=sorted({t for row in rows for t in row['types']}),
                            vocal_label=sorted({row['vocal_label'] for row in rows})))
    package(name, account, {str(worker): worker.read_text()}, spec,
            [str(path), str(proof_path), str(rows_path), 'scripts/lanes/c3/prepare_summary_v33.py',
             'scripts/lanes/c3/package_v33.py', 'docs/lanes/c3/learn/D4_power.md'],
            entrypoint='src.lanes.c3.aggregate_scores_v33', result_root='c3-v33-score-summary',
            task='D.7', kernels=[manifest['kernel_ref']])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh'); args = parser.parse_args()
    main(args.job, args.name, args.account)
