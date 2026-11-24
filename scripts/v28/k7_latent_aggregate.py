"""K7b fixed-contrast pilot: reuse pinned source bootstrap and scorer support."""
from pathlib import Path
import json
import time
from stitch_aggregate import METRICS, sha, dump, index_rows, delta_summary, summary_scope
from stitch_contract import N, add_target_mean
from pilot_contract import interval


def fixed_decision(rows, ids):
    assert Path('/kaggle/input').exists() and len(ids) == len(set(ids)) == 16
    summaries = {label: {metric: delta_summary(rows, subset, 'L_grid', 'W_grid',
        False, 'blend_mean', metric) for metric in ('pq', 'visqol')}
        for label, subset in [('first8', ids[:8]), ('confirmation8', ids[8:]), ('all16', ids)]}
    complete = all(r['n'] == 16 and not r['missing_sources'] for r in summaries['all16'].values())
    action = 'INCONCLUSIVE_MISSING_PRIMARY'
    if complete:
        action = 'KILL' if all(r['mean'] <= 0 for r in summaries['confirmation8'].values()) else 'SCALE_TO_64'
    return dict(item='k7b', primary='L_grid', baseline='W_grid', variant_selection=False,
        next_action=action, verdict='KILL' if action == 'KILL' else 'INCONCLUSIVE_PILOT',
        first8_sources=ids[:8], confirmation_sources=ids[8:], summaries=summaries,
        target='blend_mean', raw=True, confirmatory_WIN=False, natural_contiguous_90s=False,
        scale_confirmatory_sources='56 excluding first8; all64 descriptive')


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] == 'k7b'
    import subprocess
    import sys
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pinned_fad import frechet_distance
    subprocess.run([sys.executable, '-m', 'unittest', 'test_k7_latent_decision',
                    'test_stitch_score', 'test_stitch_aggregate', '-v'], check=True)
    threadpool_limits(limits=2)
    begin = time.perf_counter(); out = Path('latent-aggregate'); out.mkdir(exist_ok=False)
    ids = spec['cohort']['pilot_source_ids']; arms = ['C', 'W_grid', 'L_grid']
    assert spec['arms'] == arms and len(ids) == len(set(ids)) == 16
    records = []; embeddings = {}; seen = set(); bindings = set()
    for pin in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('stitch-score/result.json') if sha(p) == pin['sha256']]
        assert len(hits) == 1
        result = json.loads(hits[0].read_text()); base = hits[0].parent
        assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
        assert result['n_sources'] == 1 and result['support_frames'] == N and result['arms'] == arms
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert not seen.intersection(result['source_ids']); seen.update(result['source_ids'])
        bindings.add(result['evaluator_binding'])
        for f in result['files']: assert sha(base/f['path']) == f['sha256']
        for path in sorted((base/'rows').glob('*.jsonl')):
            records.extend(json.loads(line) for line in path.read_text().splitlines())
        for path in sorted((base/'embeddings').glob('*.jsonl')):
            for line in path.read_text().splitlines():
                r = json.loads(line); key = tuple(r[k] for k in ('source_id', 'arm', 'aligned', 'region'))
                assert key not in embeddings
                embeddings[key] = r['embedding']
    assert seen == set(ids) and len(bindings) == 1
    rows, regions = index_rows(records, ids, arms); del records
    add_target_mean(rows, ids, arms)
    regions['blend_mean'] = dict(region='blend_mean', kind='target_mean', start=0, stop=N, mechanism_eligible=True)
    decision = fixed_decision(rows, ids); dump(out/'pilot-decision.json', decision)
    target = []; whole = []
    with (out/'all-clock-contrasts.jsonl').open('w') as stream:
        for aligned in (False, True):
            for name, region in regions.items():
                for metric in METRICS:
                    row = dict(**region, aligned=aligned, contrast='L_grid-W_grid', metric=metric,
                        scope=summary_scope(region), **delta_summary(rows, ids, 'L_grid', 'W_grid', aligned, name, metric))
                    stream.write(json.dumps(row, allow_nan=False)+'\n')
                    if name == 'blend_mean' and metric in ('pq', 'visqol'): target.append(row)
                    if region['kind'] == 'whole': whole.append(row)
    dump(out/'target-contrasts.json', target); dump(out/'whole-contrasts.json', whole)
    fad = []
    for aligned in (False, True):
        for region in sorted({k[3] for k in embeddings}):
            valid = [sid for sid in ids if all((sid, arm, aligned, region) in embeddings for arm in arms)]
            if len(valid) < 2: continue
            reference = np.asarray([embeddings[sid, 'C', aligned, region] for sid in valid])
            points = {arm: float(frechet_distance(np.asarray([embeddings[sid, arm, aligned, region]
                     for sid in valid]), reference)) for arm in ['W_grid', 'L_grid']}
            assert np.isfinite(list(points.values())).all()
            fad.append(dict(region=region, aligned=aligned, n_sources=len(valid), points=points,
                delta=points['L_grid']-points['W_grid'], ci95=None, scope=summary_scope(regions[region])))
    dump(out/'fad-points.json', dict(rows=fad, limitation='Pilot cohort points; no FAD CI, no scale WIN'))
    runtime = spec['inference_runtime']; indexed_runtime = {r['source_id']: r for r in runtime['rows']}
    assert set(indexed_runtime) == set(ids)
    dump(out/'inference-runtime.json', dict(
        per_arm={arm: interval([indexed_runtime[s]['arms'][arm] for s in ids]) for arm in ['W_grid', 'L_grid']},
        contrast=interval([indexed_runtime[s]['arms']['L_grid']-indexed_runtime[s]['arms']['W_grid'] for s in ids]),
        model_load_s_by_worker=runtime['model_load_s_by_worker'], worker_wall_s=runtime['worker_wall_s'],
        assembly_s=interval([indexed_runtime[s]['input_assembly_s'] for s in ids]),
        scope='Same measured initialization charged once to each arm; includes flow/decode/stitch/export; identity tests and model load separate'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), constrained_layout=True)
    for i, metric in enumerate(['pq', 'visqol']):
        for j, (name, table) in enumerate([('target', target), ('whole', whole)]):
            ax = axes[i, j]; ax.axvline(0., color='gray', linewidth=.8)
            for position, aligned in enumerate([False, True]):
                r = next(x for x in table if x['metric'] == metric and x['aligned'] == aligned)
                if r['ci95'] is not None:
                    ax.hlines(position, r['ci95'][0], r['ci95'][1])
                    ax.plot(r['mean'], position, 'o')
            ax.set_yticks([0, 1], ['raw', 'aligned']); ax.set_title(name+' / '+metric)
    fig.suptitle('K7b L_grid minus W_grid; source CI95; proxy pilot')
    fig.savefig(out/'primary-contrasts.png', dpi=150); plt.close(fig)
    dump(out/'result.json', dict(status='COMPLETE_K7_LATENT_PILOT_AGGREGATE', item='k7b',
        source_ids=ids, n_sources=16, cohort_sha256=spec['cohort_sha256'],
        decision=decision, next_action=decision['next_action'], verdict=decision['verdict'],
        bootstrap_draws=10000, seed=20261117, evaluator_binding=next(iter(bindings)),
        natural_contiguous_90s=False, fresh_test_accessed=False, confirmatory_WIN=False,
        wall_s=time.perf_counter()-begin, gpu_h=0,
        files=[dict(path=p.name, sha256=sha(p), bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file()]))
