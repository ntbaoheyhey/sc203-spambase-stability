"""Conservative F0 session accounting; no quota query, reservation or launch."""
import math


F0_CAP_T4_SECONDS = 4 * 3600
ACCOUNTS = ('aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonnegative(value, name):
    require(isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value >= 0, 'Invalid finite budget field: '+name)
    return value


def validate_f0_budget(feasibility, execution, training):
    """Bound allocated GPU time by the remote hard timeout, including overhead.

    Caller must bind fresh real quota and complete prior F0 accounting before
    submission. The worker rechecks the pinned plan and actual device count.
    Nothing here infers permission from a GPU count or a budget remaining.
    """
    require(feasibility['status'] == 'PASS' and feasibility['account'] in ACCOUNTS,
            'Verified allowed-account feasibility required')
    require(execution['total_t4_hour_cap'] == 4, 'F0 cap is four allocated T4-hours')
    count = feasibility['t4_count']
    require(type(count) is int and count in (1, 2) and execution['t4_count'] == count,
            'Bind the actual one- or two-T4 allocation')
    timeout = feasibility['session_limit_seconds']
    require(type(timeout) is int and 0 < timeout <= 43200
            and execution['remote_timeout_seconds'] == timeout, 'Remote hard timeout must match the committed envelope')
    prior = nonnegative(feasibility['prior_f0_t4_seconds'], 'prior F0 usage')
    reserved = nonnegative(feasibility['other_f0_reserved_t4_seconds'], 'other F0 reservations')
    available = nonnegative(feasibility['available_t4_hours'], 'real available quota')
    require(feasibility['prior_f0_accounting_complete'] is True,
            'Unreconciled F0 attempts cannot be assigned zero cost')
    # Include all allocated devices, even when training uses only cuda:0.
    session_cost = timeout * count
    require(prior + reserved + session_cost <= F0_CAP_T4_SECONDS,
            'Cumulative allocated F0 time exceeds four T4-hours')
    require(session_cost / 3600 <= available, 'Real quota does not cover the whole session')
    require(nonnegative(feasibility['required_t4_hours'], 'required quota') >= session_cost/3600,
            'Reservation understates the full allocated session')
    require(feasibility['required_t4_hours'] <= available, 'Reservation exceeds available quota')
    setup = nonnegative(feasibility['setup_seconds_bound'], 'setup bound')
    finalization = nonnegative(feasibility['finalization_seconds_bound'], 'finalization bound')
    step = nonnegative(feasibility['step_seconds_bound'], 'step bound')
    train = nonnegative(training['max_training_seconds'], 'training duration')
    require(setup > 0 and finalization > 0 and step > 0 and train > 0,
            'Measured positive setup/step/finalization/training bounds required')
    require(setup + train + step + finalization <= timeout,
            'Complete-job setup, last step and checkpoint do not fit')
    require(feasibility['projected_session_seconds'] >= setup+train+step+finalization
            and feasibility['projected_session_seconds'] <= timeout,
            'Projected full session is inconsistent with its bounds')
    require(type(training['max_steps']) is int and training['max_steps'] > 0,
            'Positive fixed maximum step count required')
    require(0 < training['checkpoint_seconds'] <= 1800,
            'Checkpoint interval must not exceed thirty minutes')
    return dict(status='VERIFIED_CONSERVATIVE_F0_BUDGET', allocated_t4_count=count,
        session_limit_seconds=timeout, full_session_t4_seconds=session_cost,
        prior_f0_t4_seconds=prior, other_f0_reserved_t4_seconds=reserved,
        maximum_total_f0_t4_seconds=prior+reserved+session_cost,
        maximum_total_f0_t4_hours=(prior+reserved+session_cost)/3600,
        training_seconds_bound=train, setup_seconds_bound=setup,
        step_seconds_bound=step, finalization_seconds_bound=finalization,
        quota_checked_here=False, reservation_created=False)


def validate_f0_devices(budget, names):
    require(len(names) == budget['allocated_t4_count']
            and all(isinstance(name, str) and 'T4' in name for name in names),
            'Observed allocation differs from the pinned F0 budget')
    return len(names)


def training_step_fits(budget, elapsed_session_seconds, elapsed_training_seconds):
    elapsed = nonnegative(elapsed_session_seconds, 'elapsed session')
    training_elapsed = nonnegative(elapsed_training_seconds, 'elapsed training')
    return (training_elapsed < budget['training_seconds_bound']
            and elapsed + budget['step_seconds_bound'] + budget['finalization_seconds_bound']
            <= budget['session_limit_seconds'])
