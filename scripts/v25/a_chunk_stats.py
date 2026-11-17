"""Descriptive Phase A statistics; execution is restricted to Kaggle workers."""
import numpy as np
from method_v25i_stats import fad, reference_fad

METRICS = ('ssim', 'kl_x1000', 'pq', 'visqol')
SEED = 20261118


def scalar_value(score, metric):
    value = score[metric]['value'] if metric == 'visqol' else score[metric]
    assert np.isfinite(value), 'Nonfinite primary metric'
    return float(value)


def interval(values, indices):
    values = np.asarray(values, dtype=np.float64)
    assert values.ndim == 1 and np.isfinite(values).all()
    return dict(mean=float(values.mean()),
                ci95=np.quantile(values[indices].mean(axis=1), [.025, .975]).tolist())


def validate_rows(rows, matrix, source_ids, binding):
    expected = set(source_ids)
    assert len(expected) == len(source_ids) == 64
    configs = {r['id']: r for r in matrix['configs']}
    assert len(configs) == 62
    indexed = {}
    for row in rows:
        cid, sid = row['config_id'], row['source_id']
        assert cid in configs and sid in expected
        assert row['official_split'] == 'train'
        assert row['params'] == configs[cid]['params']
        assert row['metric_binding'] == binding
        assert row['common_frames'] == 1320960 and row['trim_frames'] == 2040
        assert sid not in indexed.setdefault(cid, {}), 'Duplicate config/source'
        for arm in ('scores', 'clean', 'input'):
            for metric in METRICS:
                scalar_value(row[arm], metric)
            embedding = np.asarray(row[arm]['clap'], dtype=np.float64)
            assert embedding.shape == (512,) and np.isfinite(embedding).all()
        indexed[cid][sid] = row
    complete = {cid: [group[sid] for sid in source_ids]
                for cid, group in indexed.items() if set(group) == expected}
    incomplete = {cid: len(group) for cid, group in indexed.items() if set(group) != expected}
    assert complete, 'No config has all 64 sources; do not report quality'
    return complete, incomplete


def summarize(rows, reference=None, fad_engine='thin_svd'):
    assert fad_engine in ['thin_svd', 'pinned_reference']
    evaluate = reference_fad if fad_engine == 'pinned_reference' else fad
    assert len(rows) == 64 and len({r['source_id'] for r in rows}) == 64
    if reference is not None:
        assert [r['source_id'] for r in rows] == [r['source_id'] for r in reference]
        # Containers can differ by owner. Equal decoded controls must still give
        # the pinned values; do not mistake a transport header for audio drift.
        for row, ref in zip(rows, reference):
            for arm in ('clean', 'input'):
                assert np.max(np.abs(np.array(row[arm]['clap']) - ref[arm]['clap'])) <= 1e-6
                for metric in METRICS:
                    tolerance = 1e-4 if metric == 'pq' else 1e-6
                    assert abs(scalar_value(row[arm], metric) - scalar_value(ref[arm], metric)) <= tolerance
    scalar_indices = np.random.default_rng(SEED).integers(64, size=(10000, 64))
    fad_indices = np.random.default_rng(SEED + 1).integers(64, size=(2000, 64))
    arms = {'output': [r['scores'] for r in rows], 'input': [r['input'] for r in rows]}
    if reference is not None:
        arms['S_O00'] = [r['scores'] for r in reference]
    absolute, contrasts = {}, {}
    for metric in METRICS:
        arrays = {name: np.array([scalar_value(s, metric) for s in scores]) for name, scores in arms.items()}
        for name, value in arrays.items():
            absolute.setdefault(name, {})[metric] = interval(value, scalar_indices)
            if name != 'output':
                contrasts.setdefault(name, {})[metric] = interval(arrays['output'] - value, scalar_indices)
    clean = np.array([r['clean']['clap'] for r in rows], dtype=np.float64)
    embeddings = {name: np.array([r['clap'] for r in scores], dtype=np.float64) for name, scores in arms.items()}
    point, draws, parity = {}, {}, {}
    for name, values in embeddings.items():
        accelerated = fad(values, clean)
        pinned = reference_fad(values, clean)
        parity[name] = abs(accelerated - pinned)
        if fad_engine == 'thin_svd':
            assert parity[name] < 1e-6, 'Actual-cohort FAD parity failed'
        point[name] = pinned if fad_engine == 'pinned_reference' else accelerated
        draws[name] = np.array([evaluate(values[ix], clean[ix]) for ix in fad_indices])
        absolute[name]['fad'] = dict(mean=point[name], ci95=np.quantile(draws[name], [.025, .975]).tolist())
    for name in embeddings:
        if name != 'output':
            contrasts[name]['fad'] = dict(mean=point['output'] - point[name],
                ci95=np.quantile(draws['output'] - draws[name], [.025, .975]).tolist())
    return dict(absolute=absolute, contrasts=contrasts, fad_parity=parity,
                fad_engine=fad_engine, accelerated_fad_used=fad_engine=='thin_svd',
                n_sources=64, scalar_draws=10000, fad_draws=2000, seed=SEED,
                unit='source', ci_scope='descriptive, unadjusted; no WIN decision',
                fad_limitation='finite-n set-level estimate; bootstrap does not remove bias')
