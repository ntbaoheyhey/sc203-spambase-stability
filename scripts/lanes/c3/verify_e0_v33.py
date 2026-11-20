"""Verify E0 source/input/output bindings; statistical computation stays remote."""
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
    assert job.startswith('c3-v33-e0-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    m = json.loads((folder / 'manifest.json').read_text())
    assert m['status'] == 'COMPLETE' and m['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    package = json.loads(zlib.decompress(base64.b64decode(blob))); spec = package['spec']
    for path, source in package['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][path]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + path]) == source.encode()
    for pin in m['outputs']:
        value = Path(pin['path']).read_bytes()
        assert len(value) == pin['bytes'] and sha(value) == pin['sha256']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and result['campaign'] == 'v33'
    for key in ['source_hashes', 'score_results', 'split_lock_sha256', 'seed', 'bootstrap_draws']:
        assert result[key] == spec[key]
    assert result['reserve_or_gate_used'] is False and result['gate_eligible'] is False
    input_rows = {}
    for pin in spec['score_results']:
        source = Path('outputs/lanes/c3/jobs') / pin['job'] / 'collected' / pin['path']
        assert sha(source.read_bytes()) == pin['sha256']
        rows = json.loads(source.read_text())['rows']
        assert all(row['split'] == 'DEV_FIT' for row in rows)
        input_rows[pin['job']] = {row['row_id']: row for row in rows if row['arm'] == 'S'}
    fields = ['input_job', 'contrast', 'metric', 'stratum_kind', 'stratum']
    key = lambda row: tuple(row[f] for f in fields)
    coverage = {key(row): row for row in result['coverage']}
    assert len(coverage) == len(result['coverage']) == len(result['tables'])
    assert {key(row) for row in result['tables']} == coverage.keys()
    assert {row['stratum'] for row in result['coverage'] if row['stratum_kind'] == 'type'} == set(spec['strata']['type'])
    for row in result['source_deltas']:
        assert row['source_id'] in coverage[key(row)]['source_ids']
        assert len(row['variant_ids']) == row['n_variants'] == len(set(row['variant_ids']))
        assert all(input_rows[row['input_job']][variant]['source_id'] == row['source_id'] for variant in row['variant_ids'])
    for row in result['tables']:
        assert row['n_sources'] == len(row['source_ids']) == len(set(row['source_ids']))
        assert row['paired_variants'] + len(row['missing_variants']) == row['eligible_variants']
        if row['n_sources'] < 2:
            assert row['status'] == 'INSUFFICIENT_SOURCE_PAIRS' and row['paired_sd'] is None and not row['power']
        else:
            assert row['paired_sd'] >= 0 and row['mean_ci95'][0] <= row['mean_ci95'][1]
            for estimate in row['power']:
                if estimate['status'] == 'ESTIMATED':
                    assert estimate['n'] >= 2 and estimate['power'] >= 0.8
                    assert estimate['previous_n_power'] is None or estimate['previous_n_power'] < 0.8
    receipt = dict(status='VERIFIED_BOUND_E0_RESULTS', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=m['kernel_ref'], version=m['version'], submission_commit=m['submission_commit'],
                   result_sha256=sha(path.read_bytes()), score_results=spec['score_results'],
                   tables=len(result['tables']), covariance_tables=len(result['covariance']),
                   source_pair_rows=len(result['source_deltas']),
                   scope='Source/input/output and recorded control/coverage checks; calculations executed on Kaggle; exploratory baseline proxy E0',
                   local_statistical_execution=False, gate_eligible=False, reserve_used=False)
    destination = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    destination.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    verify(parser.parse_args().job)
