"""Read exact E2 full/vocal evidence; preserve partial coverage without scoring."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
APPROVED = 'bdcb0b4f07a2685a271ec6e655672b72bb222414'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-e2-full-vocal-r1'
REF = 'vanthinhh/sc203-c3-v33-e2-full-vocal-r1'
COMPONENT_ROOTS = {'main': 'c3-v33-devfit-scores', 'vocal': 'c3-v33-vocal'}


def verify_rows(rows, spec, component):
    """Identity and representation checks only; never transform measured values."""
    assert component in COMPONENT_ROOTS
    items = {item['row_id']: item for item in spec['items']}
    assert len(items) == len(spec['items'])
    expected = {(row_id, arm) for row_id in items for arm in spec['candidate_arms']}
    seen = set()
    for row in rows:
        identity = (row['row_id'], row['arm'])
        assert identity in expected and identity not in seen, 'Unexpected or duplicate score row'
        seen.add(identity)
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for field in ['source_id', 'split', 'types', 'groups', 'vocal_label']:
            assert row[field] == item[field]
        assert row['split'] == 'DEV_FIT' and row['gate_eligible'] is False
        assert row['request_sha256'] == spec['request_sha256']
        assert row['split_lock_sha256'] == spec['split_lock_sha256']
        assert row['source_hashes'] == spec['source_hashes']
        assert row['score_support'] == [0, 1320960]
        if component == 'main':
            assert row['profile'] == 'full' and row['sample_rate'] == 44100
            assert row['alignment'] == 'raw' and row['gain_fit'] is False
            assert row['vocal']['status'] == 'MISSING_PINNED_SEPARATOR'
            assert row['coverage_status'] == 'FULL_INCOMPLETE'
            assert row['clap_recipe'] == 'C1_music_audioset_epoch15; separate from MSR_FAD_CLAP'
        else:
            assert row['separate_process_from_pq_clap'] is True
            assert row['vocal']['pin'] == spec['vocal_pin']
            assert row['vocal']['reference_kind'] == 'separator_pseudo_reference'
            assert row['vocal']['separation_support'] == [0, 1320960]
    return seen, expected


def verify_component(result, spec, component):
    assert result['status'] in {'COMPLETE', 'PARTIAL_CHECKPOINT'}
    assert result['gate_eligible'] is False
    assert result['request_sha256'] == spec['request_sha256']
    assert result['split_lock_sha256'] == spec['split_lock_sha256']
    rows = result['rows']
    seen, expected = verify_rows(rows, spec, component)
    assert result['n_score_rows'] == len(rows)
    assert result['n_score_rows_requested'] == len(expected)
    encoded = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
    assert result['rows_sha256'] == (sha(encoded) if rows else None)
    for failure in result['failures']:
        assert failure['row_id'] in {item['row_id'] for item in spec['items']}
    if result['status'] == 'COMPLETE':
        assert not result['failures'] and seen == expected, 'Incomplete rows cannot be COMPLETE'
    if component == 'main':
        assert result['profile'] == 'full' and result['candidate_arms'] == spec['candidate_arms']
        assert result['n_pairs_requested'] == len(spec['items'])
        assert result['n_sources'] == len({row['source_id'] for row in rows})
    else:
        assert result['source_hashes'] == spec['source_hashes']
        assert result['vocal_pin_sha256'] == spec['vocal_pin_sha256']
        assert result['pq_clap_model_calls'] == 0
    return dict(worker_status=result['status'], observed_rows=len(seen), requested_rows=len(expected),
                missing_identities=[list(key) for key in sorted(expected - seen)],
                failures=result['failures'], rows_sha256=result['rows_sha256'],
                row_set_complete=seen == expected, source_ids=sorted({row['source_id'] for row in rows}))


def verify(pin):
    leases = c2_guard()
    manifest = json.loads(read(pin, FOLDER + '/manifest.json'))
    assert manifest['status'] in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}
    assert manifest['version'] == 1 and manifest['private_verified']
    assert manifest['account'] in leases['leases']['C3'] and manifest['kernel_ref'] == REF
    script = read(pin, FOLDER + '/run.py')
    assert script == read(APPROVED, FOLDER + '/run.py')
    assert script == read(manifest['submission_commit'], FOLDER + '/run.py')
    assert sha(script) == manifest['script_sha256'] == '9e0349cd50629d508e3acf3aaece07dd9664bce7cb211dda393193b06bc224b9'
    package = bundle(script); spec = package['spec']
    for path, content in package['files'].items():
        assert content.encode() == read(APPROVED, path)
        assert sha(content.encode()) == spec['source_hashes'][path]
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    request_raw = (ROOT / 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_bytes()
    request = json.loads(request_raw)
    assert sha(request_raw) == spec['request_sha256'] == 'e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d'
    for key in ['items', 'candidate_arms', 'renderer_provenance_by_arm', 'paired_request_origins']:
        assert spec[key] == request[key]
        assert all(component[key] == request[key] for component in spec['components'].values())
    outputs = {entry['path']: entry['sha256'] for entry in manifest['outputs']}
    assert len(outputs) == len(manifest['outputs'])
    api = authenticate(manifest['account'])
    live = metadata(api, 'kernel', REF)
    assert live['private'] and live['version'] == 1 and live['source_sha256'] == sha(script)
    originals = {}

    def collect(relative, name):
        path = FOLDER + '/collected/' + relative
        raw = read(pin, path)
        assert len(raw) < 5_000_000 and sha(raw) == outputs[path]
        assert remote_result(api, REF, relative, sha(raw)) == raw
        originals[name] = raw
        return json.loads(raw), sha(raw)

    parent, parent_sha = collect(manifest['result_path'], 'parent_result.json')
    assert parent['status'] in {'COMPLETE_COMPONENT_RUNS', 'PARTIAL_CHECKPOINT'}
    for key in ['request_sha256', 'split_lock_sha256', 'source_hashes', 'gpu_budget',
                'component_timeout_seconds', 'worker_deadline_seconds']:
        assert parent[key] == spec[key]
    assert not any(parent[key] for key in ['gate_eligible', 'score_join_applied', 'full_certification'])
    assert parent['numerical_sources_unchanged'] is True
    expected_count = len(spec['items']) * len(spec['candidate_arms'])
    assert parent['expected_rows_per_component'] == expected_count == 168
    hardware, hardware_sha = collect('c3-v33-full-vocal/physical-gpus.json', 'physical-gpus.json')
    assert hardware == parent['physical_gpu_inventory']
    if hardware['status'] == 'PASS':
        assert hardware['physical_gpu_count'] == len(hardware['devices']) == 2
        assert len({device['index'] for device in hardware['devices']}) == 2
        assert all(device['model'] in {'Tesla T4', 'NVIDIA T4'} for device in hardware['devices'])
    reports = {row['component']: row for row in parent['components']}
    assert len(reports) == len(parent['components']) and set(reports) <= set(COMPONENT_ROOTS)
    proofs, rows_by_component = {}, {}
    for name, result_root in COMPONENT_ROOTS.items():
        report = reports.get(name)
        relative = 'c3-v33-full-vocal/' + name + '/' + result_root + '/result.json'
        if FOLDER + '/collected/' + relative not in outputs:
            proofs[name] = dict(status='NO_COLLECTED_RESULT', parent_report=report,
                                row_set_complete=False, missing_result_preserved=True)
            continue
        result, digest = collect(relative, name + '_result.json')
        assert report is not None and digest == report['result_sha256']
        assert result['status'] == report['result_status']
        assert result['n_score_rows'] == report['n_score_rows']
        assert result['rows_sha256'] == report['rows_sha256']
        proof = verify_component(result, spec['components'][name], name)
        proof.update(status='VERIFIED_COMPONENT_METADATA', result_sha256=digest, parent_report=report)
        proofs[name] = proof
        rows_by_component[name] = {(row['row_id'], row['arm']): row for row in result['rows']}
    both = set(rows_by_component.get('main', {})) & set(rows_by_component.get('vocal', {}))
    for identity in both:
        main, vocal = (rows_by_component[name][identity] for name in ['main', 'vocal'])
        for key in ['source_id', 'split', 'types', 'groups', 'vocal_label', 'audio_pins',
                    'reference_record', 'score_support', 'request_sha256', 'split_lock_sha256']:
            assert main[key] == vocal[key]
    if parent['status'] == 'COMPLETE_COMPONENT_RUNS':
        assert hardware['status'] == 'PASS'
        assert all(proofs[name]['row_set_complete'] and reports[name]['returncode'] == 0
                   and reports[name]['result_status'] == 'COMPLETE' and not reports[name]['timed_out']
                   for name in COMPONENT_ROOTS)
    proof = dict(status='VERIFIED_E2_FULL_SESSION_METADATA', utc=datetime.now(timezone.utc).isoformat(),
        c3_pin=pin, approved_package_pin=APPROVED, submission_commit=manifest['submission_commit'],
        private_source=live, parent_result_sha256=parent_sha, parent_status=parent['status'],
        physical_gpu_inventory=hardware, physical_gpu_result_sha256=hardware_sha,
        components=proofs, paired_main_vocal_identities=len(both),
        n_sources_requested=4, n_pairs_requested=28, expected_rows_per_component=168,
        budget_reservation_gpu_hours=4, new_gpu_charge=0, repeat_save_authorized=False,
        full_certification=False, gate_eligible=False, selection_performed=False,
        all_measured_values_preserved=True, local_numerical_computation=False,
        pending=['C3 source-level contrasts', 'Whole-functional FAD and sensitivity'],
        scope='Raw full/vocal session metadata, including missing components and failures; no local statistics or quality verdict')
    return originals, proof


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-pin', required=True)
    parser.add_argument('--destination', default='outputs/lanes/c2/scores/paired_e2_full_v33')
    args = parser.parse_args()
    destination = (ROOT / args.destination).resolve()
    assert destination.is_relative_to(ROOT / 'outputs/lanes/c2/scores') and not destination.exists()
    originals, proof = verify(args.c3_pin)
    destination.mkdir(parents=True)
    for name, raw in originals.items():
        (destination / name).write_bytes(raw)
    (destination / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2), flush=True)


if __name__ == '__main__':
    main()
