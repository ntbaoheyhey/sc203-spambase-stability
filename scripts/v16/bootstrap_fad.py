"""Source-cluster bootstrap of existing run1400 embeddings; no new audio scores."""
from common import *
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from baseline_analysis import frechet


def main():
    ctx = launch('bootstrap-fad', 'scripts/v16/bootstrap_fad.py', parameters={
        'resamples': 1000, 'seed': 20261108, 'unit': 'source',
        'groups': ['all', 'single', 'double_triple'],
        'reference': 'paired clean repeated once per variant',
        'new_methods_scored': False, 'threads': 2})
    guard = mutex('bootstrap-fad')
    limits = threadpool_limits(limits=2)
    dest = OUT/'bootstrap-fad'; dest.mkdir()
    light = OUT/'local-only/run1400_handoff_light'
    mp = light/'manifest1400.csv'
    ep = light/'raw_metrics/fad_pq/clap_embeddings.npz'
    meta = pd.read_csv(mp, dtype={'source_id': str})
    emb = np.load(ep, allow_pickle=False)
    sources = sorted(meta.source_id.unique())
    assert len(sources) == 200 and len(meta) == 1400
    assert read(OUT/'baseline-analysis/fad_cache_parity.json')['max_abs_error'] < 1e-6
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        inputs=[artifact(mp), artifact(ep)],
        implementation=artifact('scripts/v16/baseline_analysis.py'),
        warning='Conditional finite-cohort uncertainty, not a population FAD correction.'))
    arrays = {}
    masks = {'all': np.ones(len(meta), dtype=bool),
             'single': meta.degradation_group.to_numpy() == 'Single',
             'double_triple': meta.degradation_group.to_numpy() != 'Single'}
    for group, mask in masks.items():
        rows = meta[mask]
        arrays[group] = {
            'clean': np.stack([emb[s+'::clean'] for s in rows.source_id]),
            **{b: np.stack([emb[s+'::'+b] for s in rows.sample_id])
               for b in ['input', 'vae', 'sonicmaster']},
            'indices': [np.flatnonzero(rows.source_id.to_numpy() == s) for s in sources]}
        assert all(len(i) == (7 if group == 'all' else 4 if group == 'single' else 3)
                   for i in arrays[group]['indices'])
    rng = np.random.default_rng(20261108)
    draws = rng.integers(len(sources), size=(1000, len(sources)))
    np.save(dest/'source_draws.npy', draws)
    results = []
    with (dest/'draws.jsonl').open('x') as stream:
        for rep, draw in enumerate(draws):
            stop()
            for group, a in arrays.items():
                idx = np.concatenate([a['indices'][i] for i in draw])
                for branch in ['input', 'vae', 'sonicmaster']:
                    value = frechet(a[branch][idx], a['clean'][idx])
                    row = dict(resample=rep, group=group, branch=branch, fad=value)
                    results.append(row)
                    stream.write(json.dumps(row)+'\n')
            stream.flush()
            if (rep+1) % 20 == 0:
                print(json.dumps(dict(utc=now(), completed=rep+1, expected=1000)), flush=True)
        os.fsync(stream.fileno())
    frame = pd.DataFrame(results)
    estimates = []
    for group, a in arrays.items():
        for branch in ['input', 'vae', 'sonicmaster']:
            values = frame[(frame.group == group) & (frame.branch == branch)].fad
            lo, hi = np.quantile(values, [.025, .975])
            estimates.append(dict(group=group, branch=branch,
                point=frechet(a[branch], a['clean']), ci_low=float(lo), ci_high=float(hi),
                bootstrap_mean=float(values.mean()), n_sources=200,
                n_samples=len(a[branch]), n_resamples=len(values)))
    summary = dict(utc=now(), status='PASS', cells=estimates,
        recipe=ctx['parameters'], new_methods_scored=False,
        limitation='Percentile source bootstrap has its own finite-sample/rank bias; '
                   'intervals are descriptive and are not evidence of paper equivalence.')
    put(dest/'result.json', summary)
    record(ctx, 'v16_bootstrap_fad', [dest/'intent.json', dest/'result.json',
        dest/'draws.jsonl', dest/'source_draws.npy'], seed=20261108,
        split='official_test', status='PASS')
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
