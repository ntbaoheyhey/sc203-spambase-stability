"""Prospective G3 grid and exact finite-grid functional ANOVA; no model fit."""
import hashlib
import itertools
import math
import numpy as np


KNOBS = ('steps', 'loudness_weight', 'envelope_weight')
LEVELS = ((20, 40, 60), (.05, .1, .2), (.05, .1, .2))
SOURCE_COUNTS = (6, 12, 24)
SEED = 20261110


def grid():
    return [dict(zip(KNOBS, values)) for values in itertools.product(*LEVELS)]


def sources_for_rung(sources, rung):
    assert rung in (0, 1, 2)
    assert len(sources) == len(set(sources)) == 24
    ordered = sorted(sources, key=lambda s: (hashlib.sha256((str(SEED)+':'+s).encode()).hexdigest(), s))
    return ordered[:SOURCE_COUNTS[rung]]


def finite_grid_fanova(observations):
    """Uniform product measure on the complete first-rung 3x3x3 grid.

    All outcomes must use the same six train sources. Later survivor outcomes
    cannot enter this decomposition: they have different support and selection.
    A saturated finite-grid decomposition needs no trained surrogate model.
    """
    assert len(observations) == 27
    tensor = np.empty((3, 3, 3), dtype=float)
    seen = set()
    common = None
    for row in observations:
        assert row['official_split'] == 'train' and row['rung'] == 0
        support = tuple(sorted(row['sources']))
        assert len(support) == len(set(support)) == 6
        if common is None: common = support
        assert support == common, 'Different fidelities cannot be pooled'
        assert set(row['config']) == set(KNOBS)
        index = tuple(levels.index(row['config'][knob]) for knob, levels in zip(KNOBS, LEVELS))
        assert index not in seen
        seen.add(index)
        tensor[index] = row['source_mean_ssim']
    assert len(seen) == tensor.size and np.isfinite(tensor).all()
    mean = float(tensor.mean())
    total = float(np.mean((tensor-mean)**2))
    components = {(): np.full((1, 1, 1), mean)}
    records = []
    for order in range(1, 4):
        for subset in itertools.combinations(range(3), order):
            complement = tuple(i for i in range(3) if i not in subset)
            effect = tensor.mean(axis=complement, keepdims=True) if complement else tensor.copy()
            for smaller, values in components.items():
                if set(smaller) < set(subset): effect = effect-values
            components[subset] = effect
            variance = float(np.mean(effect**2))
            records.append(dict(knobs=[KNOBS[i] for i in subset], order=order,
                variance=variance, fraction=variance/total if total > 1e-24 else None))
    assert math.isclose(sum(r['variance'] for r in records), total, rel_tol=1e-10, abs_tol=1e-24)
    return dict(status='COMPLETE' if total > 1e-24 else 'CONSTANT_RESPONSE',
        estimand='Uniform finite-grid variance on six common dev-2 sources',
        source_count=6,configurations=27,source_mean_ssim=mean,total_variance=total,
        components=records,surrogate_trained=False,
        limitation='Descriptive finite grid; six-source fidelity, no extrapolation or causal hyperparameter importance')
