"""Paired source bootstrap for the prospectively defined CPU CLAP metric."""
from common import *
import ast
import csv
import numpy as np
from scipy import linalg
from threadpoolctl import threadpool_limits
import sys
sys.path.insert(0, str(Path('src').resolve()))
from sonic_panel.v7b_analysis import GramFrechet


def main():
    ctx = launch('clap-statistics', 'scripts/v15/clap_statistics.py', parameters={'seed': 15007, 'bootstrap': 10000})
    guard = mutex('metric-statistics')
    slot = mutex('heavy-cpu-slot-2')
    limits = threadpool_limits(limits=1)
    dest = OUT / 'clap-v2/statistics'
    dest.mkdir()
    result = read(OUT / 'clap-v2/core-result.json')
    assert sha(result['embedding']['path']) == result['embedding']['sha256']
    data = np.load(result['embedding']['path'], allow_pickle=False)
    array, sources, names = data['embeddings'], data['source_ids'].astype(str).tolist(), data['methods'].tolist()
    indices = np.random.default_rng(15007).integers(64, size=(10000, 64))
    with (dest / 'indices.npy').open('xb') as stream:
        np.save(stream, indices, allow_pickle=False)
    # Independently centered SciPy SVD implementation, previously audited.
    tree = ast.parse(Path('scripts/v14/fad_stability.py').read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'independent_fad')
    ns = {'np': np, 'linalg': linalg}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), 'independent_fad_svd', 'exec'), ns)
    old_rows = read(V12 / 'pilot-rows.json')
    old_map = {str(r['source_id']): i for i, r in enumerate(old_rows)}
    manifest = read(V12 / 'pilot-cache-manifest.json')
    assert sha(manifest['cache']['path']) == manifest['cache']['sha256']
    cache = np.load(manifest['cache']['path'], allow_pickle=False)
    order = [old_map[s] for s in sources]
    old_emb, old_target = cache['emb'][order], cache['target'][order]
    old_m3 = {r['source_id']: float(r['alpha']) for r in csv.DictReader((V12 / 'm4-per-source.csv').open())
              if r['method'] == 'M3_selected_OOF'}
    alphas = [0, .25, .5, .75, 1, 1.25]
    old_m3_values = np.array([old_emb[i, alphas.index(old_m3[s])] for i, s in enumerate(sources)])
    old_arrays = [old_emb[:, i] for i in range(6)] + [old_m3_values]
    rows, audits, boot_values = [], [], []
    for j, name in enumerate(names[:-1]):
        stop()
        evaluator = GramFrechet(array[:, j], array[:, -1])
        full = evaluator(np.arange(64))
        boot = []
        for b, ix in enumerate(indices):
            if b % 500 == 0:
                stop()
            value = evaluator(ix)
            boot.append(value)
            if b % 1000 == 0:
                independent = ns['independent_fad'](array[ix, j], array[ix, -1])
                error = abs(value - independent)
                audits.append({'method': name, 'replicate': b, 'abs_error': error, 'pass': error <= 1e-7})
                assert error <= 1e-7, 'Independent FAD arithmetic mismatch'
        boot = np.array(boot)
        boot_values.append(boot)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        old = GramFrechet(old_arrays[j], old_target)(np.arange(64))
        rows.append({'method': name, 'sources': 64, 'cpu_v2_fad': full, 'ci_low': lo, 'ci_high': hi,
                     't4_v1_fad_flagged': old, 'v2_minus_v1': full - old, 'bootstrap': 10000})
        print(name, full, lo, hi, 'old flagged', old, flush=True)
    with (dest / 'summary.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    boot_values = np.asarray(boot_values)
    with (dest / 'bootstrap.npy').open('xb') as stream:
        np.save(stream, boot_values, allow_pickle=False)
    rank_cpu = [r['method'] for r in sorted(rows, key=lambda r: r['cpu_v2_fad'])]
    rank_t4 = [r['method'] for r in sorted(rows, key=lambda r: r['t4_v1_fad_flagged'])]
    delta = boot_values[names.index('SonicMaster')] - boot_values[names.index('Copy')]
    independent = read(OUT / 'clap-v2/independent-repair1/result.json')
    final = {'utc': now(), 'status': 'complete', 'P13v2': independent['P13v2'], 'historical_P13': 'FAIL',
             'ranking_cpu_v2': rank_cpu, 'ranking_t4_v1_flagged': rank_t4, 'ranking_changed': rank_cpu != rank_t4,
             'independent_arithmetic': audits, 'independent_arithmetic_tolerance': 1e-7,
             'max_embedding_error': max(x['max_abs_error'] for x in independent['checks']),
             'max_independent_fad_error': max(x['abs_error'] for x in independent['fad_checks']),
             'sonic_minus_copy_ci95': np.percentile(delta, [2.5, 97.5]).tolist(),
             'scope': 'same 64 validation sources; exploratory empirical source bootstrap, not population bias correction',
             'summary': artifact(dest / 'summary.csv'), 'wall_s': time.monotonic() - ctx['start']}
    put(dest / 'result.json', final)
    record(ctx, 'v15_clap_statistics', [dest / 'result.json', dest / 'indices.npy', dest / 'bootstrap.npy'],
           metrics=[dest / 'summary.csv'])


if __name__ == '__main__':
    main()
