"""Verify immutable baseline summaries and cohort bindings, without statistics."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
CONFIGS = [
    ('71551e21e2c2bda6c34bf3c35198a647b239cd80', 'c3-v33-blend-m1-summary-fast-r1',
     '0fb737f4430b3fa8012cc01b62a22f204bdc6e02682181ea9b82bf89b712e4b4', 1920, 3624, 336, 'blend_m1_fast_summary_v33'),
    ('c1735e80fc69d4c74308a933b4131934afdfaf6b', 'c3-v33-post-summary-fast-r1',
     '4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d', 320, 604, 56, 'post_fast_summary_v33')]


def intake(pin, job, expected_hash, table_count, source_count, row_count, name):
    leases = c2_guard()
    destination = ROOT / 'outputs/lanes/c2/scores' / name
    assert not destination.exists(), 'Preserve prior intake'
    folder = 'outputs/lanes/c3/jobs/' + job
    manifest = json.loads(read(pin, folder + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    assert manifest['account'] in leases['leases']['C3']
    script = read(pin, folder + '/run.py')
    assert sha(script) == manifest['script_sha256']
    assert script == read(manifest['submission_commit'], folder + '/run.py')
    package = bundle(script)
    spec = package['spec']
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    for path, text in package['files'].items():
        assert text.encode() == read(spec['code_commit'], path)
        assert sha(text.encode()) == spec['source_hashes'][path]
    raw = read(pin, folder + '/collected/' + manifest['result_path'])
    assert sha(raw) == expected_hash
    outputs = {entry['path']: entry['sha256'] for entry in manifest['outputs']}
    assert outputs[folder + '/collected/' + manifest['result_path']] == sha(raw)
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast'
    assert result['seed'] == spec['seed'] == 20261120
    assert result['bootstrap_draws'] == spec['bootstrap_draws'] == 10000
    for key in ['source_hashes', 'split_lock_sha256', 'arms']:
        assert result[key] == spec[key]
    assert all(result['controls'].values())
    assert all(result[key] is False for key in ['selection_performed', 'pareto_claim', 'gate_eligible', 'protected_data_used'])
    request = json.loads((ROOT / 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_text())
    canonical = {item['row_id']: item for item in request['items']}
    assert result['split_lock_sha256'] == request['split_lock_sha256']
    paired = 'score_results' in spec
    score_pins = spec['score_results'] if paired else [spec['score_result']]
    assert result['score_results' if paired else 'score_result'] == (score_pins if paired else score_pins[0])
    observed, provenance, score_bindings = {}, [], []
    for source in score_pins:
        score_folder = 'outputs/lanes/c3/jobs/' + source['job']
        score_raw = read(pin, score_folder + '/collected/' + source['path'])
        assert sha(score_raw) == source['sha256']
        scored = json.loads(score_raw)
        assert scored['status'] == 'COMPLETE' and scored['profile'] == 'fast' and not scored['failures']
        serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in scored['rows']).encode()
        assert sha(serialized) == scored['rows_sha256']
        if paired:
            assert len(scored['rows']) == source['expected_rows']
            assert scored['request_sha256'] == source['request_sha256']
            assert scored['rows_sha256'] == source['rows_sha256']
        else:
            assert scored['rows_sha256'] == result['input_rows_sha256']
        for row in scored['rows']:
            identity = (row['row_id'], row['arm'])
            assert identity not in observed
            observed[identity] = row
            item = canonical[row['row_id']]
            for key in ['source_id', 'split', 'groups', 'types', 'vocal_label']:
                assert row[key] == item[key]
            for arm in ['C', 'X']:
                for key in ['sha256', 'pcm_float32_sha256']:
                    assert row['audio_pins'][arm][key] == item['arms'][arm][key]
            assert row['score_support'] == [0, 1320960] and row['alignment'] == 'raw' and row['gain_fit'] is False
            assert row['request_sha256'] == scored['request_sha256'] and not row['gate_eligible']
            if paired:
                provenance.append(dict(row_id=row['row_id'], source_id=row['source_id'], arm=row['arm'],
                    input_job=source['job'], input_result_sha256=source['sha256'],
                    original_request_sha256=row['request_sha256'],
                    scorer_binding_sha256=sha(json.dumps(row['scorer_binding'], sort_keys=True).encode()),
                    original_scorer_binding=row['scorer_binding'], original_source_hashes=row['source_hashes'],
                    candidate_audio_pin=row['audio_pins'][row['arm']]))
        score_bindings.append(dict(job=source['job'], result_sha256=sha(score_raw), rows=len(scored['rows'])))
    assert len(observed) == row_count
    assert set(observed) == {(row_id, arm) for row_id in canonical for arm in spec['arms']}
    if paired:
        assert result['original_row_provenance'] == provenance
        for key in ['contrasts', 'canonical_items', 'cohort_manifest']:
            if key in result:
                assert result[key] == spec[key]
    assert len(result['tables']) == table_count and len(result['source_rows']) == source_count
    fields = ['candidate', 'reference'] if paired else ['arm']
    fields += ['metric', 'stratum_kind', 'stratum']
    identity = lambda row: tuple(row[key] for key in fields)
    tables = {identity(row): row for row in result['tables']}
    assert len(tables) == table_count
    grouped = {key: [] for key in tables}
    for row in result['source_rows']:
        table = tables[identity(row)]
        assert row['source_id'] in table['source_ids']
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
        assert all(canonical[variant]['source_id'] == row['source_id'] for variant in row['variant_ids'])
        grouped[identity(row)].append(row)
    for key, row in tables.items():
        assert row['n_sources'] == len(set(row['source_ids'])) == len(row['source_ids']) == len(grouped[key])
        assert row['n_variants'] == sum(len(source['variant_ids']) for source in grouped[key])
        assert row['n_variants'] + len(row['missing']) == row['eligible_variants']
        assert row['n_sources'] <= 4 and row['eligible_variants'] <= 28
        if row['n_sources'] >= 2:
            assert row['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and row['undefined_bootstrap_draws'] == 0
        else:
            assert row['paired_delta_ci95'] is None
    api = authenticate(manifest['account'])
    live = metadata(api, 'kernel', manifest['kernel_ref'])
    assert live['private'] and live['version'] == 1 and live['source_sha256'] == sha(script)
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_BASELINE_SUMMARY_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
        c3_pin=pin, job=job, result_sha256=sha(raw), private_source=live, n_sources=4, n_pairs=28,
        tables=table_count, source_rows=source_count, original_score_rows=row_count,
        source_bindings=score_bindings, arms=spec['arms'], bootstrap_draws=10000, seed=20261120,
        same_E2_C_X_cohort=True, original_values_preserved=True, local_statistical_computation=False,
        selection_performed=False, pareto_claim=False, gate_eligible=False,
        missing_full_endpoints=result['missing_full_endpoints'],
        warning=result.get('warning', result.get('small_n_warning')))
    destination.mkdir()
    (destination / 'result.json').write_bytes(raw)
    (destination / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof), flush=True)


if __name__ == '__main__':
    for config in CONFIGS:
        intake(*config)
