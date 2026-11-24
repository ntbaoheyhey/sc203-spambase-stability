"""Review the immutable D3 union, source pins and proposed bounds; no compute."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pin', required=True)
    args = parser.parse_args()
    check_local(ROOT)
    read = lambda pin, name: subprocess.check_output(['git', 'show', pin + ':' + name])
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    plan_path = 'outputs/lanes/c3/provenance/d3_bounded_plan_v33.json'
    plan_raw = read(args.pin, plan_path)
    plan = json.loads(plan_raw)
    raw = read(args.pin, plan['request_path'])
    assert sha(raw) == plan['request_sha256']
    request = json.loads(raw)
    assert plan['original_requests'] == request['original_request_bindings'] == request['renderer']['original_requests']
    items, origins = [], {}
    for binding in plan['original_requests']:
        original_raw = read(binding['c4_commit'], binding['c4_request_path'])
        assert original_raw == Path(binding['c4_request_path']).read_bytes()
        assert sha(original_raw) == binding['c4_request_sha256']
        transport_raw = read(args.pin, binding['c3_request_path'])
        assert sha(transport_raw) == binding['c3_request_sha256']
        original, transport = json.loads(original_raw), json.loads(transport_raw)
        assert original['items'] == transport['items']
        assert original['renderer'] == transport['renderer'] == binding['renderer']
        for key in ('candidate_arms', 'split_lock_sha256', 'requested_harness_commit', 'support'):
            assert original[key] == transport[key] == request[key]
        assert binding['ordered_row_ids'] == [r['row_id'] for r in original['items']]
        items.extend(original['items'])
        for item in original['items']:
            assert item['row_id'] not in origins
            origins[item['row_id']] = {k: binding[k] for k in ('c3_request_sha256', 'c4_request_sha256')}
    assert request['items'] == items and request['source_item_origins'] == origins
    assert len(items) == plan['n_pairs'] == 14
    assert {r['source_id'] for r in items} == {'1492585', '1683638'} and plan['n_sources'] == 2
    assert request['candidate_arms'] == plan['candidate_arms'] == ['S', 'SEP_SM', 'SEP_SM_V']
    assert request['split'] == 'DEV_FIT' and request['gate_eligible'] is False
    assert plan['main_rows'] == plan['vocal_rows'] == 42
    assert plan['main_harness_commit'] == request['requested_harness_commit'] == 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
    vocal = json.loads(Path('outputs/lanes/c4/inputs/v33/d3_c3_vocal_metric_pin.json').read_text())
    assert plan['vocal_extractor_commit'] == vocal['c3_commit']
    assert plan['vocal_extractor_sha256'] == vocal['c3_file_sha256'] == sha(read(vocal['c3_commit'], vocal['c3_path']))
    assert plan['component_timeout_seconds'] == {'main': 2700, 'vocal': 600}
    assert plan['worker_deadline_seconds'] == 3300 and plan['server_timeout_seconds'] == 3600
    assert plan['allocated_gpu_count'] == 2 and plan['proposed_reserved_gpu_hours'] == 2
    assert plan['approved_remaining_d3_gpu_hours'] is None
    assert all(plan[k] is False for k in ('submission_authorized', 'dedicated_reservation_observed',
        'borrow_c2_reservation', 'automatic_retry', 'failure_refund_allowed', 'local_statistical_execution'))
    for timing in plan['measured_worker_timings']:
        result_raw = read(args.pin, timing['result_path'])
        assert sha(result_raw) == timing['result_sha256']
        assert json.loads(result_raw)['wall_s'] == timing['worker_wall_seconds']
    audit = plan['cpu_union_audit']
    folder = 'outputs/lanes/c3/jobs/' + audit['job'] + '/'
    manifest = json.loads(read(args.pin, folder + 'manifest.json'))
    assert manifest['status'] == 'PREPARED'
    assert sha(read(args.pin, folder + 'run.py')) == audit['script_sha256'] == manifest['script_sha256']
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=args.pin,
        plan_path=plan_path, plan_sha256=sha(plan_raw), request_path=plan['request_path'],
        request_sha256=sha(raw), original_request_bindings=plan['original_requests'],
        n_sources=2, n_pairs=14, main_rows=42, vocal_rows=42, original_items_and_order_preserved=True,
        vocal_pin_matches=True, measured_timing_bindings_verified=3, proposed_plan=plan,
        plan_metadata_verified=True, cpu_audit_outcome_verified=False,
        dedicated_budget_approved=False, final_gpu_package_reviewed=False, submission_authorized=False,
        local_audio_reads=0, local_model_calls=0, local_metrics_or_statistics=False,
        scope='Prospective bounded D3 plan review only; C1 reservation and immutable audit/final package remain required')
    destination = Path('outputs/lanes/c4/provenance/d3_bounded_plan_review_v33.json')
    assert not destination.exists(), 'Preserve prior evidence'
    destination.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ('c3_commit', 'request_sha256', 'n_pairs', 'main_rows',
        'vocal_rows', 'plan_metadata_verified', 'submission_authorized')}))


if __name__ == '__main__':
    main()
