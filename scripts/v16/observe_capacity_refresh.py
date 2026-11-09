"""Refresh a descriptive storage projection from metadata, never change a gate."""
from common import *
import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9-]+', args.label):
        raise ValueError('Portable unique label required')
    ctx = launch('capacity-refresh-' + args.label, __file__, device='metadata-only',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0, changes_to_scorers=False,
            projection_is_not_a_storage_guarantee=True))
    dest = OUT / ('capacity-refresh-' + args.label)
    dest.mkdir()
    prior_path = OUT / 'disk-growth-observation/result.json'
    put(dest / 'intent.json', dict(utc=now(), prior=artifact(prior_path),
        source=artifact('scripts/v16/b1_rolling_budget.py'), parameters=ctx['parameters']))
    prior = read(prior_path)
    sample_root = OUT / 'local-only/b1-official-fixed/campaign/samples'
    before = len(list(sample_root.glob('*.json')))
    from b1_rolling_budget import fixed_capacity, SAMPLE_UPPER
    storage = fixed_capacity()  # Counts filesystem allocation; invokes no scorer.
    after = len(list(sample_root.glob('*.json')))
    delta = before - prior['fixed_after']
    if delta <= 0:
        raise RuntimeError('Need completed-sample growth for a descriptive refresh')
    growth = storage['used_fixed_bytes'] - prior['current_storage']['used_fixed_bytes']
    if growth < 0:
        raise RuntimeError('Allocation decreased; diagnose retention before projecting')
    rate = growth / delta
    remaining = 1400 - before
    projected_free = storage['free_bytes'] - rate * remaining
    selected_need = (36 + 15) * 2**30
    result = dict(utc=now(), status='OBSERVED', fixed_before=before, fixed_after=after,
        current_storage=storage, prior=artifact(prior_path),
        net_free_change_since_prior_bytes=storage['free_bytes']-prior['current_storage']['free_bytes'],
        cause_of_external_free_space_change='NOT_DETERMINED',
        projection=dict(observed_allocated_bytes_per_completion=rate,
            remaining_samples=remaining, projected_end_free_bytes=projected_free,
            selected_initial_required_bytes=selected_need,
            projected_selected_margin_bytes=projected_free-selected_need,
            fixed_tail_upper_bytes=remaining*SAMPLE_UPPER,
            assumes_future_allocation_matches_recent_mean=True,
            ignores_future_validation_retention_analysis_and_external_writes=True,
            includes_partial_sample_allocation=True, usable_for_execution_gate=False),
        snapshot_is_atomic=False, no_files_removed=True, execution_gates_changed=False,
        new_metric_calls=0, new_gpu_hours=0, scientific_verdict=None)
    put(dest / 'result.json', result)
    record(ctx, 'v16_capacity_refresh_' + args.label.replace('-', '_'),
        [dest / 'intent.json', dest / 'result.json'], status='OBSERVED')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
