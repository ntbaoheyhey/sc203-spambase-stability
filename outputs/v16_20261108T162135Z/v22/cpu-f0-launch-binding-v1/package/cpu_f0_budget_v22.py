"""Matched CPU recovery envelope; no model, metric, account, or launch action."""
import math

ARMS = ('FGD', 'DFT')
OPERATIONAL_FIELDS = {'max_training_seconds', 'checkpoint_seconds'}
PROVENANCE_FIELDS = ('train_manifest_sha256', 'dev_manifest_sha256', 'select_manifest_sha256',
                     'sigma_receipt_sha256', 'vae_weights_sha256', 'metric_binding',
                     'phase_r_analysis_sha256')


def require(value, message):
    if not value:
        raise ValueError(message)


def number(value, name):
    require(type(value) in (int, float) and math.isfinite(value) and value >= 0,
            'Invalid finite nonnegative field: ' + name)
    return value


def profile_step_bounds(profile):
    require(profile['status'] == 'PASS_SYNTHETIC_MATCHED_CPU_TRAIN_PROFILE'
            and profile['devices'] == ['cpu'] and profile['real_audio'] is False
            and profile['metric_calls'] == profile['scientific_training_steps'] == 0,
            'Complete synthetic CPU timing required')
    rows = {row['arm']: row for row in profile['arms']}
    require(len(profile['arms']) == 2 and set(rows) == set(ARMS), 'Both unique CPU profiles required')
    result = {}
    for arm, row in rows.items():
        times = row['step_seconds']
        require(row['device'] == 'cpu' and row['allocated_t4_count'] == 0
                and row['cpu_threads'] == 2 and row['batch_size'] == 4
                and row['latent_window'] == 64 and row['synthetic_optimizer_steps'] == 5
                and len(times) == 5, 'CPU profile differs from the fixed execution shape')
        require(all(number(value, 'step time') > 0 for value in times), 'Positive observed steps required')
        checkpoint = number(row['checkpoint_seconds'], 'checkpoint time')
        # A checkpoint on every step is covered; real cache I/O is added separately.
        result[arm] = 2 * (max(times) + checkpoint)
    return result


def validate_cpu_matched_plans(plans):
    require(set(plans) == set(ARMS), 'Two separately bound CPU plans required')
    budgets = {}
    for arm, plan in plans.items():
        original = plan['original_plan']
        training, execution, feasibility = (plan[k] for k in ('training', 'execution', 'feasibility'))
        require(arm == execution['arm'] == feasibility['arm'] == original['execution']['arm'],
                'CPU arm identity differs')
        require(feasibility['status'] == 'PASS_CPU_RECOVERY'
                and feasibility['account'] == original['feasibility']['account'],
                'CPU recovery must retain the verified original account')
        require(set(training) == set(original['training'])
                and all(training[k] == v for k, v in original['training'].items()
                        if k not in OPERATIONAL_FIELDS), 'Original scientific training recipe changed')
        require(execution['device'] == 'cpu' and execution['t4_count'] == feasibility['t4_count'] == 0
                and execution['total_t4_hour_cap'] == 8, 'CPU recovery cannot allocate any GPU')
        require(execution['cpu_threads'] == 2 and execution['initialization'] == 'fresh_original_seed'
                and execution['synthetic_checkpoint_reuse'] is False
                and execution['partial_checkpoint_reuse'] is False,
                'Recovery must start from the original zero initialization, never diagnostic weights')
        for key in PROVENANCE_FIELDS:
            value = plan[key]
            require(isinstance(value, str) and len(value) == 64 and set(value) <= set('0123456789abcdef')
                    and value == original[key], 'Original scientific provenance changed: ' + key)
        require(plan['trainable_parameters'] == original['trainable_parameters'] == 182099,
                'Matched capacity changed')
        timeout = execution['remote_timeout_seconds']
        require(type(timeout) is int and 0 < timeout <= 43200
                and timeout == feasibility['session_limit_seconds'], 'CPU session limit mismatch')
        prior = number(feasibility['prior_f0_t4_seconds'], 'prior T4 allocation')
        reserved = number(feasibility['other_f0_reserved_t4_seconds'], 'outstanding T4 allocation')
        require(feasibility['prior_f0_accounting_complete'] is True and prior + reserved <= 8 * 3600,
                'Preserve all prior GPU attempts within the arm cap')
        bounds = {k: number(feasibility[k + '_seconds_bound'], k)
                  for k in ('setup', 'step', 'finalization')}
        train = number(training['max_training_seconds'], 'training envelope')
        require(min(*bounds.values(), train) > 0, 'Positive full-session bounds required')
        require(feasibility['step_bound_includes_checkpoint_io'] is True, 'Checkpoint I/O must be bounded')
        io = number(feasibility['real_cache_io_step_seconds_bound'], 'real cache I/O')
        measured = profile_step_bounds(plan['cpu_profile'])
        require(bounds['step'] >= max(measured.values()) + io and io > 0,
                'Common step bound must cover both measured arms and real I/O')
        require(bounds['setup'] >= original['feasibility']['setup_seconds_bound'],
                'Do not understate the original complete-cache setup envelope')
        steps, interval = training['max_steps'], training['checkpoint_seconds']
        require(type(steps) is int and steps > 0 and steps * bounds['step'] <= train,
                'The entire original step count must fit')
        require(number(interval, 'checkpoint interval') > 0 and interval + bounds['step'] <= 1800,
                'CPU checkpoint delay may exceed thirty minutes')
        projected = number(feasibility['projected_session_seconds'], 'projected session')
        require(train + sum(bounds.values()) <= projected <= timeout,
                'Complete CPU job does not fit its session')
        budgets[arm] = dict(status='VERIFIED_MATCHED_CPU_F0_RECOVERY', arm=arm,
                           allocated_t4_count=0, device='cpu', cpu_threads=2,
                           session_limit_seconds=timeout, full_session_t4_seconds=0,
                           prior_f0_t4_seconds=prior, other_f0_reserved_t4_seconds=reserved,
                           maximum_total_f0_t4_seconds=prior + reserved,
                           maximum_total_f0_t4_hours=(prior + reserved) / 3600,
                           training_seconds_bound=train,
                           **{k + '_seconds_bound': v for k, v in bounds.items()},
                           quota_checked_here=False, reservation_created=False)
    left, right = (plans[arm] for arm in ARMS)
    require(left['training'] == right['training'], 'CPU arms must use the same complete training recipe')
    require(left['cpu_profile'] == right['cpu_profile'], 'CPU arms must share the same paired timing evidence')
    require(all(left[key] == right[key] for key in PROVENANCE_FIELDS), 'CPU scientific bindings differ')
    require(budgets['FGD']['session_limit_seconds'] == budgets['DFT']['session_limit_seconds']
            and budgets['FGD']['step_seconds_bound'] == budgets['DFT']['step_seconds_bound'],
            'CPU arms must have identical time envelopes')
    return budgets


def validate_cpu_devices(budget, cuda_available, cpu_threads):
    require(cuda_available is False and budget['allocated_t4_count'] == 0
            and budget['device'] == 'cpu' and cpu_threads == budget['cpu_threads'] == 2,
            'Observed CPU execution differs from the committed plan')
    return 0
