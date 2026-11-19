"""Locked source-level H4 factorial contrasts; all numerical work runs on Kaggle."""
import hashlib
import itertools
import json
from pathlib import Path
import time
from package_h4 import sha

ARMS = ['C','X','Z1','Z0','R1','R0']
CELLS = ['Z1','Z0','R1','R0']
REGIONS = ['head','tail','whole']
METRICS = ['pq','visqol','mel_ssim','kl']


def main(spec):
    assert Path('/kaggle/input').is_dir() and spec['account'] == 'hoangan269'
    for name,digest in spec['source_hashes'].items(): assert sha(name) == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pinned_fad import frechet_distance
    started = time.perf_counter(); out = Path('h4-aggregate'); out.mkdir(exist_ok=False)
    ids = spec['source_ids']; assert len(ids) == len(set(ids)) == 16
    indices = np.random.default_rng(20261119).integers(16,size=(10000,16))
    indices_sha = hashlib.sha256(indices.astype('<i8').tobytes()).hexdigest()
    scalar = {}; embeddings = {}; coverage = []; missing = []
    for part in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('h4-score/result.json') if sha(p) == part['sha256']]
        assert len(hits) == 1; path = hits[0]; result = json.loads(path.read_text())
        assert result['status'] == 'COMPLETE_H4_SCORE' and result['source_ids'] == part['source_ids']
        for key in ['cohort_sha256','prereg_sha256','source_pin_sha256','evaluator_binding']:
            assert result[key] == spec[key]
        assert result['source_hashes'] == spec['scorer_source_hashes']
        coverage += result['source_ids']
        for pin in result['files']:
            p = path.parent/pin['path']; assert sha(p) == pin['sha256']
            if pin['path'] == 'missing.jsonl': missing += [json.loads(line) for line in p.read_text().splitlines()]
            if not pin['path'].startswith(('rows/','embeddings/')): continue
            target = embeddings if pin['path'].startswith('embeddings/') else scalar
            for line in p.read_text().splitlines():
                row = json.loads(line)
                assert row['source_id'] in part['source_ids'] and row['arm'] in ARMS
                assert row['region'] in REGIONS and row['support_id'] == 'h4_sonicmaster'
                key = (row['source_id'],row['arm'],row['aligned'],row['region'])
                assert key not in target; target[key] = row
    assert coverage == ids
    expected = set(itertools.product(ids,ARMS,[False,True],REGIONS))
    assert set(scalar) <= expected and set(embeddings) <= expected

    def summary(values):
        values = np.asarray(values,dtype=np.float64); assert values.shape == (16,)
        good = np.isfinite(values); n = int(good.sum())
        base = dict(n=n,expected_n=16,missing_ids=[sid for sid,ok in zip(ids,good) if not ok],
            unit='source',seed=20261119,bootstrap_draws=10000,indices_sha256=indices_sha)
        if n != 16: return dict(base,mean=None,ci95=None,ci_adjusted=None,status='INCOMPLETE_FIXED_COHORT')
        draws = values[indices].mean(axis=1)
        return dict(base,mean=float(values.mean()),ci95=np.quantile(draws,[.025,.975]).tolist(),
            ci_adjusted=np.quantile(draws,[.05/12,1-.05/12]).tolist(),status='COMPLETE')

    tables = []; contrasts = {}; tradeoffs = {}; fad = {}
    for mode,aligned in [('raw',False),('aligned',True)]:
        contrasts[mode] = {}; tradeoffs[mode] = {}
        for region,metric in itertools.product(REGIONS,METRICS):
            vals = {arm:np.asarray([scalar.get((sid,arm,aligned,region),{}).get(metric,np.nan)
                                   for sid in ids],dtype=np.float64) for arm in ARMS}
            for arm in ARMS:
                tables.append(dict(mode=mode,region=region,metric=metric,arm=arm,**summary(vals[arm])))
            effects = dict(P=((vals['R1']-vals['Z1'])+(vals['R0']-vals['Z0']))/2,
                C=((vals['Z0']-vals['Z1'])+(vals['R0']-vals['R1']))/2,
                I=(vals['R0']-vals['Z0'])-(vals['R1']-vals['Z1']))
            for name,values in effects.items():
                contrasts[mode].setdefault(name,{}).setdefault(region,{})[metric] = summary(values)
            if region == 'whole':
                for arm in CELLS[1:]:
                    tradeoffs[mode].setdefault(arm,{})[metric] = summary(vals[arm]-vals['Z1'])
        group = {}
        for arm in ['C',*CELLS]:
            rows = [embeddings.get((sid,arm,aligned,'whole'),{}).get('embedding') for sid in ids]
            if all(row is not None for row in rows):
                matrix = np.asarray(rows,dtype=np.float64)
                assert matrix.ndim == 2 and matrix.shape[0] == 16 and np.isfinite(matrix).all()
                group[arm] = matrix
        fad[mode] = {}
        if len(group) != 5:
            for arm in CELLS[1:]:
                fad[mode][arm] = dict(status='INCOMPLETE_FIXED_COHORT',n=0,mean=None,ci95=None)
            continue
        points = {arm:float(frechet_distance(group[arm],group['C'])) for arm in CELLS}
        draws = {arm:[] for arm in CELLS[1:]}
        with threadpool_limits(limits=2), (out/('fad-draws-'+mode+'.jsonl')).open('w') as stream:
            for draw,ix in enumerate(indices):
                values = {arm:float(frechet_distance(group[arm][ix],group['C'][ix])) for arm in CELLS}
                stream.write(json.dumps(dict(draw=draw,values=values),allow_nan=False)+'\n')
                for arm in CELLS[1:]: draws[arm].append(values[arm]-values['Z1'])
                if (draw+1)%1000 == 0: print('H4_FAD_DRAWS_COMPLETE',mode,draw+1,flush=True)
        for arm in CELLS[1:]:
            fad[mode][arm] = dict(status='COMPLETE',n=16,mean=points[arm]-points['Z1'],
                ci95=np.quantile(draws[arm],[.025,.975]).tolist(),arm_points=points,
                bootstrap_draws=10000,seed=20261119,indices_sha256=indices_sha,
                interpretation='Descriptive whole trade-off, not a mechanism gate',finite_sample_bias_removed=False)
    decisions = {}; incomplete = False
    for name in ['P','C','I']:
        endpoints = [contrasts[mode][name]['tail'][metric]
                     for mode in ['raw','aligned'] for metric in ['pq','visqol']]
        if any(row['n'] != 16 or row['ci_adjusted'] is None for row in endpoints):
            decisions[name] = dict(verdict='INCOMPLETE',reason='Missing fixed-cohort primary')
            incomplete = True
        elif all(row['ci_adjusted'][0] > 0 for row in endpoints):
            decisions[name] = dict(verdict='RESOLVED_POSITIVE')
        elif all(row['ci_adjusted'][1] < 0 for row in endpoints):
            decisions[name] = dict(verdict='RESOLVED_NEGATIVE')
        else:
            decisions[name] = dict(verdict='UNRESOLVED',reason='Intervals include zero, endpoint disagreement or alignment sensitivity')
    resolved = [name for name,decision in decisions.items() if decision['verdict'].startswith('RESOLVED_')]
    verdict = ('INCOMPLETE_MECHANISM' if incomplete else
               'MECHANISM_SENSITIVITY_DETECTED' if resolved else 'NO_RESOLVED_MECHANISM')
    def write(name,value): (out/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
    write('scalar-tables.json',tables); write('missing.json',missing)
    write('result.json',dict(status='COMPLETE_H4_AGGREGATE',study='H4',model='sonicmaster',
        source_ids=ids,n_sources=16,source_hashes=spec['source_hashes'],cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'],source_pin_sha256=spec['source_pin_sha256'],
        evaluator_binding=spec['evaluator_binding'],seed=20261119,bootstrap_draws=10000,
        indices_sha256=indices_sha,primary_family_size=6,adjusted_quantiles=[.05/12,1-.05/12],
        verdict=verdict,decisions=decisions,contrasts=contrasts,whole_tradeoffs=tradeoffs,fad=fad,
        runtime_records=spec['runtime_records'],official_split='train',test_accessed=False,
        model_calls=0,metric_calls=0,bootstrap_calls=1,embedding_transport=False,wall_s=time.perf_counter()-started,
        files=[dict(path=p.name,sha256=sha(p)) for p in sorted(out.iterdir()) if p.is_file()],
        limitations=['Reused TRAIN16; not independent confirmation','Fixed nominal-clock factorial, not PR5 comparison',
            'Bootstrap Bonferroni sensitivity is not finite-sample exact FWER',
            'Sensitivity does not fully mediate K1+ or establish perceptual causality',
            'Runtime covers new final chunks only; no baseline speedup comparison',
            'Whole FAD16 remains biased and descriptive; no cell selection or WIN']))


if __name__ == '__main__': raise RuntimeError('Use a committed Kaggle package')
