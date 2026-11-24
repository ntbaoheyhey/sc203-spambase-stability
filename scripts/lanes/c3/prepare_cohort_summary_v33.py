"""Prepare C1-078/C4-107 only after all seven immutable fast shards verify."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main(args):
    pins, inputs, kernels, membership = [], [], [], []
    numerical, split_lock = None, None
    rows_path = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    canonical = {r['row_id']: r for r in map(json.loads, rows_path.read_text().splitlines())}
    for shard in range(2, 9):
        job = f'c3-v33-blend-m1-p{shard:03d}-fast-r1'
        folder = Path('outputs/lanes/c3/jobs') / job
        manifest = json.loads((folder / 'manifest.json').read_text())
        proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
        proof = json.loads(proof_path.read_text())
        path = folder / 'collected' / manifest['result_path']; raw = path.read_bytes()
        result = json.loads(raw)
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
        assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS'
        assert hashlib.sha256(raw).hexdigest() == proof['result_sha256']
        assert result['profile'] == 'fast' and len(result['rows']) == 336
        if split_lock is None:
            split_lock = result['split_lock_sha256']
        assert result['split_lock_sha256'] == split_lock
        ids = sorted({r['row_id'] for r in result['rows']})
        sources = sorted({r['source_id'] for r in result['rows']})
        assert len(ids) == 28 and len(sources) == 4
        for row_id in ids:
            membership.append({k: canonical[row_id][k] for k in ['row_id', 'source_id', 'types', 'groups', 'vocal_label']})
        if numerical is None:
            numerical = result['rows'][0]['source_hashes']
        assert all(row['source_hashes'] == numerical for row in result['rows'])
        pins.append(dict(job=job, path=manifest['result_path'], sha256=proof['result_sha256'],
                         request_sha256=result['request_sha256'], rows_sha256=result['rows_sha256'],
                         kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                         submission_commit=manifest['submission_commit'], row_ids=ids, source_ids=sources))
        inputs += [str(path), str(proof_path)]
        kernels.append(manifest['kernel_ref'])
    assert len({r['row_id'] for r in membership}) == 196
    assert len({r['source_id'] for r in membership}) == 28
    assert {r['row_id'] for r in membership} == set(list(canonical)[28:224])
    assert not {r['source_id'] for r in membership} & {r['source_id'] for r in list(canonical.values())[:28]}
    arms = {'S': 0.0, **{f'BLEND_{i:02d}': i / 10 for i in range(1, 10)}, 'X': 1.0, 'M1': None}
    spec = dict(score_results=pins, membership=membership, numerical_source_hashes=numerical,
                split_lock_sha256=split_lock, arms=arms, seed=20261120, bootstrap_draws=10000,
                requested_harness_commit='aa1b21ce3106d75e6d771af9cf671dc9d2008ecc',
                strata=dict(group=sorted({g for row in canonical.values() for g in row['groups']}),
                            type=sorted({t for row in canonical.values() for t in row['types']}),
                            vocal_label=sorted({row['vocal_label'] for row in canonical.values()})))
    files = {p: Path(p).read_text() for p in ['src/lanes/c3/aggregate_scores_v33.py', 'src/lanes/c3/score_cohort_v33.py']}
    inputs += [str(rows_path), 'scripts/lanes/c3/prepare_cohort_summary_v33.py',
               'scripts/lanes/c3/package_v33.py', 'docs/lanes/c3/learn/D4_power.md']
    folder = package(args.name, args.account, files, spec, inputs,
                     entrypoint='src.lanes.c3.aggregate_scores_v33', result_root='c3-v33-score-summary',
                     task='D.7', kernels=kernels)
    path = folder / 'manifest.json'; manifest = json.loads(path.read_text())
    manifest.pop('collect_paths')
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', default='c3-v33-blend-m1-cohort28-summary-r1')
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
