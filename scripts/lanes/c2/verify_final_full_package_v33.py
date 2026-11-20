"""Check the exact final scoring artifact before issuing C2-086."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard
from intake_c3_fast import read, sha
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
PIN = 'bdcb0b4f07a2685a271ec6e655672b72bb222414'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-e2-full-vocal-r1'
DRAFT_PIN = 'c3a66e92662b885629353512569e8d8c8e493e56'
DRAFT_FOLDER = 'outputs/lanes/c3/jobs/c3-v33-e2-full-vocal-draft-r2'


def main():
    leases = c2_guard()
    manifest = json.loads(read(PIN, FOLDER + '/manifest.json'))
    metadata = json.loads(read(PIN, FOLDER + '/kernel-metadata.json'))
    old_meta = json.loads(read(DRAFT_PIN, DRAFT_FOLDER + '/kernel-metadata.json'))
    script = read(PIN, FOLDER + '/run.py'); final = bundle(script)
    old = bundle(read(DRAFT_PIN, DRAFT_FOLDER + '/run.py'))
    assert manifest['status'] == 'PREPARED' and not manifest.get('start_utc')
    assert manifest['kernel_ref'] == metadata['id'] == 'vanthinhh/sc203-c3-v33-e2-full-vocal-r1'
    assert manifest['account'] == 'vanthinhh' and manifest['account'] in leases['leases']['C3']
    assert sha(script) == manifest['script_sha256'] == '9e0349cd50629d508e3acf3aaece07dd9664bce7cb211dda393193b06bc224b9'
    assert final['files'] == old['files']
    changed = sorted(k for k in final['spec'].keys() | old['spec'].keys()
                     if final['spec'].get(k) != old['spec'].get(k))
    assert changed == ['code_commit', 'gpu_budget']
    changed_meta = sorted(k for k in metadata.keys() | old_meta.keys() if metadata.get(k) != old_meta.get(k))
    assert changed_meta == ['id', 'title']
    for item in manifest['inputs']:
        assert sha(read(PIN, item['ref'])) == item['sha256']
    for path, digest in manifest['source_hashes'].items():
        assert sha(read(PIN, path)) == digest
    for path, text in final['files'].items():
        assert text.encode() == read(PIN, path)
    policy = json.loads((ROOT / 'outputs/lanes/c2/v33_budget.json').read_text())
    reservation, = policy['delegated_gpu_reservations']
    budget = final['spec']['gpu_budget']
    assert manifest['gpu_budget'] == budget
    for key, value in budget.items():
        if key != 'submission_authorized':
            assert reservation[key] == value, key
    assert budget['submission_authorized'] is True
    assert budget['authorization_message_id'] == 'C2-086'
    assert budget['reservation_id'] == 'C2-v33-E2-full-vocal-r1'
    assert budget['allocated_gpu_count'] == 2 and budget['reserved_gpu_hours'] == 4
    assert budget['server_timeout_seconds'] == budget['minimum_session_seconds'] == manifest['timeout_s'] == 7200
    assert not budget['failure_refund_allowed']
    assert final['spec']['component_timeout_seconds'] == {'main': 6000, 'vocal': 900}
    assert final['spec']['worker_deadline_seconds'] == 6900
    request_raw = (ROOT / 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_bytes()
    assert final['spec']['request_sha256'] == sha(request_raw)
    assert final['spec']['submission_authorized'] is False  # Original request remains a draft.
    audit = json.loads((ROOT / 'outputs/lanes/c2/full_runtime_audit_verified_v33.json').read_text())
    assert audit['all_draft_assets_and_mounts_matched'] and audit['exact_assets'] == 265
    assert audit['request_sha256'] == sha(request_raw)
    assert audit['kernel_sources'] == metadata['kernel_sources']
    assert audit['dataset_sources'] == metadata['dataset_sources']
    proof = dict(status='VERIFIED_EXACT_FINAL_FULL_PACKAGE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, final_job=FOLDER, kernel_ref=manifest['kernel_ref'], script_sha256=sha(script),
                 draft_pin=DRAFT_PIN, changed_spec_keys=changed, changed_metadata_keys=changed_meta,
                 scientific_files_unchanged=len(final['files']), request_sha256=sha(request_raw),
                 audit_result_sha256=audit['result_sha256'], audited_assets=265,
                 budget=budget, actual_gpu_hardware_observed=False, local_scientific_compute=False,
                 effective_only_after_message='C2-086 after C2 commit/push',
                 pre_save_conditions=['Fresh C3 lease', 'Fully paginated owned live inventory including QUEUED',
                                      'Quota covering all 7200 seconds', 'Exact ref absent; single save only',
                                      'C3 reservation ledger before save; no repeat/refund'])
    path = ROOT / 'outputs/lanes/c2/full_scoring_final_package_verified_v33.json'
    assert not path.exists(), 'Preserve earlier verification evidence'
    path.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
