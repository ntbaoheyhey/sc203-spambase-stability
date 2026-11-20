"""Separate, fail-closed D3 admission and single-save mirror of C1's allocation."""
import ast
import base64
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.d3_contract_v33 import (
    BUDGET, CAMPAIGN, KERNEL_REF, REQUEST_SHA256, RESERVATION, validate_resource_budget, validate_spec)

AUTHORITY_PIN = ROOT / 'outputs/lanes/c3/provenance/d3_final_authorization_v33.json'
LEDGER = ROOT / 'outputs/lanes/c3/d3_gpu_reservations.jsonl'


def payload_from_source(source):
    tree = ast.parse(source)
    blobs = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets)]
    return json.loads(zlib.decompress(base64.b64decode(blobs[0]))) if len(blobs) == 1 else {}


def is_d3_bundle(source, metadata):
    if not metadata['enable_gpu']:
        return False
    spec = payload_from_source(source).get('spec', {})
    return (metadata['id'] == KERNEL_REF
            or bool(set(spec.get('candidate_arms', [])) & {'SEP_SM', 'SEP_SM_V'})
            or spec.get('gpu_budget', {}).get('campaign') == CAMPAIGN)


def validate_authority(approval, source_sha256, audit_sha256):
    assert approval['submission_authorized'] is True, 'D3 final C1 approval is required'
    assert approval['authorized_by'] == 'C1'
    assert re.fullmatch(r'C1-\d+', approval['authorization_message_id'])
    assert approval['campaign'] == CAMPAIGN and approval['reservation_id'] == RESERVATION
    assert approval['kernel_ref'] == KERNEL_REF
    assert approval['script_sha256'] == source_sha256
    assert approval['request_sha256'] == REQUEST_SHA256
    assert approval['audit_result_sha256'] == audit_sha256
    for field in ['allocated_gpu_count', 'server_timeout_seconds', 'minimum_session_seconds',
                  'reserved_gpu_hours', 'failure_refund_allowed', 'automatic_retry']:
        assert type(approval[field]) is type(BUDGET[field]) and approval[field] == BUDGET[field], field


def budget_from_bundle(source, metadata):
    from guard_c3 import committed
    assert metadata['enable_gpu'] and metadata['id'] == KERNEL_REF
    payload = payload_from_source(source)
    spec = payload['spec']
    validate_spec(spec)
    wrapper = 'src/lanes/c3/d3_full_vocal_session_v33.py'
    assert wrapper in payload['files'], 'Historical D3 packages have no current save authority'
    audit_pin = spec['audit_pin']
    audit_raw = committed(ROOT / audit_pin['proof_path'])
    assert hashlib.sha256(audit_raw).hexdigest() == audit_pin['proof_sha256']
    audit = json.loads(audit_raw)
    assert audit['status'] == 'VERIFIED_BOUND_COMBINED_MOUNT_AUDIT'
    assert audit['request_sha256'] == REQUEST_SHA256 and audit['assets'] == 97
    assert audit['result_sha256'] == audit_pin['result_sha256']
    pin = json.loads(committed(AUTHORITY_PIN))
    assert re.fullmatch(r'[0-9a-f]{40}', pin['source_commit'])
    assert pin['source_path'].startswith('outputs/v33/provenance/') and '..' not in Path(pin['source_path']).parts
    subprocess.run(['git', 'merge-base', '--is-ancestor', pin['source_commit'],
                    'origin/research-v5-panel'], cwd=ROOT, check=True, capture_output=True)
    raw = subprocess.check_output(['git', 'show', pin['source_commit'] + ':' + pin['source_path']], cwd=ROOT)
    assert hashlib.sha256(raw).hexdigest() == pin['sha256']
    approval = json.loads(raw)
    validate_authority(approval, hashlib.sha256(source.encode()).hexdigest(), audit_pin['result_sha256'])
    return dict(BUDGET, submission_authorized=True, authorized_by='C1',
                authorization_message_id=approval['authorization_message_id'],
                authorization_pin=pin, audit_result_sha256=audit_pin['result_sha256'])


def bounded_timeout(budget, quota_hours):
    validate_resource_budget(budget)
    assert budget['submission_authorized'] is True and budget['authorized_by'] == 'C1'
    assert quota_hours >= 1, 'Fresh quota must cover the entire 3600-second D3 session'
    return 3600


def reserve_before_save(budget, manifest, requested_seconds, ledger=LEDGER):
    validate_resource_budget(budget)
    assert budget['submission_authorized'] is True and budget['authorized_by'] == 'C1'
    assert requested_seconds == 3600 and manifest['kernel_ref'] == KERNEL_REF
    ledger = Path(ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open('a+') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        rows = [json.loads(line) for line in stream if line.strip()]
        assert not rows, 'D3 allocation already mirrored before a save; reconcile, never retry or refund'
        row = dict(budget, reserved_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], script_sha256=manifest['script_sha256'],
                   submission_commit=manifest['submission_commit'],
                   requested_session_timeout_s=3600, maximum_session_gpu_hours=2,
                   accounting='Mirror C1 allocation with the same reservation ID; not an additional charge',
                   status='RESERVED_BEFORE_SINGLE_SAVE', refunds=0)
        stream.write(json.dumps(row, sort_keys=True) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    return row
