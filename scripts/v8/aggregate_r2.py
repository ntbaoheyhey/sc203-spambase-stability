"""Aggregate only recognized R2 evidence; resume immutable bootstrap artifacts."""
import argparse
import math
from pathlib import Path

import numpy as np

from sonic_refine.common import read_json, read_jsonl, write_json, sha, digest, now
from sonic_panel.metrics import frechet_distance
from sonic_v8.statistics import bootstrap_scalar, weighted_frechet, decide_table, match_cell, same_direction

OUT = Path('outputs/v8_20261107T051659Z')
ROLES = ['baseline', 'input', 'target']
REPS = 10000
SEED = 9203


def save_array_once(path, values):
    if path.exists():
        assert np.array_equal(np.load(path, allow_pickle=False), values)
        return
    tmp = path.with_suffix('.part')
    with tmp.open('wb') as stream:
        np.save(stream, values, allow_pickle=False)
    tmp.replace(path)


def gather():
    assert not Path('STOP').exists()
    manifest = read_jsonl(OUT / 'r2-manifest.jsonl')
    assert len(manifest) == len({r['source_id'] for r in manifest}) == 474
    registry = read_jsonl(OUT / 'registry.jsonl')
    assert len(registry) == len({tuple(r['key']) for r in registry}) == 1422
    registered = {tuple(r['key']): r for r in registry}
    metrics = {role: [] for role in ROLES}
    embeddings = {kind: {role: [] for role in ROLES} for kind in ['original', 'v5']}
    evidence_hashes = {}
    for index in [1, 2]:
        folder = OUT / f'r2-s{index}'
        verification = read_json(folder / 'verification.json')
        assert verification['status'] == 'verified'
        evidence_hashes[str(folder / 'verification.json')] = sha(folder / 'verification.json')
        evidence = Path(read_json(folder / 'collection.json')['evidence'])
        spec = read_json(evidence / 'spec.json')
        assert spec['rows'] == manifest[(index - 1) * 237:index * 237]
        for row in spec['rows']:
            for role in ROLES:
                record = registered['R2', role, row['id']]
                path = evidence / 'metrics' / role / (row['id'] + '.json')
                assert str(path) == record['metric_receipt']
                assert sha(path) == record['metric_receipt_sha256']
                receipt = read_json(path)
                metrics[role].append(receipt['metrics'])
                for kind, subdir in [('original', 'original_clap'), ('v5', 'metrics')]:
                    p = evidence / subdir / role / (row['id'] + '.npy')
                    assert sha(p) == read_json(p.with_suffix('.json'))['embedding_sha256']
                    embeddings[kind][role].append(np.load(p, allow_pickle=False))
    embeddings = {k: {r: np.stack(v) for r, v in roles.items()} for k, roles in embeddings.items()}
    return manifest, metrics, embeddings, evidence_hashes


def fad_cell(name, rows, embeddings, selection, kind):
    """Use the same multinomial source draw for every method and target."""
    folder = OUT / 'r2-analysis' / name
    folder.mkdir(parents=True, exist_ok=True)
    ids = [r['id'] for r, keep in zip(rows, selection) if keep]
    arrays = {role: embeddings[kind][role][selection] for role in ROLES}
    identity = digest({'ids': ids, 'kind': kind, 'resamples': REPS, 'seed': SEED,
                       'data': {r: __import__('hashlib').sha256(x.tobytes()).hexdigest() for r, x in arrays.items()}})
    complete = folder / 'summary.json'
    if complete.exists():
        result = read_json(complete)
        assert result['identity'] == identity
        for role in ['baseline', 'input']:
            assert sha(folder / (role + '-bootstrap.npy')) == result[role]['bootstrap_sha256']
        return result
    n = len(ids)
    assert n >= 2
    draws = np.random.default_rng(SEED).integers(n, size=(REPS, n))
    bootstrap = []
    for start in range(0, REPS, 100):
        if Path('STOP').exists():
            raise InterruptedError('STOP at bootstrap block boundary')
        p = folder / f'block-{start:05d}.npz'
        if p.exists():
            with np.load(p, allow_pickle=False) as cache:
                assert str(cache['identity']) == identity
                values = cache['values']
                assert values.shape == (min(100, REPS - start), 2)
        else:
            values = []
            for draw in draws[start:start + 100]:
                counts = np.bincount(draw, minlength=n)
                values.append([weighted_frechet(arrays[r], arrays['target'], counts) for r in ['baseline', 'input']])
            values = np.asarray(values)
            tmp = p.with_suffix('.part')
            with tmp.open('wb') as stream:
                np.savez(stream, identity=identity, values=values)
            tmp.replace(p)
        bootstrap.append(values)
        if start % 1000 == 0:
            print(name, start + len(values), REPS, flush=True)
    values = np.concatenate(bootstrap)
    assert values.shape == (REPS, 2) and np.isfinite(values).all()
    result = {'utc': now(), 'identity': identity, 'ids': ids, 'n_sources': n,
              'resamples': REPS, 'seed': SEED, 'kind': kind}
    for j, role in enumerate(['baseline', 'input']):
        path = folder / (role + '-bootstrap.npy')
        save_array_once(path, values[:, j])
        result[role] = {'mean': frechet_distance(arrays[role], arrays['target']),
                        'ci95': np.percentile(values[:, j], [2.5, 97.5]).tolist(),
                        'bootstrap_sha256': sha(path)}
    result['delta_baseline_minus_input_ci95'] = np.percentile(values[:, 0] - values[:, 1], [2.5, 97.5]).tolist()
    write_json(complete, result)
    return result


def scalar_cell(name, rows, metrics, selection, key, scale=1):
    folder = OUT / 'r2-analysis' / name
    folder.mkdir(parents=True, exist_ok=True)
    ids = [r['id'] for r, keep in zip(rows, selection) if keep]
    values = {}
    for role in ROLES:
        v = [m['attributes'][key[5:]] if key.startswith('attr_') else m[key]
             for m, keep in zip(metrics[role], selection) if keep]
        values[role] = None if any(x is None for x in v) else np.asarray(v, dtype=float) * scale
    identity = digest({'ids': ids, 'key': key, 'scale': scale,
                       'values': {r: None if x is None else x.tolist() for r, x in values.items()}})
    path = folder / 'summary.json'
    if path.exists():
        result = read_json(path)
        assert result['identity'] == identity
        return result
    result = {'utc': now(), 'identity': identity, 'ids': ids, 'n_sources': len(ids), 'scale': scale}
    samples = {}
    for role, v in values.items():
        if v is None:
            result[role] = {'mean': None, 'ci95': None, 'reason': 'one or more values undefined; no silent source deletion'}
            continue
        summary, b = bootstrap_scalar(v, SEED, REPS)
        p = folder / (role + '-bootstrap.npy')
        save_array_once(p, b)
        summary['bootstrap_sha256'] = sha(p)
        result[role] = summary
        samples[role] = b
    if 'baseline' in samples and 'input' in samples:
        result['delta_baseline_minus_input_ci95'] = np.percentile(samples['baseline'] - samples['input'], [2.5, 97.5]).tolist()
    write_json(path, result)
    return result


def main(only):
    rows, metrics, embeddings, evidence = gather()
    paper = read_json(OUT / 'paper-numbers.json')
    masks = {'all': np.ones(len(rows), dtype=bool),
             'single': np.array([len(r['specifics']) == 1 for r in rows]),
             'multi': np.array([len(r['specifics']) > 1 for r in rows])}
    summaries = {}
    for group, mask in masks.items():
        for kind in ['original', 'v5']:
            name = f'{group}-fad_{kind}'
            if only and name != only:
                continue
            summaries[name] = fad_cell(name, rows, embeddings, mask, kind)
    if only:
        return
    cells = {name: [] for name in ['table1', 'table2', 'table3']}
    for table in ['table1', 'table2']:
        for attr, reference in paper[table].items():
            mask = np.array([attr in r['specifics'] for r in rows])
            name = f'{table}-{attr}'
            summaries[name] = scalar_cell(name, rows, metrics, mask, 'attr_' + attr, reference['scale'])
            cells[table].append(compare(name, summaries[name], reference))
    for group, mask in masks.items():
        for key in ['kl', 'mel_ssim', 'pq', 'mr_stft', 'lsd', 'si_sdr']:
            name = f'{group}-{key}'
            scale = 1000 if key == 'kl' else 1
            summaries[name] = scalar_cell(name, rows, metrics, mask, key, scale)
        for key, reference in paper['table3'][group].items():
            name = f'{group}-{key}'
            cells['table3'].append(compare(name, summaries[name], reference))
    decisions = {k: decide_table(v, deviation=True) for k, v in cells.items()}
    final = OUT / 'r2-analysis' / 'summary.json'
    assert not final.exists(), 'Keep the prior final summary immutable'
    write_json(final, {'utc': now(), 'n_sources': len(rows), 'evidence': evidence,
                      'registry_sha256': sha(OUT / 'registry.jsonl'),
                      'paper_sha256': sha(OUT / 'paper-numbers.json'),
                      'cells': cells, 'decisions': decisions,
                      'unmatched_tables': [k for k, v in decisions.items() if v['level'] == 'không khớp'],
                      'gate_F_requires_cause_review': sum(v['level'] == 'không khớp' for v in decisions.values()) >= 2,
                      'summaries': {k: {'path': str(OUT / 'r2-analysis' / k / 'summary.json'),
                                        'sha256': sha(OUT / 'r2-analysis' / k / 'summary.json')} for k in summaries}})
    print({'decisions': decisions, 'summary': str(final)}, flush=True)


def compare(name, result, paper):
    cell = {'name': name, 'n_sources': result['n_sources'],
            'decimals': int(round(-math.log10(paper['last_digit']))),
            'paper_input': paper['input'], 'paper_baseline': paper['baseline'],
            'input': result['input']['mean'], 'baseline': result['baseline']['mean'],
            'input_ci95': result['input']['ci95'], 'baseline_ci95': result['baseline']['ci95']}
    cell['missing'] = cell['input'] is None or cell['baseline'] is None
    if not cell['missing']:
        cell['input_matches'] = match_cell(cell['input'], cell['paper_input'], cell['decimals'])
        cell['baseline_matches'] = match_cell(cell['baseline'], cell['paper_baseline'], cell['decimals'])
        cell['direction_matches'] = same_direction(cell['baseline'] - cell['input'], cell['paper_baseline'] - cell['paper_input'])
    return cell


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--only-fad', choices=[g + '-fad_' + k for g in ['all', 'single', 'multi'] for k in ['original', 'v5']])
    main(p.parse_args().only_fad)
