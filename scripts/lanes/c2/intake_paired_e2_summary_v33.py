"""Read C3's immutable Kaggle summaries; never recompute statistics locally."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

PIN = '48f1445cd322bae7a1184728ad45b72eafeb5be6'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-paired-e2-summary-fast-r1'
ROOT = Path(__file__).resolve().parents[3]


def main():
    leases = c2_guard()
    manifest = json.loads(read(PIN, FOLDER + '/manifest.json'))
    assert manifest['account'] in leases['leases']['C3']
    assert manifest['status'] == manifest['worker_status'] == 'COMPLETE'
    assert manifest['private_verified'] and manifest['version'] == 1
    script = read(PIN, FOLDER + '/run.py')
    assert sha(script) == manifest['script_sha256']
    package = bundle(script); spec = package['spec']
    for item in manifest['inputs']:
        assert sha(read(PIN, item['ref'])) == item['sha256']
    for path, digest in manifest['source_hashes'].items():
        assert sha(read(PIN, path)) == digest
    for path, text in package['files'].items():
        assert text.encode() == read(PIN, path)
        assert sha(text.encode()) == spec['source_hashes'][path]
        assert text.encode() == read('4c0d09b5cc90cb0fca6251d55ad462f890f3f70e', path)
    raw = read(PIN, FOLDER + '/collected/' + manifest['result_path'])
    assert sha(raw) == '453e7f5d2cb1106443322e6d2de500c3a1e953767090099f439640db26a374ad'
    assert any(x['sha256'] == sha(raw) and x['bytes'] == len(raw) for x in manifest['outputs'])
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast'
    for key in ['score_results', 'cohort_baseline', 'numerical_source_hashes', 'source_hashes',
                'canonical_request_sha256', 'split_lock_sha256', 'arms', 'contrasts', 'seed', 'bootstrap_draws']:
        assert result[key] == spec[key]
    request_raw = (ROOT / 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_bytes()
    request = json.loads(request_raw)
    assert spec['canonical_request_sha256'] == sha(request_raw)
    assert spec['canonical_items'] == request['items'] and spec['arms'] == request['candidate_arms']
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    assert all(result[k] is False for k in ['gate_eligible', 'selection_performed', 'pareto_claim', 'protected_data_used'])
    assert all(result['controls'].values())
    assert len(result['tables']) == 1600 and len(result['source_rows']) == 3020
    assert len(result['original_row_provenance']) == 168
    inputs, provenance = {}, []
    for pin in spec['score_results'] + [spec['cohort_baseline']]:
        folder = 'outputs/lanes/c3/jobs/' + pin['job']
        input_raw = read(PIN, folder + '/collected/' + pin['path'])
        assert sha(input_raw) == pin['sha256']
        data = json.loads(input_raw)
        assert data['request_sha256'] == pin['request_sha256']
        assert data['rows_sha256'] == pin['rows_sha256']
        assert len(data['rows']) == pin['expected_rows']
        inputs[pin['job']] = { (r['row_id'], r['arm']): r for r in data['rows'] }
        if pin == spec['cohort_baseline']:
            continue
        for row in data['rows']:
            provenance.append(dict(row_id=row['row_id'], source_id=row['source_id'], arm=row['arm'],
                input_job=pin['job'], input_result_sha256=pin['sha256'],
                original_request_sha256=row['request_sha256'],
                scorer_binding_sha256=sha(json.dumps(row['scorer_binding'], sort_keys=True).encode()),
                original_scorer_binding=row['scorer_binding'], original_source_hashes=row['source_hashes'],
                candidate_audio_pin=row['audio_pins'][row['arm']]))
    assert result['original_row_provenance'] == provenance
    canonical = {r['row_id']: r for r in request['items']}
    baseline = inputs[spec['cohort_baseline']['job']]
    assert len(result['cohort_pin_comparison']) == 56
    for row in result['cohort_pin_comparison']:
        assert row['observed_pin'] == baseline[(row['row_id'], 'S')]['audio_pins'][row['arm']]
        assert row['canonical_pin'] == canonical[row['row_id']]['arms'][row['arm']]
        for field in ['sha256', 'pcm_float32_sha256']:
            assert row['observed_pin'][field] == row['canonical_pin'][field]
        assert row['file_sha256_and_pcm_identical'] and not row['provenance_rewritten']
    all_sources = {r['source_id'] for r in request['items']}
    for row in result['tables']:
        assert row['n_sources'] == len(row['source_ids'])
        assert set(row['source_ids']) <= all_sources
        assert row['n_pairs'] == row['n_variants']
        assert row['candidate'] in spec['arms'] and row['reference'] in spec['arms']
        assert row['metric'] in result['metric_definitions']
    for row in result['source_rows']:
        assert row['source_id'] in all_sources
        assert all(canonical[x]['source_id'] == row['source_id'] for x in row['variant_ids'])
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1
    assert observed['source_sha256'] == sha(script)
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_C3_PAIRED_E2_SUMMARY_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, job=FOLDER, private_source=observed, result_sha256=sha(raw), result_bytes=len(raw),
                 canonical_request_sha256=sha(request_raw), bootstrap_draws=result['bootstrap_draws'],
                 seed=result['seed'], source_hashes=spec['source_hashes'],
                 tables=len(result['tables']), source_rows=len(result['source_rows']),
                 n_sources=len(all_sources), n_pairs=len(canonical), original_score_rows=168,
                 arms=spec['arms'], contrasts=spec['contrasts'], original_bindings_retained=True,
                 source_membership_verified=True, local_statistical_computation=False,
                 missing_full_endpoints=result['missing_full_endpoints'],
                 uncertainty=result['warning'], selection_performed=False, pareto_claim=False)
    out = ROOT / 'outputs/lanes/c2/scores/paired_e2_fast_summary_v33'
    assert not out.exists(), 'Preserve earlier intake evidence'
    out.mkdir()
    (out / 'result.json').write_bytes(raw)
    (out / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    csv = read(PIN, 'outputs/lanes/c3/summaries/c3-v33-paired-e2-summary-fast-r1.csv')
    (out / 'tables.csv').write_bytes(csv)
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
