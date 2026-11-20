"""Verify the existing X/S/Cv main-vocal join without evaluating audio."""
import copy
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

PIN = '9341d1e9207d863fb6f4eb5b2a2cc5c867a85038'
JOIN = 'outputs/lanes/c3/joins/reference28_full_vocal_v33'
ROOT = Path(__file__).resolve().parents[3]


def main():
    leases = c2_guard()
    join_raw = read(PIN, JOIN + '/result.json'); join = json.loads(join_raw)
    rows_raw = read(PIN, JOIN + '/rows.jsonl')
    joined = [json.loads(line) for line in rows_raw.splitlines()]
    assert join['status'] == 'VERIFIED_METADATA_JOIN'
    assert sha(rows_raw) == join['rows_sha256'] and len(joined) == join['n_rows'] == 84
    assert join['n_sources'] == 4 and join['candidate_arms'] == ['X', 'S', 'Cv_FLOAT']
    assert not join['gate_eligible'] and not join['numerical_recomputation']
    assert join['distribution_fad_status'] == 'MISSING_CLEAN_REFERENCE_EMBEDDINGS'
    canonical = {row['row_id']: row for row in json.loads((ROOT /
                 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_text())['items']}
    expected = {(row_id, arm) for row_id in canonical for arm in join['candidate_arms']}
    components, observations, raw_components = {}, {}, {}
    for name in ['main', 'vocal']:
        pin = join[name]; folder = 'outputs/lanes/c3/jobs/' + pin['job']
        manifest = json.loads(read(PIN, folder + '/manifest.json'))
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        assert manifest['account'] in leases['leases']['C3'] and manifest['version'] == 1
        script = read(PIN, folder + '/run.py'); spec = bundle(script)['spec']
        assert sha(script) == manifest['script_sha256']
        assert read(manifest['submission_commit'], folder + '/run.py') == script
        raw = read(PIN, pin['result_path']); result = json.loads(raw)
        assert sha(raw) == pin['result_sha256']
        assert result['request_sha256'] == pin['request_sha256'] == spec['request_sha256']
        assert result['split_lock_sha256'] == join['split_lock_sha256']
        assert result['status'] == 'COMPLETE' and not result['failures'] and not result['gate_eligible']
        serial = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
        assert sha(serial) == result['rows_sha256'] == pin['rows_sha256']
        proof = json.loads(read(PIN, pin['proof_path']))
        assert sha(read(PIN, pin['proof_path'])) == pin['proof_sha256']
        assert proof['result_sha256'] == sha(raw) and proof['submission_commit'] == manifest['submission_commit']
        indexed = {(row['row_id'], row['arm']): row for row in result['rows']}
        assert len(indexed) == len(result['rows']) == 84 and set(indexed) == expected
        items = {item['row_id']: item for item in spec['items']}
        for row in result['rows']:
            item = items[row['row_id']]
            assert row['request_sha256'] == pin['request_sha256']
            assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
            assert row['source_hashes'] == spec['source_hashes']
            assert row['split'] == 'DEV_FIT' and row['score_support'] == [0, 1320960]
            for key in ['source_id', 'types', 'groups', 'vocal_label']:
                assert row[key] == canonical[row['row_id']][key]
            for arm in ['C', 'X']:
                for key in ['sha256', 'pcm_float32_sha256']:
                    assert row['audio_pins'][arm][key] == canonical[row['row_id']]['arms'][arm][key]
            for path, digest in row['source_hashes'].items():
                assert sha(read(PIN, path)) == digest
        api = authenticate(manifest['account'])
        observed = metadata(api, 'kernel', manifest['kernel_ref'])
        assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == sha(script)
        assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
        components[name] = indexed; observations[name] = observed; raw_components[name] = raw
    for row in joined:
        key = (row['row_id'], row['arm'])
        main_row, vocal = components['main'][key], components['vocal'][key]
        for field in ['source_id', 'row_id', 'arm', 'types', 'groups', 'vocal_label', 'score_support',
                      'audio_pins', 'reference_record', 'split', 'split_lock_sha256']:
            assert main_row[field] == vocal[field]
        expected_row = copy.deepcopy(main_row)
        expected_row['original_main_vocal'] = expected_row['vocal']
        expected_row['vocal'] = copy.deepcopy(vocal['vocal'])
        expected_row['component_provenance'] = dict(
            main=dict(join['main'], source_hashes=main_row['source_hashes']),
            vocal=dict(join['vocal'], source_hashes=vocal['source_hashes']))
        expected_row['coverage_status'] = 'MAIN_AND_VOCAL_JOINED_DISTRIBUTION_FAD_PENDING'
        expected_row['distribution_fad'] = dict(status='MISSING_CLEAN_REFERENCE_EMBEDDINGS', value=None,
                                               recipe=main_row['clap_recipe'])
        assert row == expected_row
        assert row['vocal']['reference_kind'] == 'separator_pseudo_reference'
        assert main_row['alignment'] == 'raw' and main_row['gain_fit'] is False
    proof = dict(status='VERIFIED_REFERENCE_FULL_VOCAL_JOIN_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, join_result_sha256=sha(join_raw), joined_rows_sha256=sha(rows_raw),
                 components={'main': join['main'], 'vocal': join['vocal']}, private_sources=observations,
                 n_sources=4, n_pairs=28, n_rows=84, arms=join['candidate_arms'],
                 all_measured_values_preserved=True, same_E2_cohort_C_X_verified=True,
                 local_numerical_computation=False, local_audio_or_latent_read=False,
                 missing_endpoints=['whole-functional FAD'],
                 scope='Existing reference main/vocal raw rows only; no new aggregation, selection or efficacy verdict')
    out = ROOT / 'outputs/lanes/c2/scores/reference_full_join_v33'
    assert not out.exists(); out.mkdir()
    (out / 'result.json').write_bytes(join_raw); (out / 'rows.jsonl').write_bytes(rows_raw)
    for name, raw in raw_components.items():
        (out / (name + '_result.json')).write_bytes(raw)
    (out / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({k: v for k, v in proof.items() if k != 'components'}, indent=2))


if __name__ == '__main__':
    main()
