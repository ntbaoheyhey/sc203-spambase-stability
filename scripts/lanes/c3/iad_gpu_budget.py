"""Enforce C2-069 IAD scoring reservations before any Kaggle save."""
import ast
import base64
from datetime import datetime, timezone
import fcntl
import json
import math
import os
from pathlib import Path
import re
import zlib


CAMPAIGN = 'C2-v33-E2-E3-render-eval'
LEDGER = Path('outputs/lanes/c3/iad_gpu_reservations.jsonl')


def budget_from_bundle(source, metadata):
    if not metadata['enable_gpu']:
        return None
    tree = ast.parse(source)
    blobs = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets)]
    spec = json.loads(zlib.decompress(base64.b64decode(blobs[0])))['spec'] if blobs else {}
    iad = any('/sc203-c2-iad-' in ref for ref in metadata.get('kernel_sources', []))
    iad = iad or any(arm.upper().startswith('IAD') for arm in spec.get('candidate_arms', []))
    budget = spec.get('gpu_budget')
    if not iad and budget is None:
        return None
    assert budget is not None, 'Full IAD scoring needs an explicit C2/C1 reservation; C2-069 is not submission approval'
    validate_budget(budget)
    return dict(budget)


def validate_budget(budget):
    assert budget['campaign'] == CAMPAIGN and budget['stage'] in {'E2', 'E3'}
    assert budget['submission_authorized'] is True, 'Specific full scoring submission is not authorized'
    assert budget['authorized_by'] in {'C1', 'C2'}
    assert re.fullmatch(budget['authorized_by'] + r'-\d+', budget['authorization_message_id'])
    assert re.fullmatch(r'[A-Za-z0-9_.-]{1,120}', budget['reservation_id'])
    assert budget['allocated_gpu_count'] == 2, 'Current READY T4 shape allocates two GPUs'
    seconds = budget['server_timeout_seconds']
    assert type(seconds) is int and 0 < seconds <= 7200
    hours = budget['reserved_gpu_hours']
    assert type(hours) in {int, float} and math.isfinite(hours) and 0 < hours <= 4
    assert hours >= seconds * budget['allocated_gpu_count'] / 3600
    assert budget['failure_refund_allowed'] is False
    if 'minimum_session_seconds' in budget:
        minimum = budget['minimum_session_seconds']
        assert type(minimum) is int and 0 < minimum <= seconds


def bounded_timeout(budget, quota_hours):
    validate_budget(budget)
    seconds = min(43200, budget['server_timeout_seconds'], int(quota_hours * 3600))
    assert seconds > 0, 'No actual GPU quota remains'
    assert seconds >= budget.get('minimum_session_seconds', 1), 'Fresh quota cannot cover the approved complete session'
    return seconds


def reserve_before_save(budget, manifest, requested_seconds, ledger=LEDGER):
    """Charge each attempt once; failed/unknown saves never refund themselves."""
    validate_budget(budget)
    assert 0 < requested_seconds <= budget['server_timeout_seconds']
    ledger = Path(ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open('a+') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        rows = [json.loads(line) for line in stream if line.strip()]
        assert not any(r['reservation_id'] == budget['reservation_id'] for r in rows), 'Reservation already spent; reconcile, never repeat save'
        assert not any(r['kernel_ref'] == manifest['kernel_ref'] for r in rows), 'Ref already has a save reservation'
        campaign = [r for r in rows if r['campaign'] == CAMPAIGN]
        stage = [r for r in campaign if r['stage'] == budget['stage']]
        assert sum(r['reserved_gpu_hours'] for r in stage) + budget['reserved_gpu_hours'] <= 4, 'Stage scoring reservation exceeds 4 GPU-hours'
        assert sum(r['reserved_gpu_hours'] for r in campaign) + budget['reserved_gpu_hours'] <= 8, 'Scoring exceeds its 8 GPU-hours; 2 GPU-hours belong to C2 renders'
        row = dict(budget, reserved_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], script_sha256=manifest['script_sha256'],
                   submission_commit=manifest['submission_commit'],
                   requested_session_timeout_s=requested_seconds,
                   maximum_session_gpu_hours=requested_seconds * budget['allocated_gpu_count'] / 3600,
                   status='RESERVED_BEFORE_SINGLE_SAVE', refunds=0)
        stream.write(json.dumps(row, sort_keys=True) + '\n')
        stream.flush()
        os.fsync(stream.fileno())
    return row
