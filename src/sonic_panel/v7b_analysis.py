"""Validation-only source bootstrap and metric validity analyses for F1."""

import numpy as np
from scipy.stats import spearmanr

from sonic_panel.analysis import DIRECTIONS, METRICS
from sonic_panel.metrics import frechet_distance

PAIRED = tuple(name for name in METRICS if name != 'fad_clap')
REFERENCE = ('mel_ssim', 'mr_stft', 'lsd', 'fad_clap')


class GramFrechet:
    """Same registered FAD in sample space, precomputing raw Gram matrices.

    Indexing these matrices preserves repeated sources in bootstrap samples.
    Both PSD cutoffs still use the original embedding dimension.
    """

    def __init__(self, values, target):
        values, target = np.asarray(values, dtype=np.float64), np.asarray(target, dtype=np.float64)
        if values.shape != target.shape or values.ndim != 2 or len(values) < 2:
            raise ValueError('FAD needs matched sources and at least two observations')
        if not np.isfinite(values).all() or not np.isfinite(target).all():
            raise ValueError('Nonfinite embedding')
        self.xx, self.yy, self.xy = values @ values.T, target @ target.T, values @ target.T
        self.dimension = values.shape[1]

    def __call__(self, indices):
        ix = np.ix_(indices, indices)
        xx, yy, xy = self.xx[ix], self.yy[ix], self.xy[ix]
        n = len(indices)
        mean_term = xx.mean() + yy.mean() - 2 * xy.mean()
        cx = (xx - xx.mean(axis=0) - xx.mean(axis=1)[:, None] + xx.mean()) / (n - 1)
        cxy = (xy - xy.mean(axis=0) - xy.mean(axis=1)[:, None] + xy.mean()) / (n - 1)
        eigen, vectors = np.linalg.eigh((cx + cx.T) / 2)
        eps = np.finfo(np.float64).eps * self.dimension * 10
        retained = vectors[:, eigen >= eps * max(float(eigen.max()), 1.0)]
        singular = np.linalg.svd(retained.T @ cxy, compute_uv=False)
        tolerance = eps * max(float(np.max(singular ** 2, initial=0)), 1.0)
        trace = singular[singular ** 2 >= tolerance].sum()
        variance = (np.trace(xx) - n * xx.mean() + np.trace(yy) - n * yy.mean()) / (n - 1)
        value = float(mean_term + variance - 2 * trace)
        if value < -1e-7:
            raise ValueError('Negative FAD beyond registered numerical tolerance')
        return max(0.0, value)


def bootstrap_fad(values, target, indices):
    evaluator = GramFrechet(values, target)
    exact = frechet_distance(values, target)
    checks = [np.arange(len(values)), *indices[:3]]
    errors = [abs(evaluator(sample) - frechet_distance(values[sample], target[sample])) for sample in checks]
    if max(errors) > 1e-7:
        raise ValueError('Optimized bootstrap differs from registered FAD')
    return exact, np.array([evaluator(sample) for sample in indices]), max(errors)


def compare(candidate, reference, threshold, resampled_indices):
    result = {}
    for metric in METRICS:
        direction = DIRECTIONS[metric]
        if metric == 'fad_clap':
            delta = reference['fad_value'] - candidate['fad_value']
            boot = reference['fad_boot'] - candidate['fad_boot']
        else:
            values = direction * (candidate[metric] - reference[metric])
            if not np.isfinite(values).all():
                raise ValueError('Missing metric; report unavailable rather than change the cohort')
            delta = float(values.mean())
            boot = values[resampled_indices].mean(axis=1)
        practical = max(0.01, 0.1 * reference['fad_value']) if metric == 'fad_clap' else threshold[metric]
        interval = np.percentile(boot, [2.5, 97.5]).tolist()
        result[metric] = {'directed_delta': delta, 'ci95': interval,
                          'practical_threshold': practical,
                          'practical_win': bool(delta > practical and interval[0] > 0),
                          'point_exceeds_threshold': bool(delta > practical),
                          'bootstrap_replicates': len(boot), 'n_sources': len(resampled_indices[0])}
    return result


def correlations(baseline, source):
    result = {}
    for name, values in [('baseline', baseline), ('copy_input', source),
                         ('directed_delta', {m: baseline[m] - source[m] for m in PAIRED})]:
        matrix = np.stack([DIRECTIONS[m] * values[m] for m in PAIRED], axis=1)
        correlations = spearmanr(matrix).statistic
        table = {m: {other: None for other in METRICS} for m in METRICS}
        conflicts = []
        for i, m in enumerate(PAIRED):
            for j, other in enumerate(PAIRED):
                table[m][other] = float(correlations[i, j]) if np.isfinite(correlations[i, j]) else None
                if j > i and correlations[i, j] < 0:
                    conflicts.append({'metrics': [m, other], 'spearman': float(correlations[i, j])})
        result[name] = {'matrix': table, 'negative_pairs': conflicts, 'n_sources': len(matrix)}
    result['opposite_delta_signs'] = [{'metrics': [m, other], 'n_sources': int(np.count_nonzero(
        DIRECTIONS[m] * (baseline[m] - source[m]) * DIRECTIONS[other] * (baseline[other] - source[other]) < 0))}
        for i, m in enumerate(PAIRED) for other in PAIRED[i + 1:]]
    result['fad_note'] = 'N/A: FAD is a population metric without registered per-source values.'
    return result
