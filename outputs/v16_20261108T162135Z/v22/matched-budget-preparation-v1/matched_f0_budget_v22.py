"""Derive equal F0 envelopes from original profiles; no quota or GPU calls."""
import copy
import math


def require(value, message):
    if not value:
        raise ValueError(message)


def positive(value, name):
    require(type(value) in (int, float) and math.isfinite(value) and value > 0, name)
    return float(value)


def derive(template, device, cache, accounting, quotas, accounts):
    require(set(accounts) == {'FGD', 'DFT'}, 'Both arms need accounts')
    require(set(accounts.values()) <= {'aajayagh', 'lquangnhtt', 'sirvesta128',
        'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'},
        'Only explicitly authorized SC203 accounts')
    require(device['status'] == 'PASS_SYNTHETIC_MATCHED_DEVICE_PROFILE'
            and device['scientific_training_steps'] == device['metric_calls'] == 0
            and device['real_audio'] is False, 'Original synthetic device profile required')
    require(cache['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
            and cache['sources'] == 570 and cache['samples'] == 3990
            and cache['partitions'] == 21 and cache['tests'] == 39
            and cache['complete_original_source_support'] is True
            and cache['model_calls'] == cache['metric_calls'] == cache['scientific_training_steps'] == 0,
            'Original complete cache audit required')
    require(cache['runtime'] == device['runtime'], 'Pinned runtimes differ')
    count = len(device['devices'])
    require(count in (1, 2) and all('T4' in name for name in device['devices']), 'Profiled T4 allocation required')
    require(accounting['status'] == 'TERMINAL_WITHIN_RESERVED_BOUND'
            and accounting['terminal_status'] == 'COMPLETE'
            and accounting['pending_reservation'] is False
            and accounting['allocated_t4_count'] == count, 'Reconciled original profile accounting required')
    prior = positive(accounting['charged_t4_hours'], 'Charged original profile') * 3600
    # No credit is inferred from the difference between logged and reserved time.
    require(prior >= positive(accounting['logged_t4_hours'], 'Logged profile usage') * 3600,
            'Prior profile usage undercharged')
    profile_arms = {row['arm']: row for row in device['arms']}
    require(set(profile_arms) == {'FGD', 'DFT'} and len(device['arms']) == 2, 'Both original arm profiles required')
    training = copy.deepcopy(template['training'])
    for row in profile_arms.values():
        require(row['batch_size'] == training['batch_size'] == 4
                and row['latent_window'] == training['latent_window'] == 64
                and row['synthetic_optimizer_steps'] == len(row['step_seconds']) == 5,
                'Profile dimensions differ from fixed training recipe')
        require(row['max_memory_allocated'] <= row['max_memory_reserved'] < row['device_total_memory'],
                'Profile does not fit device memory')
    gpu_step = max(positive(v, 'GPU step') for row in profile_arms.values() for v in row['step_seconds'])
    io_step = max(positive(row['seconds'], 'Real cache I/O step') for row in cache['load_timings'])
    checkpoint = max(positive(row['checkpoint_seconds'], 'Checkpoint I/O') for row in profile_arms.values())
    load = max(positive(row['load_seconds'], 'Model load') for row in profile_arms.values())
    # Include an entire measured checkpoint in every step, not just an amortized fraction.
    step_bound = math.ceil(2 * (gpu_step + io_step + checkpoint) + 1)
    setup_bound = math.ceil(2 * (positive(cache['session_wall_seconds'], 'Full cache session') + load) + 60)
    final_bound = max(600, math.ceil(2 * checkpoint + 60))
    margin = accounting['startup_finalization_margin_s']
    require(type(margin) is int and margin >= 600, 'Preserve launcher reservation margin')
    # The launcher reserves timeout + margin, even though only timeout is executable.
    timeout = min(43200, math.floor(((8 * 3600 - prior) / count - margin) / 60) * 60)
    steps = math.floor((timeout - setup_bound - final_bound - step_bound) / step_bound)
    require(steps > 0, 'Complete matched session cannot fit eight T4-hours per arm')
    training.update(max_steps=steps, max_training_seconds=steps * step_bound)
    require(training['checkpoint_seconds'] + step_bound <= 1800, 'Checkpoint interval exceeds thirty minutes')
    reserved = count * (timeout + margin) / 3600
    needs = {}
    for account in accounts.values():
        needs[account] = needs.get(account, 0) + reserved
    for account, needed in needs.items():
        quota = quotas[account]
        require(quota['account'] == account and quota['verified_identity'] == account
                and quota['status'] == 'VERIFIED_FRESH_SC203_GPU_QUOTA', 'Explicit verified quota required')
        age = quota['age_seconds']
        require(type(age) in (int, float) and math.isfinite(age) and 0 <= age <= 900, 'Stale quota')
        require(positive(quota['available_t4_hours'], 'Available real quota') >= needed,
                'Real account quota cannot cover both reservations')
    plans = {}
    for arm in ('FGD', 'DFT'):
        account = accounts[arm]
        feasibility = dict(status='PASS', arm=arm, account=account, t4_count=count,
            session_limit_seconds=timeout, prior_f0_t4_seconds=prior,
            other_f0_reserved_t4_seconds=0, prior_f0_accounting_complete=True,
            available_t4_hours=quotas[account]['available_t4_hours'], required_t4_hours=reserved,
            setup_seconds_bound=setup_bound, step_seconds_bound=step_bound,
            finalization_seconds_bound=final_bound, step_bound_includes_checkpoint_io=True,
            projected_session_seconds=setup_bound + (steps + 1) * step_bound + final_bound,
            launcher_extra_margin_seconds=margin,
            maximum_cap_with_launcher_margin_t4_hours=prior / 3600 + reserved)
        require(feasibility['maximum_cap_with_launcher_margin_t4_hours'] <= 8 + 1e-12,
                'Cumulative arm cap including reservation margin exceeded')
        execution = copy.deepcopy(template['execution'])
        execution.update(arm=arm, t4_count=count, remote_timeout_seconds=timeout)
        plans[arm] = dict(feasibility=feasibility, execution=execution,
            training=copy.deepcopy(training), trainable_parameters=182099)
    return dict(plans=plans, derivation=dict(factor=2, gpu_step_max_seconds=gpu_step,
        real_io_max_seconds=io_step, checkpoint_max_seconds=checkpoint, model_load_max_seconds=load,
        whole_cache_session_seconds=cache['session_wall_seconds'], setup_extra_seconds=60,
        step_extra_seconds=1, prior_charged_to_each_arm_t4_hours=prior / 3600,
        timeout_seconds=timeout, fixed_steps=steps, account_total_reservations_t4_hours=needs,
        scientific_selection=False, new_jobs=0, gpu_hours=0))
