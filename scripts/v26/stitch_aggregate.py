"""K7 source summaries: all-clock diagnostics, splice-free mechanism claims."""
import hashlib
import json
import math
from pathlib import Path
import time
from pilot_contract import interval, indices
from stitch_contract import N, TARGETS, eligible, add_target_mean, stitch_decision

METRICS = ('mel_ssim', 'kl', 'kl_x1000', 'pq', 'visqol', 'stereo_abs_error',
           'mse', 'rms', 'lsd_local', 'boundary_jump_abs')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def index_rows(records, ids, arms):
    assert Path('/kaggle/input').exists()
    rows, regions = {}, {}
    for row in records:
        assert row['source_id'] in ids and row['arm'] in arms
        assert row['mechanism_eligible'] == eligible(row['start'], row['stop'])
        region = {k: row[k] for k in ['region', 'kind', 'start', 'stop', 'mechanism_eligible']}
        if row['region'] in regions:
            assert regions[row['region']] == region
        regions[row['region']] = region
        key = (row['source_id'], row['arm'], row['aligned'], row['region'])
        assert key not in rows, 'Duplicate source/arm/alignment/window'
        rows[key] = row
    return rows, regions


def delta_summary(rows, ids, left, right, aligned, region, metric):
    assert Path('/kaggle/input').exists()
    values, missing = [], []
    for sid in ids:
        a = rows.get((sid, left, aligned, region), {}).get(metric)
        b = rows.get((sid, right, aligned, region), {}).get(metric)
        if a is None or b is None or not math.isfinite(a) or not math.isfinite(b):
            missing.append(sid)
        else:
            values.append(a-b)
    return dict(**interval(values), missing_sources=missing, unit='source',
                bootstrap_draws=10000, seed=20261117)


def summary_scope(region):
    if region['kind'] == 'whole':
        return 'whole_including_artificial_splices'
    if region['kind'] == 'target_mean':
        return 'mean_of_nine_locked_splice_free_windows'
    return 'mechanism' if region['mechanism_eligible'] else 'splice_diagnostic_only'


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] == 'k7'
    import subprocess
    import sys
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pinned_fad import frechet_distance
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    subprocess.run([sys.executable, '-m', 'unittest', 'test_stitch_score',
                    'test_stitch_aggregate', '-v'], check=True)
    threadpool_limits(limits=2)
    start = time.perf_counter()
    out = Path('stitch-aggregate'); out.mkdir(exist_ok=False)
    ids = spec['cohort']['pilot_source_ids']; arms = spec['arms']
    assert len(ids) == len(set(ids)) == 16
    records, embeddings, profiles, seen, bindings = [], {}, {}, set(), set()
    for pin in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('stitch-score/result.json') if sha(p) == pin['sha256']]
        assert len(hits) == 1
        result = json.loads(hits[0].read_text()); base = hits[0].parent
        assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
        assert result['n_sources'] == 1 and result['support_frames'] == N
        assert result.get('scoring_profile', 'position') == spec.get('scoring_profile', 'position')
        assert result['cohort_sha256'] == spec['cohort_sha256'] and result['arms'] == arms
        assert not seen.intersection(result['source_ids']); seen.update(result['source_ids'])
        bindings.add(result['evaluator_binding'])
        for f in result['files']:
            assert sha(base/f['path']) == f['sha256']
        for path in sorted((base/'rows').glob('*.jsonl')):
            records.extend(json.loads(line) for line in path.read_text().splitlines())
        for kind, table in [('embeddings', embeddings), ('phase', profiles)]:
            for path in sorted((base/kind).glob('*.jsonl')):
                for line in path.read_text().splitlines():
                    row = json.loads(line)
                    key = (row['source_id'], row['arm'], row['aligned'])
                    if kind == 'embeddings': key += (row['region'],)
                    assert key not in table
                    table[key] = row['embedding'] if kind == 'embeddings' else row['phase_mse']
    assert seen == set(ids) and len(bindings) == 1
    rows, regions = index_rows(records, ids, arms); del records
    add_target_mean(rows, ids, arms)
    regions['blend_mean'] = dict(region='blend_mean', kind='target_mean', start=0,
                                stop=N, mechanism_eligible=True)
    decision = stitch_decision(rows, ids)
    dump(out/'pilot-decision.json', decision)
    summaries = []
    for aligned in [False, True]:
        for reg, region in regions.items():
            for left, right in spec['contrasts']:
                for metric in METRICS:
                    summaries.append(dict(**region, aligned=aligned, contrast=left+'-'+right,
                        metric=metric, scope=summary_scope(region),
                        **delta_summary(rows, ids, left, right, aligned, reg, metric)))
    for label, selected in [('all-clock-diagnostics', summaries),
            ('mechanism-contrasts', [r for r in summaries if r['scope'] in
                                    ['mechanism', 'mean_of_nine_locked_splice_free_windows']]),
            ('whole-contrasts', [r for r in summaries if r['kind'] == 'whole'])]:
        with (out/(label+'.jsonl')).open('w') as stream:
            for row in selected: stream.write(json.dumps(row, allow_nan=False)+'\n')
    fad = []
    for aligned in [False, True]:
        for reg in sorted({k[3] for k in embeddings}):
            region = regions[reg]
            valid = [sid for sid in ids if all((sid, arm, aligned, reg) in embeddings for arm in arms)]
            if len(valid) < 2: continue
            clean = np.array([embeddings[sid, 'C', aligned, reg] for sid in valid])
            points = {}
            for arm in [a for a in arms if a != 'C']:
                value = frechet_distance(np.array([embeddings[sid, arm, aligned, reg] for sid in valid]), clean)
                points[arm] = value
                fad.append(dict(**region, scope=summary_scope(region), aligned=aligned,
                    arm=arm, n_sources=len(valid), fad=value, ci95=None))
            for left, right in spec['contrasts']:
                fad.append(dict(**region, scope=summary_scope(region), aligned=aligned,
                    arm=left+'-'+right, n_sources=len(valid), fad=points[left]-points[right], ci95=None))
            print('K7_FAD_POINT', aligned, reg, flush=True)
    dump(out/'fad-points.json', dict(rows=fad, limitation='Cohort points only at pilot; pinned 10000-draw scale CI mandatory before WIN'))
    primary = decision['chosen_on_selection'] or 'E10'
    phase = []
    for aligned in [False, True]:
        valid = [sid for sid in ids if all((sid, a, aligned) in profiles for a in [primary, 'L10'])]
        if len(valid) < 2: continue
        d = np.array([np.asarray(profiles[sid, primary, aligned])-profiles[sid, 'L10', aligned] for sid in valid])
        weights = np.array([np.bincount(row, minlength=len(valid)) for row in indices(len(valid))])/len(valid)
        draws = weights@d
        phase.append(dict(aligned=aligned, contrast=primary+'-L10', n_sources=len(valid),
            mean=d.mean(0).tolist(), ci95=np.quantile(draws, [.025, .975], axis=0).tolist(),
            excluded_splices_s=[[29,31],[59,61]], clock='reference', scope='exploratory'))
        del draws
    dump(out/'phase-summary.json', phase)
    for kind, metrics in [('native1s', ['mel_ssim', 'pq']), ('context10s', ['pq', 'visqol']), ('block2048', ['mse', 'kl'])]:
        reglist = sorted([r for r in regions.values() if r['kind'] == kind], key=lambda r:r['start'])
        if not reglist:
            assert spec.get('scoring_profile') == 'decision'
            continue
        fig, axes = plt.subplots(2, len(metrics), figsize=(13, 6), squeeze=False)
        lookup = {(r['aligned'], r['contrast'], r['metric'], r['region']):r for r in summaries if r['kind'] == kind}
        centers = np.array([(r['start']+r['stop'])/(2*44100) for r in reglist])
        edges = np.r_[reglist[0]['start']/44100, (centers[:-1]+centers[1:])/2, reglist[-1]['stop']/44100]
        for i, aligned in enumerate([False, True]):
            for j, metric in enumerate(metrics):
                matrix = np.full((len(spec['contrasts']), len(reglist)), np.nan)
                for k, (left, right) in enumerate(spec['contrasts']):
                    for col, region in enumerate(reglist):
                        row = lookup[aligned, left+'-'+right, metric, region['region']]
                        if region['mechanism_eligible'] and row['mean'] is not None: matrix[k,col] = row['mean']
                limit = max(float(np.nanmax(np.abs(matrix))) if np.isfinite(matrix).any() else 1., 1e-12)
                im = axes[i,j].pcolormesh(edges, np.arange(len(spec['contrasts'])+1)-.5, matrix,
                    cmap='RdBu_r', vmin=-limit, vmax=limit, shading='flat')
                axes[i,j].set_yticks(range(len(spec['contrasts'])), [a+'-'+b for a,b in spec['contrasts']])
                axes[i,j].set_title(metric+' / '+('aligned' if aligned else 'raw'))
                axes[i,j].set_xlabel('Reference clock (seconds)'); fig.colorbar(im, ax=axes[i,j])
        fig.suptitle(kind+'; exploratory; artificial splice windows masked')
        fig.tight_layout(); fig.savefig(out/(kind+'.png'), dpi=150); plt.close(fig)
    runtime = spec['inference_runtime']; runtime_rows = {r['source_id']:r for r in runtime['rows']}
    assert set(runtime_rows) == set(ids)
    report = dict(per_arm={a:interval([runtime_rows[s]['arms'][a] for s in ids]) for a in runtime['arms']},
        contrasts={a+'-'+b:interval([runtime_rows[s]['arms'][a]-runtime_rows[s]['arms'][b] for s in ids]) for a,b in spec['contrasts']},
        model_load_s_by_worker=runtime['model_load_s_by_worker'], worker_wall_s=runtime['worker_wall_s'],
        assembly_s=interval([runtime_rows[s]['input_assembly_s'] for s in ids]),
        scope='E10 includes full L10 plus restitch/export; common assembly and model load reported separately')
    dump(out/'inference-runtime.json', report)
    dump(out/'result.json', dict(status='COMPLETE_K7_PILOT_AGGREGATE', item='k7',
        cohort_sha256=spec['cohort_sha256'], n_sources=16, source_ids=ids, decision=decision,
        next_action=decision['next_action'], verdict='KILL' if decision['next_action']=='KILL' else 'INCONCLUSIVE',
        bootstrap_draws=10000, seed=20261117, evaluator_binding=next(iter(bindings)),
        natural_contiguous_90s=False, official_split='train', fresh_test_accessed=False,
        scoring_profile=spec.get('scoring_profile', 'position'),
        exploratory_position_status='NOT_RUN_DECISION_PROFILE' if spec.get('scoring_profile')=='decision' else 'COMPUTED',
        wall_s=time.perf_counter()-start, gpu_h=0, confirmatory_WIN=False,
        files=[dict(path=p.name,sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file()]))
