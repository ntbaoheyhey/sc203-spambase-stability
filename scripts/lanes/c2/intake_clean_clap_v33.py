"""Verify C3 clean-reference CLAP metadata; never evaluate vectors locally."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
PIN = '02b035a9cdb0ab8efd591b2548b571426b2616d2'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-clean-clap-r1'


def main():
    leases = c2_guard()
    manifest = json.loads(read(PIN, FOLDER + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    assert manifest['account'] in leases['leases']['C3']
    kernel = json.loads(read(PIN, FOLDER + '/kernel-metadata.json'))
    assert kernel['is_private'] and not kernel['enable_gpu']
    script = read(PIN, FOLDER + '/run.py')
    assert sha(script) == manifest['script_sha256']
    assert script == read(manifest['submission_commit'], FOLDER + '/run.py')
    payload = bundle(script); spec = payload['spec']
    for path, text in payload['files'].items():
        assert text.encode() == read(spec['code_commit'], path)
        assert sha(text.encode()) == spec['source_hashes'][path]
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    raw = read(PIN, FOLDER + '/collected/' + manifest['result_path'])
    result = json.loads(raw)
    producer_proof = json.loads(read(PIN, 'outputs/lanes/c3/provenance/c3-v33-clean-clap-r1_verified.json'))
    assert sha(raw) == producer_proof['result_sha256']
    assert result['status'] == 'COMPLETE' and not result['failures'] and not result['gate_eligible']
    for key in ['reference_result', 'source_hashes', 'numerical_source_hashes', 'split_lock_sha256']:
        assert result[key] == spec[key]
    assert result['runtime']['device'] == 'cpu' and result['pq_calls'] == result['gpu_calls'] == 0
    assert result['model_calls'] == 8 and result['n_sources'] == result['n_sources_requested'] == 4
    reference_raw = (ROOT / 'outputs/lanes/c2/scores/reference_full_join_v33/main_result.json').read_bytes()
    assert sha(reference_raw) == spec['reference_result']['sha256']
    reference = json.loads(reference_raw)
    assert reference['request_sha256'] == spec['reference_request_sha256']
    assert reference['split_lock_sha256'] == result['split_lock_sha256']
    references = {(row['row_id'], row['arm']): row for row in reference['rows']}
    canonical = {row['row_id']: row for row in json.loads((ROOT /
        'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_text())['items']}
    items = {item['source_id']: item for item in spec['items']}
    rows = {row['source_id']: row for row in result['rows']}
    assert len(rows) == len(result['rows']) == len(items) == 4 and rows.keys() == items.keys()
    assert sha(''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()) == result['rows_sha256']
    repeats = []
    for source, row in rows.items():
        item = items[source]; anchor = row['anchor']; original = references[(row['row_id'], 'S')]
        assert row['row_id'] == item['row_id'] and row['clean_pin'] == item['arms']['C']
        assert row['clean_pcm_sha256'] == item['arms']['C']['pcm_float32_sha256']
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100 and not row['gate_eligible']
        assert row['scorer_binding'] == result['scorer_binding'] == original['scorer_binding']
        assert row['clap_recipe'] == original['clap_recipe']
        for key in ['sha256', 'pcm_float32_sha256']:
            assert row['clean_pin'][key] == canonical[row['row_id']]['arms']['C'][key]
        assert row['clean_pin'] == original['audio_pins']['C']
        assert anchor['arm'] == 'S' and anchor['audio_pin'] == item['arms']['S'] == original['audio_pins']['S']
        assert anchor['pcm_sha256'] == original['audio_pins']['S']['pcm_float32_sha256']
        assert anchor['result_sha256'] == sha(reference_raw)
        for vector in [row['embedding'], anchor['observed_embedding'], original['clap_embedding']]:
            assert len(vector) == 512 and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                             and math.isfinite(v) for v in vector)
        assert anchor['exact_embedding'] is (anchor['observed_embedding'] == original['clap_embedding'])
        for path, digest in result['numerical_source_hashes'].items():
            assert sha(read(PIN, path)) == digest == original['source_hashes'][path]
        repeats.append(dict(source_id=source, row_id=row['row_id'], exact_embedding=anchor['exact_embedding'],
                            maximum_absolute_delta_reported_by_kaggle=anchor['maximum_absolute_delta']))
    assert result['anchor_all_exact'] is False and repeats == producer_proof['anchor_repeats']
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == sha(script)
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_C3_CLEAN_CLAP_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, result_sha256=sha(raw), source_sha256=sha(script), private_source=observed,
                 submission_commit=manifest['submission_commit'], n_sources=4, embedding_dimension=512,
                 model_calls_on_kaggle_cpu=8, gpu_calls=0, anchor_repeats=repeats,
                 original_reference_result_sha256=sha(reference_raw), same_E2_clean_cohort_verified=True,
                 local_audio_reads=False, local_vector_evaluation=False, local_statistical_computation=False,
                 separate_rows_file_downloaded=False, fad_computed=False, gate_eligible=False,
                 scope='Clean C1 CLAP references; anchor repeat differences retained; no FAD or numerical parity claim')
    out = ROOT / 'outputs/lanes/c2/scores/clean_clap_v33'
    assert not out.exists(); out.mkdir()
    (out / 'result.json').write_bytes(raw)
    (out / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
