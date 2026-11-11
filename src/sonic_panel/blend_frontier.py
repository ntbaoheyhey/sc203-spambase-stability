"""Fixed X/S blend reporting: no metric, model, file or selection interface.

Callers must verify original waveform/result seals and the pinned runtime.
These routines validate numerical support; they do not establish provenance.
"""
from collections import Counter
import hashlib

import numpy as np

GRID = tuple(range(11))
METRICS = ('ssim', 'pq', 'kl_x1000', 'visqol')
CONTRACT = 'SC203_V22_FIXED_X_S_BLEND_REPORT_V1'
BOOTSTRAP_SEED = 20261111
BOOTSTRAP_RESAMPLES = 10000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blend_interior(x, s, index):
    """Blend decoded PCM16 samples in float64; endpoints must reuse originals."""
    require(type(index) is int and 1 <= index <= 9, 'Endpoints reuse sealed X/S; interior index must be 1..9')
    require(isinstance(x, np.ndarray) and isinstance(s, np.ndarray)
            and x.dtype == s.dtype == np.float64 and x.shape == s.shape
            and x.ndim == 2 and x.shape[1] == 2 and x.shape[0] > 0,
            'Expected matching stereo float64 decoded PCM waveforms')
    require(np.isfinite(x).all() and np.isfinite(s).all(), 'Nonfinite blend input')
    require(np.all(x >= -1) and np.all(x < 1) and np.all(s >= -1) and np.all(s < 1),
            'Expected original PCM16 amplitude range; no input repair')
    alpha = index / 10.0
    return alpha*x + (1.0-alpha)*s


def metric_vector(score):
    values = []
    for key in METRICS:
        value = score[key]
        require(type(value) in (int, float) and np.isfinite(value), 'Missing/nonfinite scalar '+key)
        values.append(float(value))
    # The pinned finite-precision upstream recipe has sealed small negative
    # values. Keep their signed values exactly; do not clamp or rescore them.
    return np.asarray(values, dtype=np.float64)


def complete_source_arrays(manifest, frontier_records, arm_records):
    """Require every seven-variant cluster; never combine dev and select."""
    role = manifest['role']
    require(role in ('fgd-dev', 'fgd-select'), 'Only official-train dev/select reports')
    count = {'fgd-dev': 64, 'fgd-select': 32}[role]
    expected = {row['id']: row for row in manifest['rows']}
    counts = Counter(row['source_id'] for row in manifest['rows'])
    require(len(expected) == len(manifest['rows']) == 7*count and len(counts) == manifest['sources'] == count
            and set(counts.values()) == {7}, 'Full unique manifest support required')
    require(all(row['role'] == role and row['official_split'] == 'train' for row in expected.values()),
            'No validation/test or mixed roles')
    sources = sorted(counts)

    def indexed(records):
        values = {row['sample_id']: row for row in records}
        require(len(values) == len(records) and set(values) == set(expected), 'Incomplete or duplicate report support')
        for sample, row in values.items():
            metadata = expected[sample]
            require(row['source_id'] == metadata['source_id'] and row['role'] == role
                    and row['official_split'] == 'train', 'Changed source/split/role')
        return values

    frontier = indexed(frontier_records)
    arms = {name: indexed(rows) for name, rows in arm_records.items()}
    require(arms and all(isinstance(name, str) and name for name in arms), 'Explicit named arm required')
    grid = []
    candidates = {name: [] for name in arms}
    for source in sources:
        samples = sorted(key for key, row in expected.items() if row['source_id'] == source)
        cluster = []
        for sample in samples:
            scores = frontier[sample]['scores']
            require(set(scores) == {str(index) for index in GRID}, 'All eleven fixed alpha points required')
            cluster.append([metric_vector(scores[str(index)]) for index in GRID])
        grid.append(np.mean(cluster, axis=0))
        for name, values in arms.items():
            candidates[name].append(np.mean([metric_vector(values[sample]['scores']) for sample in samples], axis=0))
    return sources, np.asarray(grid), {name: np.asarray(values) for name, values in candidates.items()}


def matched_envelope(frontier, arm):
    """Keep alpha adjacency even when Mel-SSIM reverses direction."""
    frontier, arm = np.asarray(frontier, dtype=np.float64), np.asarray(arm, dtype=np.float64)
    require(frontier.shape == (11, 4) and arm.shape == (4,)
            and np.isfinite(frontier).all() and np.isfinite(arm).all(), 'Finite fixed-grid means required')
    target = float(arm[0])
    brackets = []
    for index in range(10):
        left, right = frontier[index], frontier[index+1]
        low, high = sorted((left[0], right[0]))
        if not low <= target <= high:
            continue
        # At a vertical segment both endpoints are needed: coordinate envelopes
        # can come from opposite ends, and neither is one combined waveform.
        weights = (0.0, 1.0) if left[0] == right[0] else ((target-left[0])/(right[0]-left[0]),)
        for weight in weights:
            comparator = (1.0-weight)*left + weight*right
            delta = np.array([arm[1]-comparator[1], comparator[2]-arm[2], arm[3]-comparator[3]])
            brackets.append(dict(alpha_low=index/10.0, alpha_high=(index+1)/10.0,
                fraction=float(weight), comparator=dict(zip(METRICS, map(float, comparator))),
                quality_advantage=dict(zip(METRICS[1:], map(float, delta))),
                arm_jointly_dominates=bool(np.all(delta >= 0) and np.any(delta > 0)),
                arm_strictly_better_all_quality=bool(np.all(delta > 0))))
    # Original-point Pareto statements include Mel-SSIM and require no interpolation.
    direction = np.array([1.0, 1.0, -1.0, 1.0])
    differences = (arm[None, :]-frontier)*direction
    actual = dict(arm_dominates_alphas=[index/10.0 for index, d in enumerate(differences)
                  if np.all(d >= 0) and np.any(d > 0)],
                  arm_dominated_by_alphas=[index/10.0 for index, d in enumerate(differences)
                  if np.all(d <= 0) and np.any(d < 0)])
    result = dict(contract=CONTRACT, target_mel_ssim=target, brackets=brackets,
        nearest_measured_mel_distance=float(np.min(np.abs(frontier[:, 0]-target))),
        actual_grid_dominance=actual, extrapolated=False, new_metric_calls=0,
        coordinate_envelope_is_single_waveform=False)
    if not brackets:
        result.update(status='OUTSIDE_MEASURED_RANGE', envelope=None, quality_advantage=None,
                      strictly_above_sampled_interpolated_envelope=None)
        return result
    values = np.asarray([[r['comparator'][key] for key in METRICS[1:]] for r in brackets])
    envelope = np.asarray([np.max(values[:, 0]), np.min(values[:, 1]), np.max(values[:, 2])])
    delta = (arm[1:]-envelope)*np.array([1.0, -1.0, 1.0])
    result.update(status='MATCHED_SAMPLED_INTERPOLATED_ENVELOPE',
        envelope=dict(zip(METRICS[1:], map(float, envelope))),
        quality_advantage=dict(zip(METRICS[1:], map(float, delta))),
        strictly_above_sampled_interpolated_envelope=bool(np.all(delta > 0)))
    return result


def bootstrap_report(source_grid, source_arms, *, resamples=BOOTSTRAP_RESAMPLES, seed=BOOTSTRAP_SEED):
    """Use identical whole-source draws for every alpha and candidate arm."""
    grid = np.asarray(source_grid, dtype=np.float64)
    require(grid.ndim == 3 and grid.shape[1:] == (11, 4) and grid.shape[0] >= 2
            and np.isfinite(grid).all(), 'Complete finite source-grid array required')
    arms = {name: np.asarray(values, dtype=np.float64) for name, values in source_arms.items()}
    require(arms and all(values.shape == (len(grid), 4) and np.isfinite(values).all() for values in arms.values()),
            'Every arm must use the same complete source support')
    require(type(resamples) is int and resamples > 0 and type(seed) is int and seed >= 0, 'Invalid bootstrap configuration')
    draws = np.random.default_rng(seed).integers(len(grid), size=(resamples, len(grid)))
    points = {name: matched_envelope(grid.mean(axis=0), values.mean(axis=0)) for name, values in arms.items()}
    advantages = {name: [] for name in arms}
    for draw in draws:
        frontier = grid[draw].mean(axis=0)
        for name, values in arms.items():
            comparison = matched_envelope(frontier, values[draw].mean(axis=0))
            if comparison['quality_advantage'] is not None:
                advantages[name].append([comparison['quality_advantage'][key] for key in METRICS[1:]])
    reports = {}
    for name, point in points.items():
        values = np.asarray(advantages[name], dtype=np.float64)
        valid = len(values)
        intervals = {}
        for index, metric in enumerate(METRICS[1:]):
            bounds = np.percentile(values[:, index], [2.5, 97.5]).tolist() if valid else [None, None]
            intervals[metric] = dict(ci_low=bounds[0], ci_high=bounds[1], valid_draws=valid,
                missing_draws=resamples-valid, interpretation='DESCRIPTIVE_CONDITIONAL_ON_BRACKETING' if valid < resamples else 'DESCRIPTIVE_SOURCE_BOOTSTRAP')
        reports[name] = dict(point=point, advantage_intervals=intervals,
            all_draws_bracketed=valid == resamples, out_of_range_draws=resamples-valid,
            missing_draws_imputed=False)
    return dict(contract=CONTRACT, metric_order=list(METRICS), kl_scale='KL x 1000',
        sources=len(grid), resamples=resamples, seed=seed,
        draw_indices_sha256=hashlib.sha256(np.ascontiguousarray(draws, dtype='<i8').tobytes()).hexdigest(),
        arms=reports, selection=False, new_gate=False, metric_calls=0,
        limitation='Measured eleven-point grid and adjacent-alpha interpolation only; no continuous-frontier or main-method switch conclusion')
