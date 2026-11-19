"""Locked H3 model source bootstrap and cohort FAD; execute only on Kaggle."""
import hashlib
import itertools
import json
from pathlib import Path
import time
from package_h3 import sha, OWNERS

ARMS = ['C', 'X', 'S_off', 'S_on']
REGIONS = ['head', 'tail', 'whole']
METRICS = ['pq', 'visqol', 'mel_ssim', 'kl']
MARGINS = dict(pq=-.05, visqol=-.02, mel_ssim=-.005, kl=.05, fad=.02)


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main(spec):
    assert Path('/kaggle/input').is_dir() and spec['account'] == OWNERS[spec['model']]
    LENGTHS = [spec['model']]
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pinned_fad import frechet_distance
    for name, digest in spec['source_hashes'].items(): assert sha(name) == digest
    started = time.perf_counter(); ids = spec['source_ids']; assert len(ids) == len(set(ids)) == 16
    indices = np.random.default_rng(20261119).integers(16, size=(10000, 16))
    indices_sha = hashlib.sha256(indices.astype('<i8').tobytes()).hexdigest()
    out = Path('h3-aggregate'); out.mkdir(exist_ok=False)
    scalar = {}; embeddings = {}; coverage = {label: [] for label in LENGTHS}; missing = []
    for part in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('h3-score/result.json') if sha(p) == part['sha256']]
        assert len(hits) == 1; path = hits[0]; result = json.loads(path.read_text()); label = part['model']
        assert result['status'] == 'COMPLETE_H3_LENGTH_SCORE' and result['model'] == label
        assert result['source_ids'] == part['source_ids']
        for key in ['cohort_sha256', 'prereg_sha256', 'source_pin_sha256', 'evaluator_binding']:
            assert result[key] == spec[key]
        assert result['source_hashes'] == spec['scorer_source_hashes']
        coverage[label].extend(result['source_ids'])
        for pin in result['files']:
            p = path.parent / pin['path']; assert sha(p) == pin['sha256']
            if pin['path'] == 'missing.jsonl':
                missing.extend(dict(model=label, **json.loads(line)) for line in p.read_text().splitlines())
            if not pin['path'].startswith(('rows/', 'embeddings/')): continue
            for line in p.read_text().splitlines():
                row = json.loads(line)
                assert row['source_id'] in part['source_ids'] and row['arm'] in ARMS and row['region'] in REGIONS
                assert row['support_id'] == 'h3_' + label
                key = (label, row['source_id'], row['arm'], row['aligned'], row['region'])
                target = embeddings if pin['path'].startswith('embeddings/') else scalar
                assert key not in target; target[key] = row
    assert all(coverage[label] == ids for label in LENGTHS)
    expected = set(itertools.product(LENGTHS, ids, ARMS, [False, True], REGIONS))
    assert set(scalar) <= expected and set(embeddings) <= expected

    def summary(values):
        values = np.asarray(values, dtype=np.float64); assert values.shape == (16,)
        good = np.isfinite(values); n = int(good.sum())
        base = dict(n=n, expected_n=16, missing_ids=[sid for sid, ok in zip(ids, good) if not ok],
            seed=20261119, bootstrap_draws=10000, indices_sha256=indices_sha, unit='source')
        if n != 16: return dict(base, mean=None, ci95=None, status='INCOMPLETE_FIXED_COHORT')
        draws = values[indices].mean(axis=1)
        return dict(base, mean=float(values.mean()), ci95=np.quantile(draws, [.025, .975]).tolist(), status='COMPLETE')

    tables = []; contrasts = {}; fad = {}; runtime = {}; decisions = {}; points = {}
    for label in LENGTHS:
        contrasts[label] = {}; fad[label] = {}; decisions[label] = {}
        records = spec['runtime'][label]; assert [row['source_id'] for row in records] == ids
        times = {arm: np.asarray([row['arms'][arm] for row in records], dtype=np.float64) for arm in ['S_off', 'S_on']}
        runtime[label] = dict(per_arm={arm: summary(x) for arm, x in times.items()},
            difference=summary(times['S_on']-times['S_off']),
            relative_change=summary(times['S_on']/times['S_off']-1),
            interpretation='Measured implementation path including export; no hardware-matched causal speed claim')
        matrices = {}; fdraws = {}; points[label] = {}
        for mode, aligned in [('raw', False), ('aligned', True)]:
            contrasts[label][mode] = {}
            for region, metric in itertools.product(REGIONS, METRICS):
                values = {arm: np.asarray([scalar.get((label, sid, arm, aligned, region), {}).get(metric, np.nan)
                    for sid in ids], dtype=np.float64) for arm in ARMS}
                for arm in ARMS:
                    tables.append(dict(model=label, mode=mode, region=region, metric=metric, arm=arm, **summary(values[arm])))
                contrasts[label][mode].setdefault(region, {})[metric] = summary(values['S_on']-values['S_off'])
            group = {}
            for arm in ['C', 'S_off', 'S_on']:
                rows = [embeddings.get((label, sid, arm, aligned, 'whole'), {}).get('embedding') for sid in ids]
                if all(row is not None for row in rows):
                    array = np.asarray(rows, dtype=np.float64)
                    assert array.ndim == 2 and array.shape[0] == 16 and np.isfinite(array).all()
                    group[arm] = array
            if len(group) != 3:
                fad[label][mode] = dict(n=0, mean=None, ci95=None, status='INCOMPLETE_FIXED_COHORT')
                continue
            matrices[mode] = group; fdraws[mode] = []
            points[label][mode] = {arm: frechet_distance(group[arm], group['C']) for arm in ['S_off', 'S_on']}
        with threadpool_limits(limits=2), (out / ('fad-draws-' + label + '.jsonl')).open('w') as stream:
            for draw, ix in enumerate(indices):
                record = dict(draw=draw)
                for mode, group in matrices.items():
                    values = {arm: float(frechet_distance(group[arm][ix], group['C'][ix])) for arm in ['S_off', 'S_on']}
                    record[mode] = values; fdraws[mode].append(values['S_on']-values['S_off'])
                stream.write(json.dumps(record, allow_nan=False) + '\n')
                if (draw+1) % 1000 == 0: print('H3_FAD_DRAWS_COMPLETE', label, draw+1, flush=True)
        for mode, draws in fdraws.items():
            point = points[label][mode]
            fad[label][mode] = dict(n=16, mean=float(point['S_on']-point['S_off']),
                ci95=np.quantile(draws, [.025, .975]).tolist(), arm_points=point,
                status='COMPLETE', draws=10000, seed=20261119, indices_sha256=indices_sha,
                estimate_kind='cohort_FAD_difference', engine='pinned_reference', finite_sample_bias_removed=False)
        runtime_complete = all(row['n'] == 16 and row['ci95'] is not None for row in runtime[label]['per_arm'].values())
        for mode in ['raw', 'aligned']:
            block = contrasts[label][mode]; f = fad[label][mode]
            required = [block['tail'][m] for m in ['pq', 'visqol']] + [block['whole'][m] for m in METRICS] + [f]
            if not runtime_complete or not all(row.get('n') == 16 and row.get('ci95') is not None for row in required):
                decisions[label][mode] = dict(verdict='INCOMPLETE', reason='Missing fixed-cohort metric, FAD or runtime')
                continue
            endpoints = [m for m in ['pq', 'visqol'] if block['tail'][m]['ci95'][0] > 0]
            ni = {m: (block['whole'][m]['ci95'][1] <= MARGINS[m] if m == 'kl'
                else block['whole'][m]['ci95'][0] >= MARGINS[m]) for m in METRICS}
            ni['fad'] = f['ci95'][1] <= MARGINS['fad']
            decisions[label][mode] = dict(verdict='WIN' if endpoints and all(ni.values()) else 'NULL',
                winning_endpoints=endpoints, whole_noninferiority=ni, margins=MARGINS)
    label = spec['model']
    alias = label == 'apollo'
    assert (spec['control_alias_verified_source_ids'] == ids) == alias
    verdict = decisions[label]['raw']['verdict']
    if alias:
        verdict = 'NULL_STRUCTURAL_IDENTICAL_PLAN'
    hardware_valid = (len(spec['runtime_hardware']) == 2
        and all('T4' in row['gpu'] and row['dtype'] == 'float32' for row in spec['runtime_hardware']))
    runtime_ci = runtime[label]['difference']['ci95']
    runtime[label]['speedup_confirmed'] = bool(not alias and hardware_valid and runtime_ci and runtime_ci[1] < 0)
    runtime[label]['interpretation'] = 'Same worker/GPU source pairs, balanced order; setup reported separately'
    runtime[label]['hardware_valid'] = hardware_valid
    if not hardware_valid:
        verdict = 'INCOMPLETE'
    write(out / 'scalar-tables.json', tables); write(out / 'missing.json', missing)
    write(out / 'result.json', dict(status='COMPLETE_H3_MODEL_AGGREGATE', study='H3', model=spec['model'], source_pin_sha256=spec['source_pin_sha256'],
        source_ids=ids, n_sources=16, source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'], evaluator_binding=spec['evaluator_binding'],
        bootstrap_draws=10000, seed=20261119, indices_sha256=indices_sha,
        official_split='train', fresh_test_accessed=False, embedding_transport=False,
        verdict=verdict, decisions=decisions, contrasts=contrasts, fad=fad,
        runtime=runtime, control_alias_verified_source_ids=spec['control_alias_verified_source_ids'],
        runtime_hardware=spec['runtime_hardware'], model_load_s=spec['model_load_s'],
        files=[dict(path=p.name, sha256=sha(p)) for p in sorted(out.iterdir()) if p.is_file()],
        model_calls=0, metric_calls=0, bootstrap_calls=1, wall_s=time.perf_counter()-started,
        limitations=['Reused TRAIN16, not fresh confirmation', 'Pointwise CIs; FAD16 retains finite-sample bias',
            'Configured28s/15s/2s; no full-song or ecosystem prevalence claim',
            'Predicted metrics, no human listening', 'Native preprocessing differs by model',
            'Resemble speech-to-music domain shift; low-level settings differ from wrapper defaults']))


if __name__ == '__main__': raise RuntimeError('Use committed Kaggle package')
