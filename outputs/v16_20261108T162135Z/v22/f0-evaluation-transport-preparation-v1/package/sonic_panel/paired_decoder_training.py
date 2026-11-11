"""Prospective matched FGD/DFT sampling and budget contracts (v22).

No data/model loading, quota lookup, launch, or scientific gate is performed.
The existing v21 four-hour implementation and all archived bundles are intact.
"""
from collections import defaultdict
import hashlib
import json
import math

import numpy as np
import torch

from sonic_panel.fgd_budget import nonnegative, require
from sonic_panel.fgd_training import condition_augmentation, perturbed_clean_latents

ARMS = ('FGD', 'DFT')
ACCOUNTS = ('aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique',
            'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710')


def stream_seed(seed, step, domain):
    require(type(seed) is int and seed >= 0 and type(step) is int and step > 0,
            'A nonnegative seed and positive fixed step are required')
    require(domain in ('windows', 'latent', 'condition', 'condition_modes'), 'Unknown RNG domain')
    raw = json.dumps(['SC203_V22_PAIRED_ORACLE', seed, step, domain], separators=(',', ':')).encode()
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], 'little') % (2**63 - 1)


def window_schedule(rows, seed, step, batch_size, latent_frames, window):
    """Source-balanced paired windows, invariant to manifest iteration order."""
    require(type(batch_size) is int and batch_size > 0 and type(window) is int
            and type(latent_frames) is int and 0 < window <= latent_frames, 'Invalid window shape')
    groups, seen = defaultdict(list), set()
    for row in rows:
        require(row['official_split'] == 'train' and row['role'] == 'fgd-train', 'Training split only')
        require(row['id'] not in seen, 'Duplicate sample')
        seen.add(row['id'])
        groups[row['source_id']].append(row['id'])
    require(bool(groups) and all(len(v) == 7 for v in groups.values()), 'Complete seven-variant sources required')
    groups = {key: sorted(value) for key, value in groups.items()}
    sources = sorted(groups)
    rng = np.random.default_rng(stream_seed(seed, step, 'windows'))
    schedule = []
    for _ in range(batch_size):
        source = sources[int(rng.integers(len(sources)))]
        sample = groups[source][int(rng.integers(7))]
        offset = int(rng.integers(latent_frames-window+1))
        schedule.append(dict(source_id=source, sample_id=sample, offset=offset))
    return schedule


def oracle_latents(clean_latents, sigma, seed, step):
    require(clean_latents.ndim == 3 and clean_latents.dtype == torch.float32
            and min(clean_latents.shape) > 0 and bool(torch.isfinite(clean_latents).all()),
            'Finite nonempty float32 clean latents required')
    require(type(sigma) in (int, float) and math.isfinite(sigma) and sigma >= 0, 'Invalid calibrated sigma')
    generator = torch.Generator(device=clean_latents.device).manual_seed(stream_seed(seed, step, 'latent'))
    return perturbed_clean_latents(clean_latents, sigma, generator)


def fgd_condition(x, clean, probabilities, seed, step):
    require(x.shape == clean.shape and x.ndim == 3 and min(x.shape) > 0
            and x.dtype == clean.dtype == torch.float32 and x.device == clean.device
            and bool(torch.isfinite(x).all()) and bool(torch.isfinite(clean).all()), 'Invalid paired waveforms')
    require(list(probabilities) == [0.8, 0.1, 0.1], 'Condition schedule differs from the locked recipe')
    rng = np.random.default_rng(stream_seed(seed, step, 'condition_modes'))
    modes = torch.tensor(rng.choice(3, size=x.shape[0], p=probabilities), device=x.device)
    generator = torch.Generator(device=x.device).manual_seed(stream_seed(seed, step, 'condition'))
    return condition_augmentation(x, clean, modes, generator), modes


def forward_arm(arm, model, z, *, condition=None, prompts=None):
    require(arm in ARMS, 'Unknown decoder arm')
    if arm == 'DFT':
        require(condition is None and prompts is None, 'DFT must not receive waveform or text')
        return model(z, strength=1)
    require(condition is not None and prompts is not None, 'FGD conditioning missing')
    return model(z, condition, prompts, strength=1)


def validate_arm_budget(feasibility, execution, training, arm):
    require(arm in ARMS and feasibility.get('arm') == execution.get('arm') == arm,
            'Independent arm accounting required')
    require(feasibility['status'] == 'PASS' and feasibility['account'] in ACCOUNTS,
            'Verified allowed-account feasibility required')
    require(execution['total_t4_hour_cap'] == 8, 'v22 cap is eight allocated T4-hours per arm')
    count, timeout = feasibility['t4_count'], feasibility['session_limit_seconds']
    require(type(count) is int and count in (1, 2) and execution['t4_count'] == count,
            'Bind actual T4 allocation')
    require(type(timeout) is int and 0 < timeout <= 43200 and execution['remote_timeout_seconds'] == timeout,
            'Remote hard timeout mismatch')
    prior = nonnegative(feasibility['prior_f0_t4_seconds'], 'prior arm usage')
    reserved = nonnegative(feasibility['other_f0_reserved_t4_seconds'], 'other arm reservations')
    require(feasibility['prior_f0_accounting_complete'] is True, 'Unreconciled prior arm attempts')
    cost = count * timeout
    require(prior + reserved + cost <= 8*3600, 'Cumulative arm allocation exceeds eight T4-hours')
    available = nonnegative(feasibility['available_t4_hours'], 'actual quota')
    reservation = nonnegative(feasibility['required_t4_hours'], 'reservation')
    require(cost/3600 <= reservation <= available, 'Actual quota/reservation must cover the full allocation')
    bounds = {k: nonnegative(feasibility[k+'_seconds_bound'], k) for k in ('setup', 'step', 'finalization')}
    train = nonnegative(training['max_training_seconds'], 'training bound')
    require(min(*bounds.values(), train) > 0, 'Positive measured bounds required')
    steps, interval = training['max_steps'], training['checkpoint_seconds']
    require(type(steps) is int and steps > 0 and steps*bounds['step'] <= train,
            'Fixed matched step count must fit the measured training envelope')
    require(type(interval) in (int, float) and math.isfinite(interval) and interval > 0
            and interval+bounds['step'] <= 1800, 'Checkpoint delay can exceed thirty minutes')
    # Step bound must include amortized checkpoint I/O, declared by the profiler.
    require(feasibility.get('step_bound_includes_checkpoint_io') is True,
            'Profile must include checkpoint I/O in training bounds')
    total = train + sum(bounds.values())
    projected = nonnegative(feasibility['projected_session_seconds'], 'projected session')
    require(total <= projected <= timeout, 'Complete profiled job does not fit')
    return dict(status='VERIFIED_CONSERVATIVE_V22_F0_BUDGET', arm=arm, allocated_t4_count=count,
        session_limit_seconds=timeout, full_session_t4_seconds=cost,
        prior_f0_t4_seconds=prior, other_f0_reserved_t4_seconds=reserved,
        maximum_total_f0_t4_seconds=prior+reserved+cost, maximum_total_f0_t4_hours=(prior+reserved+cost)/3600,
        training_seconds_bound=train, **{k+'_seconds_bound': v for k,v in bounds.items()},
        quota_checked_here=False, reservation_created=False)


def validate_matched_plans(plans):
    require(set(plans) == set(ARMS), 'Both arms must have independently bound plans')
    budgets = {arm: validate_arm_budget(p['feasibility'], p['execution'], p['training'], arm)
               for arm, p in plans.items()}
    left, right = (plans[arm] for arm in ARMS)
    require(left['training'] == right['training'], 'Matched optimizer, seed, steps and recipe required')
    fields = ('train_manifest_sha256', 'dev_manifest_sha256', 'select_manifest_sha256',
              'sigma_receipt_sha256', 'vae_weights_sha256', 'metric_binding', 'phase_r_analysis_sha256')
    for key in fields:
        value = left[key]
        require(isinstance(value, str) and len(value) == 64 and set(value) <= set('0123456789abcdef')
                and value == right[key], 'Matched provenance binding required: '+key)
    require(left['trainable_parameters'] == right['trainable_parameters'] == 182099,
            'Measured matched adapter capacity required')
    require(budgets['FGD']['full_session_t4_seconds'] == budgets['DFT']['full_session_t4_seconds'],
            'Matched allocated session budgets required')
    return budgets
