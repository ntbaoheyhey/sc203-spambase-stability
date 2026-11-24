"""Retrospective six-claim target-superiority analysis; Kaggle execution only."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def endpoint(values, draws):
    import numpy as np
    x = np.asarray(values, dtype=np.float64)
    if x.size < 2 or not np.isfinite(x).all():
        return dict(status='INCOMPLETE', p_value=None, p_used=1.0)
    mean = x.mean(); sd = x.std(ddof=1); n = len(x)
    if sd == 0 or not np.isfinite(sd):
        return dict(status='DEGENERATE_NO_TEST', mean=float(mean), p_value=None, p_used=1.0)
    samples = x[draws]; bootstrap_sd = samples.std(axis=1, ddof=1)
    if not np.isfinite(bootstrap_sd).all() or np.any(bootstrap_sd == 0):
        return dict(status='DEGENERATE_NO_TEST', mean=float(mean), p_value=None, p_used=1.0)
    observed = mean / (sd / np.sqrt(n))
    null_t = (samples.mean(axis=1) - mean) / (bootstrap_sd / np.sqrt(n))
    assert np.isfinite(null_t).all() and np.isfinite(observed)
    exceed = int(np.count_nonzero(null_t >= observed)); p = (1 + exceed) / (1 + len(draws))
    return dict(status='COMPLETE', n=n, mean=float(mean), sd=float(sd), t=float(observed),
                null_exceedances=exceed, p_value=p, p_used=p)


def main(spec):
    assert Path('/kaggle/input').is_dir(), 'Scientific execution is Kaggle-only'
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    started = time.perf_counter()
    assert sha('h5-payload.json') == spec['payload_sha256']
    data = json.loads(Path('h5-payload.json').read_text())
    assert [f['label'] for f in data['families']] == ['K1+', 'K2', 'K3', 'K5', 'K7a', 'K7b']
    out = Path('h5-holm'); out.mkdir()
    results = []; delta_records = []
    for family in data['families']:
        ids = family['source_ids']; regions = family['regions']
        assert len(ids) == len(set(ids)) == (64 if family['label'] == 'K1+' else 56)
        rows = {}
        for row in family['records']:
            assert row['aligned'] is False and row['source_id'] in ids
            assert row['region'] in regions and row['arm'] in [family['chosen'], family['baseline']]
            key = (row['source_id'], row['arm'], row['region'])
            assert key not in rows; rows[key] = row
        draws = np.random.default_rng(20261117).integers(0, len(ids), (10000, len(ids)))
        endpoints = {}
        for metric in ['pq', 'visqol']:
            values = []; missing = []
            for sid in ids:
                pair_deltas = []
                for region in regions:
                    a = rows.get((sid, family['chosen'], region), {}).get(metric)
                    b = rows.get((sid, family['baseline'], region), {}).get(metric)
                    if a is None or b is None or not np.isfinite(a) or not np.isfinite(b):
                        break
                    pair_deltas.append(a - b)
                if len(pair_deltas) != len(regions):
                    missing.append(sid)
                else:
                    delta = float(np.mean(pair_deltas)); values.append(delta)
                    delta_records.append(dict(label=family['label'], source_id=sid, metric=metric, delta=delta))
            if missing:
                endpoints[metric] = dict(status='INCOMPLETE', missing_sources=missing, p_value=None, p_used=1.0)
            else:
                endpoints[metric] = endpoint(values, draws)
        p_claim = min(1.0, 2 * min(endpoints[m]['p_used'] for m in ['pq', 'visqol']))
        results.append(dict(label=family['label'], n_sources=len(ids), source_ids=ids,
            chosen=family['chosen'], baseline=family['baseline'], target=family['target'],
            support=family['support'], endpoints=endpoints, p_claim=p_claim,
            original_verdict=family['original_verdict'], original_target=family['original_target'],
            source_result_sha256=family['aggregate_result_sha256']))
    order = sorted(range(6), key=lambda i: (results[i]['p_claim'], i)); previous = 0.0
    for rank, index in enumerate(order):
        adjusted = min(1.0, max(previous, (6 - rank) * results[index]['p_claim']))
        results[index]['p_holm'] = adjusted; previous = adjusted
        results[index]['holm_rank'] = rank + 1
        results[index]['h5_verdict'] = ('TARGET_SUPERIORITY_SURVIVES_HOLM' if adjusted <= .05 else 'NOT_REJECTED')
    dump(out/'source-deltas.json', delta_records)
    dump(out/'table.json', results)
    dump(out/'result.json', dict(status='COMPLETE_H5_TARGET_HOLM', study='H5',
        family_size=6, endpoints_per_claim=2, alpha=.05, bootstrap_draws=10000, seed=20261117,
        all_endpoints_complete=all(e['status']=='COMPLETE' for r in results for e in r['endpoints'].values()),
        rows=results, prereg_sha256=spec['prereg_sha256'], payload_sha256=spec['payload_sha256'],
        source_hashes=spec['source_hashes'], numpy_version=np.__version__,
        retrospective=True, original_verdicts_changed=False, composite_win_fwer='NOT_ESTABLISHED',
        official_split='train', test_accessed=False, model_calls=0, metric_calls=0,
        wall_s=time.perf_counter()-started, gpu_h=0,
        files=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.iterdir())]))
