"""Verify seven-shard source summaries without recomputing statistics."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.score_cohort_v33 import bind_cohort, read_partitions
from verify_cpu_supplement_v33 import load


def finite(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value)


def defined(row, metric):
    if metric in {'mel_ssim', 'kl', 'kl_x1000'}:
        value = row.get(metric)
    elif metric in {'mmsnr', 'lsd'}:
        item = row.get(metric) or {}
        value = item.get('value') if item.get('status', 'VALID') == 'VALID' else None
    else:
        _, kind, field = metric.split(':')
        item = ((row.get('attributes') or {}).get('metrics') or {}).get(kind) or {}
        value = (item.get('values') or {}).get(field)
    return finite(value)


def validate_tables(spec, result, scored, tables, sources):
    key = lambda r: (r['arm'], r['metric'], r['stratum_kind'], r['stratum'])
    indexed = {(r['row_id'], r['arm']): r for r in scored['rows']}
    refs = {r['row_id']: r for r in scored['rows'] if r['arm'] == 'S'}
    strata = [('all', 'all')] + [(kind, name) for kind, names in spec['strata'].items() for name in names]
    assert len(spec['strata']['type']) == 19 and len(spec['strata']['group']) == 5
    expected = set()
    for kind, label in strata:
        metrics = ['mel_ssim', 'mmsnr', 'lsd', 'kl', 'kl_x1000']
        if kind == 'type':
            fields = (['cosine_abs_error_after', 'euclidean_abs_error_after'] if label in {'xband', 'mic'}
                      else ['rt60_abs_error_after', 'msd_abs_error_after'] if label in {'small', 'big', 'mix', 'real'}
                      else ['abs_error_after'])
            metrics += ['attribute:' + label + ':' + field for field in fields]
        expected.update((arm, metric, kind, label) for arm in spec['arms'] for metric in metrics)
    lookup = {key(r): r for r in tables}
    assert len(lookup) == len(tables) and lookup.keys() == expected
    source_lookup, sources_by_table = {}, defaultdict(list)
    for row in sources:
        source_key = key(row) + (row['source_id'],)
        assert key(row) in lookup and source_key not in source_lookup
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
        assert all(refs[v]['source_id'] == row['source_id'] for v in row['variant_ids'])
        assert all(finite(row[k]) for k in ['mean', 'baseline_mean', 'paired_delta'])
        source_lookup[source_key] = row
        sources_by_table[key(row)].append(row)
    required_plans = set()
    for table_key, row in lookup.items():
        arm, metric, kind, label = table_key
        eligible = {r for r, ref in refs.items() if kind == 'all' or
                    (label in ref['groups'] if kind == 'group' else label in ref['types'] if kind == 'type'
                     else ref['vocal_label'] == label)}
        expected_missing, expected_valid = {}, set()
        for row_id in eligible:
            a, b = defined(indexed[(row_id, arm)], metric), defined(refs[row_id], metric)
            if a and b:
                expected_valid.add(row_id)
            else:
                expected_missing[row_id] = dict(row_id=row_id, candidate_defined=a, baseline_defined=b)
        missing = {r['row_id']: r for r in row['missing']}
        assert len(missing) == len(row['missing']) and missing == expected_missing
        selected = sources_by_table[table_key]
        valid = [v for s in selected for v in s['variant_ids']]
        assert len(valid) == len(set(valid)) and set(valid) == expected_valid
        assert row['eligible_variants'] == len(eligible)
        assert row['eligible_sources'] == len({refs[v]['source_id'] for v in eligible})
        assert row['n_variants'] == row['n_pairs'] == len(valid)
        assert row['n_sources'] == len(selected) == len(row['source_ids'])
        assert row['source_ids'] == sorted({r['source_id'] for r in selected})
        for field in ['mean', 'baseline_mean', 'paired_delta']:
            assert finite(row[field]) if row['n_sources'] else row[field] is None
        if row['n_sources'] >= 2:
            required_plans.add(tuple(row['source_ids']))
            assert row['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and row['undefined_bootstrap_draws'] == 0
            for field in ['mean_ci95', 'baseline_mean_ci95', 'paired_delta_ci95']:
                assert len(row[field]) == 2 and all(map(finite, row[field])) and row[field][0] <= row[field][1]
        else:
            assert row['status'] == ('POINT_ONLY_ONE_SOURCE' if row['n_sources'] else 'NO_VALID_SOURCE_PAIRS')
            assert all(row[field] is None for field in ['mean_ci95', 'baseline_mean_ci95', 'paired_delta_ci95', 'undefined_bootstrap_draws'])
        if arm == 'S' and row['n_sources']:
            assert row['paired_delta'] == 0 and row['paired_delta_ci95'] in (None, [0, 0])
    plans = {tuple(r['source_ids']): r for r in result['source_draw_plans']}
    assert len(plans) == len(result['source_draw_plans']) and plans.keys() == required_plans
    for plan in plans.values():
        assert plan['draws'] == 10000 and len(plan['indices_i64_sha256']) == 64
        int(plan['indices_i64_sha256'], 16)


def verify(job):
    folder, manifest, spec, path, result = load(job)
    for key in ['score_results', 'split_lock_sha256', 'source_hashes', 'arms', 'seed', 'bootstrap_draws',
                'requested_harness_commit', 'numerical_source_hashes']:
        assert result[key] == spec[key]
    assert result['cohort'] == 'DEV_FIT196_offset28' and result['profile'] == 'fast'
    assert (result['n_sources'], result['n_pairs'], result['bound_score_rows']) == (28, 196, 2352)
    assert spec['seed'] == 20261120 and spec['bootstrap_draws'] == 10000
    assert not any(result[k] for k in ['selection_performed', 'pareto_claim', 'gate_eligible', 'protected_data_used'])
    assert all(result['controls'].values())
    originals = []
    for pin in spec['score_results']:
        original_path = Path('outputs/lanes/c3/jobs') / pin['job'] / 'collected' / pin['path']
        raw = original_path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['sha256']
        proof = json.loads((Path('outputs/lanes/c3/provenance') / (pin['job'] + '_verified.json')).read_text())
        assert proof['status'] == 'VERIFIED_BOUND_SCORE_ROWS' and proof['result_sha256'] == pin['sha256']
        assert proof['kernel_ref'] == pin['kernel_ref'] and proof['submission_commit'] == pin['submission_commit']
        originals.append(json.loads(raw))
    scored, expected_origins = bind_cohort(spec, originals)
    assert result['input_rows_sha256'] == scored['rows_sha256']
    tables, source_rows, origins = read_partitions(path.parent, result)
    assert origins == expected_origins
    validate_tables(spec, result, scored, tables, source_rows)
    receipt = dict(status='VERIFIED_BOUND_COHORT_SUMMARY', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                   submission_commit=manifest['submission_commit'], result_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                   n_sources=28, n_pairs=196, bound_score_rows=2352, tables=len(tables), source_rows=len(source_rows),
                   score_results=spec['score_results'], bootstrap_draws=10000, seed=20261120,
                   local_statistical_execution=False, gate_eligible=False, pareto_claim=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); verify(parser.parse_args().job)
