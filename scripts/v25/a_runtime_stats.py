"""Descriptive inference timing; statistics run only on Kaggle."""
from copy import deepcopy
import math
import numpy as np


def bind_rows(rows, configs, cohort, projection):
    definitions = {c['id']: c for c in configs}
    items = {r['id']: r for r in cohort}
    assert len(definitions) == len(configs) and len(items) == len(cohort)
    assert all(r['official_split'] == 'train' for r in cohort)
    plans = {c['id']: c for c in projection['configs']}
    assert set(plans) == set(definitions)
    result, seen = [], set()
    for original in rows:
        row = deepcopy(original)
        assert row['item_id'] in items
        item = items[row['item_id']]
        assert row['source_id'] == item['source_id']
        assert row['official_split'] == 'train'
        assert row['origin'] in ['pilot', 'sweep']
        cid = row['config_id']
        if row['origin'] == 'pilot':
            matches = [c['id'] for c in plans.values()
                       if c['params'] == row['params'] and
                       c['reused'].get(row['item_id']) == dict(file=row['file'], sha256=row['sha256'])]
            assert len(matches) == 1, 'Pilot alias must match locked params/item/file/SHA'
            cid = matches[0]
        assert cid in definitions and row['params'] == definitions[cid]['params']
        assert row['item_id'] in plans[cid]['selected_item_ids']
        if row['origin'] == 'sweep':
            assert row['item_id'] not in plans[cid]['reused'], 'Reused audio must not be rerun'
        key = (cid, row['source_id'])
        assert key not in seen, 'Duplicate configuration/source timing'
        seen.add(key)
        row['inference_config_id'] = row['config_id']
        row['config_id'] = cid
        assert len(row['sha256']) == len(row['result_sha256']) == 64
        assert row['run_id'] and row['source_job'] and row['kernel_ref']
        for field in ['engine_wall_s', 'load_s', 'export_s']:
            assert math.isfinite(row[field]) and row[field] >= 0, 'Invalid timing'
        assert row['load_s'] <= row['engine_wall_s'], 'Load interval cannot exceed raw wall'
        result.append(row)
    return result


def describe(values, draws):
    values = np.asarray(values, dtype=np.float64)
    assert values.ndim == 1 and np.isfinite(values).all()
    assert draws.shape[1] == len(values)
    return dict(mean=float(values.mean()), median=float(np.median(values)),
                ci95=np.quantile(values[draws].mean(axis=1), [.025, .975]).tolist(),
                n_sources=len(values))


def summarize(rows, configs, source_ids, n_resamples=10000, seed=20261118):
    assert len(source_ids) == len(set(source_ids)) and len(source_ids) >= 2
    ids = [c['id'] for c in configs]
    assert len(ids) == len(set(ids))
    grouped = {cid: {} for cid in ids}
    for row in rows:
        cid, sid = row['config_id'], row['source_id']
        assert cid in grouped and sid in source_ids and sid not in grouped[cid]
        grouped[cid][sid] = row
    draws = np.random.default_rng(seed).integers(len(source_ids), size=(n_resamples, len(source_ids)))
    complete = {cid for cid, data in grouped.items() if set(data) == set(source_ids)}
    summaries = {}
    for cid in ids:
        data = grouped[cid]
        summary = dict(status='COMPLETE' if cid in complete else 'PENDING_COVERAGE',
                       n_sources=len(data), expected_sources=len(source_ids),
                       missing_sources=[sid for sid in source_ids if sid not in data])
        if cid in complete:
            for field in ['engine_wall_s', 'load_s', 'export_s']:
                values = [data[sid][field] for sid in source_ids]
                assert np.isfinite(values).all() and min(values) >= 0
                summary[field] = describe(values, draws)
            summary['n_lazy_load_rows'] = sum(data[sid]['load_s'] > 0 for sid in source_ids)
            summary['source_jobs'] = sorted({r['source_job'] for r in data.values()})
            if 'O00' in complete:
                delta = [data[sid]['engine_wall_s'] - grouped['O00'][sid]['engine_wall_s'] for sid in source_ids]
                summary['paired_delta_vs_O00_s'] = describe(delta, draws)
            else:
                summary['paired_delta_vs_O00_s'] = None
        summaries[cid] = summary
    return dict(configs=summaries, complete_configs=sorted(complete),
                missing_configs=sorted(set(ids) - complete), n_resamples=n_resamples, seed=seed,
                definition='Raw per-item Engine.infer wall; includes any lazy VAE load; excludes external preload, input read, export and queue',
                ci_scope='Paired source percentile bootstrap conditional on observed sessions; not between-session timing uncertainty',
                baseline_status='COMPLETE' if 'O00' in complete else 'PENDING_COVERAGE',
                selection=False, causal_speed_claim=False, fanova_run=False)
