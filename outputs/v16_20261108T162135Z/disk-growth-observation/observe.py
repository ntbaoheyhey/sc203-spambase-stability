"""Metadata-only disk projection, never an execution reservation or score."""
from common import OUT, artifact, launch, now, put, read, record
from b1_rolling_budget import fixed_capacity, SAMPLE_UPPER

ctx = launch('disk-growth-observation', __file__, device='metadata-only',
    parameters=dict(new_metric_calls=0, new_gpu_hours=0, changes_to_scorers=False,
                    projection_is_not_a_storage_guarantee=True))
dest = OUT / 'disk-growth-observation'
prior_path = OUT / 'rolling-storage-preflight-v2/result.json'
put(dest / 'intent.json', dict(utc=now(), prior=artifact(prior_path),
    parameters=ctx['parameters']))
prior = read(prior_path)
receipts = OUT / 'local-only/b1-official-fixed/campaign/samples'
before = len(list(receipts.glob('*.json')))
storage = fixed_capacity()
after = len(list(receipts.glob('*.json')))
delta_count = before - prior['snapshot']['fixed_completed']
delta_bytes = storage['used_fixed_bytes'] - prior['storage']['used_fixed_bytes']
projection = None
if before == after and delta_count > 0 and delta_bytes > 0:
    per_sample = delta_bytes / delta_count
    remaining = 1400 - before
    projected_end = storage['free_bytes'] - remaining * per_sample
    gap = storage['required_free_bytes'] - projected_end
    projection = dict(observed_allocated_bytes_per_completion=per_sample,
        remaining_samples=remaining, projected_end_free_bytes=projected_end,
        current_reservation_bytes=storage['required_free_bytes'],
        projected_reservation_shortfall_bytes=max(0, gap),
        approximate_remaining_at_guard_stop=max(0, gap / per_sample),
        per_remaining_sample_upper_bytes=SAMPLE_UPPER,
        assumes_future_allocation_matches_recent_mean=True,
        ignores_future_validation_and_external_writes=True,
        includes_partial_sample_allocation=True,
        usable_for_execution_gate=False)
result = dict(utc=now(), status='OBSERVED', fixed_before=before, fixed_after=after,
    prior=artifact(prior_path), prior_count=prior['snapshot']['fixed_completed'],
    current_storage=storage, projection=projection,
    snapshot_is_atomic=False, new_metric_calls=0, new_gpu_hours=0,
    no_files_removed=True, no_scientific_change=True, scientific_verdict=None)
put(dest / 'result.json', result)
record(ctx, 'v16_disk_growth_observation', [dest/'intent.json', dest/'result.json'],
       status='OBSERVED')
import json
print(json.dumps(result))
