"""Conservative v33 GPU admission from durable submission intents, including failures."""
import math
from pathlib import Path
from dispatch_io_c2 import read_json

AUTHORITY = 'docs/lanes/c2/REQUEST_C2_v33.md'


def charged_hours(row):
    if not row.get('start_utc') and row.get('status') == 'PREPARED':
        return 0.0
    seconds = row.get('requested_session_timeout_s', row['timeout_s'])
    count = row.get('gpu_count', 2)
    if not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or seconds <= 0 or count != 2:
        raise ValueError('Missing bounded dual-T4 allocation')
    # Until authoritative session timing is imported, charge the entire request.
    # Error, cancellation, rejected/ambiguous save and queued sessions are retained.
    return seconds*count/3600


def delegated_reservations(policy):
    """Retain C3 scoring authorizations in the same C2 render/eval budget."""
    rows = []
    seen = set()
    for record in policy.get('delegated_gpu_reservations', []):
        identity = record['reservation_id']
        hours = record['reserved_gpu_hours']
        seconds = record['server_timeout_seconds']
        if (not isinstance(identity, str) or not identity or identity in seen
                or record['owner'] != 'C3' or record['stage'] not in ('E2', 'E3')
                or record['campaign'] != 'C2-v33-E2-E3-render-eval'
                or record['budget_bucket'] != 'render_eval'
                or record['allocated_gpu_count'] != 2
                or record['failure_refund_allowed'] is not False
                or type(seconds) is not int or not 0 < seconds <= 7200
                or type(hours) not in (int, float) or not math.isfinite(hours)
                or not seconds*2/3600 <= hours <= 4):
            raise ValueError('Invalid or duplicate delegated scoring reservation')
        seen.add(identity)
        rows.append(dict(id=identity, owner='C3', stage=record['stage'],
                         bucket='render_eval', gpu_hours=hours))
    if any(sum(row['gpu_hours'] for row in rows if row['stage'] == stage) > 4
           for stage in ('E2', 'E3')):
        raise ValueError('Delegated IAD stage reservation exceeds its four-hour cap')
    return rows


def admission(root, folder, manifest, policy):
    if (policy['authority'] != AUTHORITY or policy['limit_gpu_hours'] != 100
            or policy['maximum_design_rounds'] != 2):
        raise ValueError('v33 budget cannot be extended locally')
    external = float(policy['external_reserved_gpu_hours'])
    if not math.isfinite(external) or external < 30:
        raise ValueError('Retain the prospective C4 E2/E3 baseline reservation')
    if manifest['design_round'] not in (1, 2):
        raise ValueError('At most two design rounds')
    bucket = manifest['budget_bucket']
    if bucket not in policy['c2_bucket_limits']:
        raise ValueError('Unknown prospective C2 budget bucket')
    delegated = delegated_reservations(policy)
    rows = list(delegated)
    for path in sorted((root/'outputs/lanes/c2/jobs').glob('*/manifest.json')):
        if path.parent.resolve() == Path(folder).resolve():
            continue
        row = read_json(path)
        if row.get('authority_path') != AUTHORITY:
            continue
        metadata = read_json(path.with_name('kernel-metadata.json'))
        if metadata['enable_gpu']:
            rows.append(dict(id=path.parent.name, bucket=row['budget_bucket'], gpu_hours=charged_hours(row)))
    seconds = manifest['timeout_s']
    if not isinstance(seconds, (int, float)) or not math.isfinite(seconds) or not 0 < seconds <= 39600:
        raise ValueError('Bounded resumable session required')
    candidate = seconds*2/3600
    own = sum(row['gpu_hours'] for row in rows)
    used_bucket = sum(row['gpu_hours'] for row in rows if row['bucket'] == bucket)
    if own + external + candidate > 100 or used_bucket + candidate > policy['c2_bucket_limits'][bucket]:
        raise ValueError('P1 GPU budget exhausted; notify C1, no self-extension')
    return dict(limit_gpu_hours=100, external_reserved_gpu_hours=external,
                delegated_reserved_gpu_hours=sum(row['gpu_hours'] for row in delegated),
                previous_c2_reserved_gpu_hours=own, candidate_gpu_hours=candidate,
                total_reserved_gpu_hours=own+external+candidate, bucket=bucket,
                bucket_total_gpu_hours=used_bucket+candidate, previous_runs=rows,
                accounting='Full requested dual-T4 allocation, including failures; no inferred refunds')
