"""Verify remote paired summaries, complete provenance and cohort coverage."""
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
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for name, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == source.encode()
    for output in manifest['outputs']:
        data = Path(output['path']).read_bytes()
        assert len(data) == output['bytes'] and sha(data) == output['sha256']
    path = folder / 'collected' / manifest['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast'
    for key in ['score_results', 'cohort_baseline', 'numerical_source_hashes', 'source_hashes',
                'canonical_request_sha256', 'split_lock_sha256', 'arms', 'contrasts', 'seed', 'bootstrap_draws']:
        assert result[key] == spec[key]
    assert not any(result[key] for key in ['gate_eligible', 'selection_performed', 'pareto_claim', 'protected_data_used'])
    assert all(result['controls'].values())
    originals = {}
    for pin in spec['score_results'] + [spec['cohort_baseline']]:
        source = Path('outputs/lanes/c3/jobs') / pin['job'] / 'collected' / pin['path']
        assert sha(source.read_bytes()) == pin['sha256']
        original = json.loads(source.read_text())
        assert original['request_sha256'] == pin['request_sha256']
        if pin in spec['score_results']:
            for row in original['rows']:
                key = row['row_id'], row['arm']; assert key not in originals
                originals[key] = (row, pin)
        else:
            assert len(original['rows']) == 336
            baseline_by_row = {row['row_id']: row for row in original['rows'] if row['arm'] == 'S'}
    provenance = {(row['row_id'], row['arm']): row for row in result['original_row_provenance']}
    assert len(provenance) == len(result['original_row_provenance']) == len(originals)
    assert len(originals) == sum(pin['expected_rows'] for pin in spec['score_results'])
    assert provenance.keys() == originals.keys()
    for key, entry in provenance.items():
        row, pin = originals[key]
        assert entry['source_id'] == row['source_id'] and entry['input_job'] == pin['job']
        assert entry['input_result_sha256'] == pin['sha256']
        assert entry['original_request_sha256'] == row['request_sha256']
        assert entry['original_source_hashes'] == row['source_hashes'] == spec['numerical_source_hashes']
        assert entry['original_scorer_binding'] == row['scorer_binding']
        assert result['scorer_bindings'][entry['scorer_binding_sha256']] == row['scorer_binding']
        assert sha(json.dumps(row['scorer_binding'], sort_keys=True).encode()) == entry['scorer_binding_sha256']
        assert entry['candidate_audio_pin'] == row['audio_pins'][row['arm']]
    canonical = {item['row_id']: item for item in spec['canonical_items']}
    comparison = {(entry['row_id'], entry['arm']): entry for entry in result['cohort_pin_comparison']}
    assert len(comparison) == len(result['cohort_pin_comparison']) == 2 * len(canonical)
    assert comparison.keys() == {(row_id, arm) for row_id in canonical for arm in ['C', 'X']}
    for (row_id, arm), entry in comparison.items():
        observed = baseline_by_row[row_id]['audio_pins'][arm]; expected_pin = canonical[row_id]['arms'][arm]
        assert entry['observed_pin'] == observed and entry['canonical_pin'] == expected_pin
        assert entry['file_sha256_and_pcm_identical'] and entry['provenance_rewritten'] is False
        for field in ['sha256', 'pcm_float32_sha256']:
            assert observed[field] == expected_pin[field]
        differences = {field: dict(observed=observed.get(field), canonical=expected_pin.get(field))
                       for field in observed.keys() | expected_pin.keys() if observed.get(field) != expected_pin.get(field)}
        assert entry['differences'] == differences
    table_key = lambda row: (row['candidate'], row['reference'], row['metric'], row['stratum_kind'], row['stratum'])
    tables = {table_key(row): row for row in result['tables']}
    assert len(tables) == len(result['tables'])
    strata = [('all', 'all')] + [(kind, label) for kind, labels in spec['strata'].items() for label in labels]
    expected = set()
    for kind, label in strata:
        metrics = ['mel_ssim', 'mmsnr', 'lsd', 'kl', 'kl_x1000']
        if kind == 'type':
            metrics += [key for key in result['metric_definitions'] if key.startswith('attribute:' + label + ':')]
        for contrast in spec['contrasts']:
            expected.update((contrast['candidate'], contrast['reference'], metric, kind, label) for metric in metrics)
    assert tables.keys() == expected
    source_rows = {}
    for row in result['source_rows']:
        key = table_key(row); assert key in tables
        source_key = key + (row['source_id'],); assert source_key not in source_rows
        source_rows[source_key] = row
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
        assert all(canonical[variant]['source_id'] == row['source_id'] for variant in row['variant_ids'])
    for key, row in tables.items():
        kind, label = row['stratum_kind'], row['stratum']
        eligible = {item['row_id'] for item in canonical.values() if kind == 'all' or
                    (label in item['groups'] if kind == 'group' else label in item['types'] if kind == 'type'
                     else item['vocal_label'] == label)}
        selected = [entry for source_key, entry in source_rows.items() if source_key[:-1] == key]
        valid = [variant for entry in selected for variant in entry['variant_ids']]
        missing = [entry['row_id'] for entry in row['missing']]
        assert len(valid) == len(set(valid)) == row['n_variants'] == row['n_pairs']
        assert len(missing) == len(set(missing)) and not set(valid) & set(missing)
        assert set(valid) | set(missing) == eligible and row['eligible_variants'] == len(eligible)
        assert row['eligible_sources'] == len({canonical[variant]['source_id'] for variant in eligible})
        assert {entry['source_id'] for entry in selected} == set(row['source_ids'])
        assert row['n_sources'] == len(row['source_ids']) == len(selected)
        if row['n_sources'] >= 2:
            assert row['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and row['undefined_bootstrap_draws'] == 0
            for field in ['mean_ci95', 'reference_mean_ci95', 'paired_delta_ci95']:
                assert row[field][0] <= row[field][1]
        else:
            assert row['paired_delta_ci95'] is None and row['undefined_bootstrap_draws'] is None
        if row['candidate'] == row['reference'] and row['n_sources']:
            assert row['paired_delta'] == 0 and row['paired_delta_ci95'] in (None, [0., 0.])
    if spec.get('summary_kind'):
        assert spec['summary_kind'] == result['summary_kind'] == 'POST'
        assert result['cohort_manifest'] == spec['cohort_manifest']
        assert sha(json.dumps(spec['cohort_manifest'], sort_keys=True).encode()) == spec['canonical_request_sha256']
    receipt = dict(status='VERIFIED_BOUND_PAIRED_POST_SUMMARIES' if spec.get('summary_kind') == 'POST' else 'VERIFIED_BOUND_PAIRED_E2_SUMMARIES', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'], submission_commit=manifest['submission_commit'],
                   result_sha256=sha(path.read_bytes()), score_results=spec['score_results'],
                   tables=len(tables), source_rows=len(source_rows), bound_score_rows=len(originals),
                   same_baseline_cohort_rows=336, arms=spec['arms'], contrasts=spec['contrasts'],
                   local_statistical_execution=False, gate_eligible=False, pareto_claim=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({key: value for key, value in receipt.items() if key != 'score_results'}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    verify(parser.parse_args().job)
