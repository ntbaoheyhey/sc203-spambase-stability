"""Verify the single authorized C3 E2 save using immutable and live metadata."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from dispatch_io_c2 import read_status
from intake_c3_fast import read, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
PIN = 'e96b0b6a0f72cfdd6514adb8ec53fe8809c29d57'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-e2-full-vocal-r1'
ADMISSION = 'outputs/lanes/c3/provenance/e2_full_vocal_admission_v33.json'
AUTHORIZATION = 'outputs/lanes/c3/provenance/e2_full_vocal_authorization_v33.json'
LEDGER = 'outputs/lanes/c3/iad_gpu_reservations.jsonl'


def main():
    leases = c2_guard()
    approved = json.loads((ROOT / 'outputs/lanes/c2/full_scoring_authorization_C2_086_v33.json').read_text())
    manifest = json.loads(read(PIN, FOLDER + '/manifest.json'))
    raw_admission = read(PIN, ADMISSION)
    admission = json.loads(raw_admission)
    c3_auth = json.loads(read(PIN, AUTHORIZATION))
    script = read(PIN, FOLDER + '/run.py')
    kernel = json.loads(read(PIN, FOLDER + '/kernel-metadata.json'))
    ref = approved['kernel_ref']
    assert manifest['account'] in leases['leases']['C3']
    assert ref == manifest['kernel_ref'] == kernel['id']
    assert manifest['account_lease_version'] == leases['version'] == 4
    assert manifest['status'] == 'RUNNING' and manifest['private_verified']
    assert manifest['version'] == 1 and kernel['is_private'] and kernel['enable_gpu']
    assert sha(script) == approved['script_sha256'] == manifest['script_sha256']
    assert script == read(approved['c3_package_pin'], FOLDER + '/run.py')
    assert script == read(manifest['submission_commit'], FOLDER + '/run.py')
    assert kernel == json.loads(read(approved['c3_package_pin'], FOLDER + '/kernel-metadata.json'))
    spec = bundle(script)['spec']
    assert spec['gpu_budget'] == manifest['gpu_budget'] == approved['budget']
    assert manifest['timeout_s'] == manifest['requested_session_timeout_s'] == 7200
    assert c3_auth['effective_submission_authorized'] is True
    assert c3_auth['authorization_message_id'] == approved['message_id'] == 'C2-086'
    assert c3_auth['approval_commit'] == approved['approval_commit']
    assert c3_auth['approved_kernel_ref'] == ref
    assert c3_auth['approved_script_sha256'] == sha(script)
    assert c3_auth['message'].split('\n', 1)[1].strip() == approved['full_message'].strip()
    assert sha(c3_auth['message'].encode()) == c3_auth['message_sha256']
    for key in ['kernel_ref', 'script_sha256', 'submission_commit', 'version', 'kernel_id',
                'status', 'private_verified', 'start_utc', 'account_lease_version',
                'gpu_budget', 'gpu_reservation', 'quota_before', 'exact_ref_pre_submit',
                'live_capacity_before', 'requested_session_timeout_s']:
        assert admission[key] == manifest[key]
    assert not admission['actual_hardware_observed'] and admission['hardware'] is None
    assert not admission['automatic_resubmission']
    capacity = admission['live_capacity_before']
    assert capacity['account'] == manifest['account'] and capacity['fully_paginated']
    assert capacity['inventory_count'] == 121 and capacity['pages'] == 3
    assert capacity['cpu'] == 1 and capacity['gpu'] == 0
    assert capacity['out_of_scope_active_count'] == 0
    assert 'QUEUED' in capacity['scope']
    assert len(capacity['active']) == 1 and not capacity['active'][0]['enable_gpu']
    exact = admission['exact_ref_pre_submit']
    assert exact['kernel_ref'] == ref and exact['status'] == 'ABSENT_IN_AUTHENTICATED_SC203_PROFILE'
    assert exact['profile']['account'] == manifest['account'] and exact['profile']['fully_paginated']
    quota = admission['quota_before']
    assert quota['available_hours'] * 3600 >= admission['requested_session_timeout_s']
    rows = [json.loads(line) for line in read(PIN, LEDGER).splitlines() if line]
    selected = [row for row in rows if row.get('reservation_id') == approved['reservation_id']]
    assert len(selected) == 1 and selected[0] == admission['gpu_reservation']
    reservation = selected[0]
    assert all(reservation[key] == value for key, value in approved['budget'].items())
    assert reservation['kernel_ref'] == ref and reservation['script_sha256'] == sha(script)
    assert reservation['submission_commit'] == manifest['submission_commit']
    assert reservation['status'] == 'RESERVED_BEFORE_SINGLE_SAVE' and reservation['refunds'] == 0
    parse = datetime.fromisoformat
    times = [approved['utc'], c3_auth['verified_utc'], quota['observed_utc'],
             exact['observed_utc'], capacity['observed_utc'], reservation['reserved_utc'], admission['start_utc']]
    assert list(map(parse, times)) == sorted(map(parse, times))
    api = authenticate(manifest['account'])
    live = metadata(api, 'kernel', ref)
    assert live['id'] == manifest['kernel_id'] and live['private'] and live['version'] == 1
    assert live['source_sha256'] == sha(script)
    live['status'] = read_status(manifest['account'], ref)
    proof = dict(status='VERIFIED_C3_E2_SINGLE_SAVE_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, admission_path=ADMISSION, admission_sha256=sha(raw_admission),
                 manifest_sha256=sha(read(PIN, FOLDER + '/manifest.json')),
                 authorization_sha256=sha(read(PIN, AUTHORIZATION)),
                 ledger_sha256=sha(read(PIN, LEDGER)), approval=approved['approval_commit'],
                 script_sha256=sha(script), submission_commit=manifest['submission_commit'],
                 private_source=live, admission=admission,
                 quota_read_to_save_seconds=(parse(admission['start_utc']) - parse(quota['observed_utc'])).total_seconds(),
                 reservation_before_save=True, current_version=1, additional_gpu_charge=0,
                 actual_gpu_hardware_observed=False, numerical_outcome_observed=False,
                 local_numerical_computation=False,
                 scope='Single authorized artifact and its recorded admission; no metric result or new save authority')
    out = ROOT / 'outputs/lanes/c2/full_scoring_submission_intake_v33.json'
    assert not out.exists(), 'Preserve earlier intake evidence'
    out.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({key: value for key, value in proof.items() if key != 'admission'}, indent=2))


if __name__ == '__main__':
    main()
