"""Package six-arm E2 summaries without changing per-request provenance."""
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


def bound_score(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS' and proof['result_sha256'] == sha(path.read_bytes())
    assert manifest['private_verified'] and result['profile'] == 'fast'
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    original = json.loads(zlib.decompress(base64.b64decode(blob)))['spec']
    assert original['request_sha256'] == result['request_sha256']
    pin = dict(job=job, kernel_ref=manifest['kernel_ref'], version=manifest['version'],
               path=manifest['result_path'], sha256=sha(path.read_bytes()),
               rows_sha256=result['rows_sha256'], request_sha256=result['request_sha256'],
               candidate_arms=result['candidate_arms'], expected_rows=result['n_score_rows'],
               scorer_bindings=sorted({row['scorer_binding'] for row in result['rows']}),
               audio_pins_by_row={item['row_id']: item['arms'] for item in original['items']})
    return pin, original, [str(path), str(proof_path), str(folder / 'run.py')]


def main(args):
    request_path = Path('outputs/lanes/c3/requests/paired_e2_p001_full_draft_v33.json')
    request = json.loads(request_path.read_text())
    assert sha(request_path.read_bytes()) == 'e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d'
    arms = request['candidate_arms']
    assert len(arms) == 6 and len(set(arms)) == 6
    pins, sources, inputs = [], [], [str(request_path)]
    for job in [args.iad, args.dft0, args.baseline]:
        pin, original, paths = bound_score(job)
        pins.append(pin); sources.append(original['source_hashes']); inputs.extend(paths)
    assert sources[0] == sources[1] == sources[2]
    for path, digest in sources[0].items():
        assert sha(subprocess.check_output(['git', 'show', request['requested_harness_commit'] + ':' + path])) == digest
    assert set(pins[0]['candidate_arms']) | set(pins[1]['candidate_arms']) == set(arms)
    assert not set(pins[0]['candidate_arms']) & set(pins[1]['candidate_arms'])
    oracle, dft0 = 'C_ORACLE_ROUNDTRIP', 'DFT0_ORACLE'
    contrasts = [dict(candidate=arm, reference=oracle) for arm in arms]
    contrasts += [dict(candidate=arm, reference=dft0) for arm in arms if arm.startswith('IAD_')]
    rows_path = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    rows = list(map(json.loads, rows_path.read_text().splitlines()))
    lock_path = Path('outputs/lanes/c3/splits_v33/lock.json')
    assert sha(lock_path.read_bytes()) == request['split_lock_sha256']
    worker = Path('src/lanes/c3/aggregate_paired_e2_v33.py')
    spec = dict(score_results=pins[:2], cohort_baseline=pins[2], numerical_source_hashes=sources[0],
                canonical_items=request['items'], canonical_request_sha256=sha(request_path.read_bytes()),
                split_lock_sha256=request['split_lock_sha256'], arms=arms, contrasts=contrasts,
                seed=20261120, bootstrap_draws=10000,
                strata=dict(group=sorted({g for row in rows for g in row['groups']}),
                            type=sorted({t for row in rows for t in row['types']}),
                            vocal_label=sorted({row['vocal_label'] for row in rows})))
    inputs += [str(rows_path), str(lock_path), 'scripts/lanes/c3/prepare_paired_e2_v33.py',
               'scripts/lanes/c3/package_v33.py', 'docs/lanes/c3/learn/D4_power.md',
               'docs/lanes/c3/E2_PAIRED_CONTRACT_v33.md']
    package(args.name, args.account, {str(worker): worker.read_text()}, spec, inputs,
            entrypoint='src.lanes.c3.aggregate_paired_e2_v33', result_root='c3-v33-paired-summary',
            task='D.7', kernels=[pin['kernel_ref'] for pin in pins])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--iad', default='c3-v33-iad-e2-fast-r1')
    parser.add_argument('--dft0', default='c3-v33-dft0-e2-fast-r1')
    parser.add_argument('--baseline', default='c3-v33-blend-m1-fast-r1')
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
