"""Whole-functional FAD on existing DEV_FIT embeddings; Kaggle CPU only."""
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import time


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def mounted(pin):
    root = Path('/') / 'kaggle/input'
    matches = [p for p in root.rglob(pin['path']) if sha(p.read_bytes()) == pin['sha256']]
    assert len(matches) == 1, 'Ambiguous or missing immutable embedding input'
    return json.loads(matches[0].read_text())


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Statistics run on Kaggle'
    import numpy as np
    from threadpoolctl import threadpool_limits
    from src.lanes.c3.fad_cutoff_diagnostic import point
    from src.lanes.c3.independent_fad import gaussian_distance
    assert np.__version__ == '2.1.3'
    started = time.monotonic()
    for path, digest in spec['source_hashes'].items():
        assert sha(Path(path).read_bytes()) == digest
    clean, scores = mounted(spec['clean_result']), mounted(spec['score_result'])
    assert clean['status'] == scores['status'] == 'COMPLETE'
    assert clean['reference_result']['sha256'] == spec['score_result']['sha256']
    assert clean['split_lock_sha256'] == scores['split_lock_sha256'] == spec['split_lock_sha256']
    assert scores['request_sha256'] == spec['request_sha256']
    assert len(clean['rows']) == 4 and len(scores['rows']) == 84
    clean_rows = {r['source_id']: r for r in clean['rows']}
    score_rows = {(r['row_id'], r['arm']): r for r in scores['rows']}
    assert len(score_rows) == 84
    sources, arms = spec['source_ids'], spec['arms']
    assert set(clean_rows) == set(sources) and arms == ['X', 'S', 'Cv_FLOAT']
    c, a, anchor, repeat = [], {arm: [] for arm in arms}, [], []
    bindings = []
    for source in sources:
        reference = clean_rows[source]
        ids = spec['row_ids_by_source'][source]
        assert len(ids) == 7 and len(set(ids)) == 7
        c.append(reference['embedding'])
        for arm in arms:
            vectors = []
            for row_id in ids:
                row = score_rows[(row_id, arm)]
                assert row['source_id'] == source and row['score_support'] == [0, 1320960]
                assert row['scorer_binding'] == reference['scorer_binding']
                assert row['clap_recipe'] == reference['clap_recipe']
                assert row['source_hashes'] == clean['numerical_source_hashes']
                for key in ['sha256', 'pcm_float32_sha256']:
                    assert row['audio_pins']['C'][key] == reference['clean_pin'][key]
                vectors.append(row['clap_embedding'])
                bindings.append(dict(source_id=source, row_id=row_id, arm=arm,
                                     row_sha256=sha(json.dumps(row, sort_keys=True).encode())))
            a[arm].append(vectors)
        old = score_rows[(reference['row_id'], 'S')]
        assert old['audio_pins']['S'] == reference['anchor']['audio_pin']
        anchor.append(old['clap_embedding'])
        repeat.append(reference['anchor']['observed_embedding'])
    c = np.asarray(c, dtype=np.float64)
    a = {arm: np.asarray(values, dtype=np.float64) for arm, values in a.items()}
    anchor, repeat = np.asarray(anchor, dtype=np.float64), np.asarray(repeat, dtype=np.float64)
    assert c.shape == anchor.shape == repeat.shape == (4, 512)
    assert all(v.shape == (4, 7, 512) for v in a.values())
    assert all(np.isfinite(v).all() for v in [c, anchor, repeat, *a.values()])
    rng = np.random.default_rng(spec['seed'])
    plan = rng.integers(0, 4, size=(spec['bootstrap_draws'], 4))
    designs = ['paired_variants', 'deduplicated_clean', 'source_mean']
    @lru_cache(maxsize=4096)
    def functional(indices, design):
        ix = list(indices)
        ref = np.repeat(c[ix], 7, axis=0) if design == 'paired_variants' else c[ix]
        return {arm: point(a[arm][ix].mean(axis=1) if design == 'source_mean'
                           else a[arm][ix].reshape(-1, 512), ref)['value'] for arm in arms}
    @lru_cache(maxsize=1024)
    def anchor_functional(indices):
        ix = list(indices)
        before = point(anchor[ix], c[ix])['value']
        after = point(repeat[ix], c[ix])['value']
        return before, after, after - before
    def interval(values):
        assert np.isfinite(values).all()
        return np.quantile(values, [.025, .975], method='linear').tolist()
    tables, sensitivity, parity = [], [], []
    draws = {}
    with threadpool_limits(limits=2):
        # Numerical controls execute remotely alongside the actual functional.
        fixture = np.arange(40, dtype=np.float64).reshape(5, 8) / 10
        shift = np.arange(8, dtype=np.float64) / 100
        self_value = point(fixture, fixture)['value']
        shifted = point(fixture + shift, fixture)['value']
        controls = dict(self_distance=dict(value=self_value, passed=abs(self_value) < 1e-8),
                        translation=dict(value=shifted, expected=float(shift @ shift),
                                         passed=abs(shifted - shift @ shift) < 1e-8))
        assert all(v['passed'] for v in controls.values())
        for design in designs:
            points = functional(tuple(range(4)), design)
            values = {arm: np.empty(len(plan)) for arm in arms}
            for number, indices in enumerate(plan):
                current = functional(tuple(map(int, indices)), design)
                for arm in arms:
                    values[arm][number] = current[arm]
            for arm in arms:
                delta = values[arm] - values['S']
                tables.append(dict(design=design, arm=arm, reference_arm='S', n_sources=4,
                                   n_variant_pairs=28, clean_vectors=28 if design == 'paired_variants' else 4,
                                   candidate_vectors=4 if design == 'source_mean' else 28,
                                   fad=points[arm], ci95=interval(values[arm]),
                                   delta_vs_S=points[arm] - points['S'], delta_ci95=interval(delta),
                                   undefined_draws=0, bootstrap_draws=len(plan),
                                   status='EXPLORATORY_POINTWISE_SOURCE_BOOTSTRAP'))
                draws[design + '_' + arm] = values[arm]
            print(json.dumps(dict(event='FAD_DESIGN_COMPLETE', design=design)), flush=True)
        for count in [2, 3, 4]:
            for indices in itertools.combinations(range(4), count):
                values = functional(indices, 'paired_variants')
                sensitivity.append(dict(n_sources=count, source_ids=[sources[i] for i in indices],
                                        fad=values, ci95=None, scope='finite_pool_subset_sensitivity'))
        for arm in arms:
            target = np.repeat(c, 7, axis=0)
            independent = gaussian_distance(a[arm].reshape(-1, 512), target)
            pinned = functional(tuple(range(4)), 'paired_variants')[arm]
            parity.append(dict(arm=arm, pinned_cutoff_fad=pinned, no_cutoff_svd_fad=independent,
                               difference=pinned-independent, changes_primary_estimator=False))
        original, rerun, drift = anchor_functional(tuple(range(4)))
        anchor_values = np.asarray([anchor_functional(tuple(map(int, ix))) for ix in plan])
        anchor_result = dict(n_sources=4, n_pairs=4, before_fad=original, repeat_fad=rerun,
                             functional_delta=drift, functional_delta_ci95=interval(anchor_values[:, 2]),
                             before_ci95=interval(anchor_values[:, 0]), repeat_ci95=interval(anchor_values[:, 1]),
                             embedding_maximum_absolute_deltas=[clean_rows[s]['anchor']['maximum_absolute_delta']
                                                                for s in sources],
                             scope='observed CPU repeat sensitivity; not a scientific-margin pass')
    out = Path('c3-v33-fad-functional'); out.mkdir(exist_ok=False)
    draws['source_draw_indices'] = plan
    draws['anchor_before_repeat_delta'] = anchor_values
    np.savez_compressed(out / 'bootstrap_draws.npz', **draws)
    result = dict(status='COMPLETE', campaign='v33', task='D.4', profile='cached_embeddings_cpu',
                  clean_result=spec['clean_result'], score_result=spec['score_result'],
                  source_hashes=spec['source_hashes'], source_ids=sources, n_sources=4, n_pairs=28,
                  original_row_bindings=bindings, source_membership=spec['row_ids_by_source'],
                  split_lock_sha256=spec['split_lock_sha256'], request_sha256=spec['request_sha256'],
                  numerical_source_hashes=clean['numerical_source_hashes'], scorer_binding=clean['scorer_binding'],
                  clap_recipe=clean_rows[sources[0]]['clap_recipe'],
                  primary_design='paired_variants', design_definitions=spec['design_definitions'],
                  seed=spec['seed'], bootstrap_draws=len(plan),
                  source_draw_indices_i64_sha256=sha(plan.astype('<i8').tobytes()),
                  bootstrap_artifact=dict(path='c3-v33-fad-functional/bootstrap_draws.npz',
                                          sha256=sha((out / 'bootstrap_draws.npz').read_bytes()),
                                          kept_on_kaggle=True),
                  controls=controls, tables=tables, finite_pool_sensitivity=sensitivity,
                  cutoff_sensitivity=parity, anchor_repeat_sensitivity=anchor_result,
                  covariance='sample ddof1; C1 cutoff formula in pinned C3 diagnostic; candidate first',
                  precision='float64; numpy2.1.3; BLAS threads2', finite_sample_bias_removed=False,
                  null_calibrated=False, gate_eligible=False, pareto_claim=False, selection_performed=False,
                  protected_data_used=False, audio_reads=0, model_calls=0, gpu_calls=0,
                  scope='Original four-source DEV_FIT reference arms; no IAD FAD or whole gate calibration',
                  wall_s=time.monotonic()-started)
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(dict(status=result['status'], tables=len(tables), n_sources=4)), flush=True)
