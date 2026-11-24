"""Join already measured main/vocal rows by exact metadata; no calculations."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_result(job, proof_status):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] is True
    path = folder / 'collected' / manifest['result_path']
    raw = path.read_bytes()
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert proof['status'] == proof_status and proof['result_sha256'] == sha(raw)
    assert proof['kernel_ref'] == manifest['kernel_ref'] and proof['version'] == manifest['version']
    assert proof['submission_commit'] == manifest['submission_commit']
    output = next(pin for pin in manifest['outputs'] if pin['path'] == str(path))
    assert output['sha256'] == sha(raw) and output['bytes'] == len(raw)
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and not result['failures']
    serial = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
    assert sha(serial) == result['rows_sha256']
    pin = dict(job=job, kernel_ref=manifest['kernel_ref'], version=manifest['version'],
               submission_commit=manifest['submission_commit'], result_path=str(path),
               result_sha256=sha(raw), rows_sha256=result['rows_sha256'],
               request_sha256=result['request_sha256'], proof_path=str(proof_path),
               proof_sha256=sha(proof_path.read_bytes()))
    return result, pin


def join_rows(main, vocal, main_pin, vocal_pin):
    assert main['profile'] == 'full'
    assert main['gate_eligible'] is False and vocal['gate_eligible'] is False
    assert main['split_lock_sha256'] == vocal['split_lock_sha256']
    keys = lambda result: [(row['row_id'], row['arm']) for row in result['rows']]
    main_keys, vocal_keys = keys(main), keys(vocal)
    assert len(set(main_keys)) == len(main_keys) and len(set(vocal_keys)) == len(vocal_keys)
    assert set(main_keys) == set(vocal_keys), 'Incomplete component coverage'
    assert len(main_keys) == main['n_score_rows'] == main['n_score_rows_requested']
    assert len(vocal_keys) == vocal['n_score_rows'] == vocal['n_score_rows_requested']
    vocal_rows = dict(zip(vocal_keys, vocal['rows']))
    exact_fields = ['source_id', 'row_id', 'arm', 'types', 'groups', 'vocal_label',
                    'score_support', 'audio_pins', 'reference_record', 'split', 'split_lock_sha256']
    joined = []
    for row in main['rows']:
        supplement = vocal_rows[(row['row_id'], row['arm'])]
        for field in exact_fields:
            assert row[field] == supplement[field], 'Component identity mismatch: ' + field
        assert row['split'] == 'DEV_FIT' and row['score_support'] == [0, 1320960]
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert row['request_sha256'] == main_pin['request_sha256']
        assert supplement['request_sha256'] == vocal_pin['request_sha256']
        assert supplement['separate_process_from_pq_clap'] is True
        assert supplement['vocal']['reference_kind'] == 'separator_pseudo_reference'
        assert supplement['vocal']['separation_support'] == row['score_support']
        assert supplement['source_hashes'] == vocal['source_hashes']
        value = copy.deepcopy(row)
        value['original_main_vocal'] = value['vocal']
        value['vocal'] = copy.deepcopy(supplement['vocal'])
        value['component_provenance'] = dict(
            main=dict(main_pin, source_hashes=row['source_hashes']),
            vocal=dict(vocal_pin, source_hashes=supplement['source_hashes']))
        value['coverage_status'] = 'MAIN_AND_VOCAL_JOINED_DISTRIBUTION_FAD_PENDING'
        value['distribution_fad'] = dict(status='MISSING_CLEAN_REFERENCE_EMBEDDINGS', value=None,
                                        recipe=row['clap_recipe'])
        value['gate_eligible'] = False
        joined.append(value)
    return joined


def main(args):
    from guard_c3 import guard
    guard()
    full, full_pin = read_result(args.main_job, 'VERIFIED_BOUND_SCORE_ROWS')
    vocal, vocal_pin = read_result(args.vocal_job, 'VERIFIED_BOUND_VOCAL_ROWS')
    rows = join_rows(full, vocal, full_pin, vocal_pin)
    folder = Path('outputs/lanes/c3/joins') / args.name
    assert args.name and '/' not in args.name and args.name not in {'.', '..'}
    folder.mkdir(parents=True, exist_ok=False)
    raw = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
    (folder / 'rows.jsonl').write_bytes(raw)
    result = dict(status='VERIFIED_METADATA_JOIN', created_utc=datetime.now(timezone.utc).isoformat(),
                  main=full_pin, vocal=vocal_pin, split_lock_sha256=full['split_lock_sha256'],
                  n_rows=len(rows), n_sources=full['n_sources'],
                  candidate_arms=full['candidate_arms'], rows_sha256=sha(raw),
                  distribution_fad_status='MISSING_CLEAN_REFERENCE_EMBEDDINGS',
                  numerical_recomputation=False, local_audio_or_tensor_read=False, gate_eligible=False,
                  scope='Exact identity join of existing main and pseudo-reference vocal scores; no gate or full-harness certification')
    (folder / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--main-job', default='c3-v33-reference28-full-r3')
    parser.add_argument('--vocal-job', default='c3-v33-reference28-vocal-r2')
    parser.add_argument('--name', required=True)
    main(parser.parse_args())
