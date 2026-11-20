"""Verify remote summary provenance and coverage without host statistics."""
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
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    package = json.loads(zlib.decompress(base64.b64decode(blob))); spec = package['spec']
    for name, source in package['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == source.encode()
    for output in m['outputs']:
        data = Path(output['path']).read_bytes()
        assert len(data) == output['bytes'] and sha(data) == output['sha256']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and result['campaign'] == 'v33'
    for key in ['score_result', 'split_lock_sha256', 'source_hashes', 'arms', 'seed', 'bootstrap_draws', 'requested_harness_commit']:
        assert result[key] == spec[key]
    assert not any(result[k] for k in ['selection_performed', 'pareto_claim', 'gate_eligible', 'protected_data_used'])
    assert all(result['controls'].values())
    pin = spec['score_result']
    source_path = Path('outputs/lanes/c3/jobs') / pin['job'] / 'collected' / pin['path']
    assert sha(source_path.read_bytes()) == pin['sha256']
    scored = json.loads(source_path.read_text())
    assert result['input_rows_sha256'] == scored['rows_sha256']
    refs = {r['row_id']: r for r in scored['rows'] if r['arm'] == 'S'}
    key = lambda row: (row['arm'], row['metric'], row['stratum_kind'], row['stratum'])
    tables = {key(r): r for r in result['tables']}
    assert len(tables) == len(result['tables'])
    assert {r['arm'] for r in result['tables']} == set(spec['arms'])
    for row in result['source_rows']:
        table = tables[key(row)]
        assert row['source_id'] in table['source_ids']
        assert all(refs[v]['source_id'] == row['source_id'] for v in row['variant_ids'])
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
    for row in result['tables']:
        assert row['n_sources'] == len(row['source_ids']) == len(set(row['source_ids']))
        assert row['n_variants'] + len(row['missing']) == row['eligible_variants']
        matched = [s for s in result['source_rows'] if key(s) == key(row)]
        assert len(matched) == row['n_sources']
        assert sum(len(s['variant_ids']) for s in matched) == row['n_variants']
        if row['n_sources'] >= 2:
            assert row['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and row['undefined_bootstrap_draws'] == 0
            for field in ['mean_ci95', 'baseline_mean_ci95', 'paired_delta_ci95']:
                assert row[field][0] <= row[field][1]
        else:
            assert row['paired_delta_ci95'] is None and row['undefined_bootstrap_draws'] is None
        if row['arm'] == 'S' and row['n_sources']:
            assert row['paired_delta'] == 0 and row['paired_delta_ci95'] in (None, [0.0, 0.0])
    receipt = dict(status='VERIFIED_BOUND_SOURCE_SUMMARIES', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=m['kernel_ref'], version=m['version'], submission_commit=m['submission_commit'],
                   result_sha256=sha(path.read_bytes()), score_result=spec['score_result'],
                   tables=len(tables), source_rows=len(result['source_rows']), arms=spec['arms'],
                   local_statistical_execution=False, gate_eligible=False, pareto_claim=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    verify(parser.parse_args().job)
