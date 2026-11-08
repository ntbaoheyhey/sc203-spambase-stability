"""Analyze pinned teammate results; no waveform scoring or method selection."""
from common import *
import csv
from collections import Counter
import numpy as np
import pandas as pd
from scipy.linalg import eigh, eigvalsh
from threadpoolctl import threadpool_limits

LIGHT = OUT / 'local-only/run1400_handoff_light'
SEED = 20261108


def bootstrap(frame, value='value', reps=1000):
    grouped = frame.groupby('source_id')[value].agg(['sum', 'count'])
    counts = grouped['count'].to_numpy()
    sums = grouped['sum'].to_numpy()
    rng = np.random.default_rng(SEED)
    indices = rng.integers(len(grouped), size=(reps, len(grouped)))
    draws = sums[indices].sum(1) / counts[indices].sum(1)
    low, high = np.quantile(draws, [.025, .975])
    return dict(mean=float(sums.sum()/counts.sum()), ci_low=float(low), ci_high=float(high),
                n_samples=int(counts.sum()), n_sources=len(grouped))


def frechet(a, b):
    """PSD sandwich formula; no diagonal regularizer or forced intercept."""
    ma, mb = a.mean(0), b.mean(0)
    ca, cb = np.cov(a, rowvar=False), np.cov(b, rowvar=False)
    vals, vecs = eigh(ca, check_finite=False)
    root = (vecs * np.sqrt(np.maximum(vals, 0))) @ vecs.T
    mid = root @ cb @ root
    trace_root = np.sqrt(np.maximum(eigvalsh((mid+mid.T)/2, check_finite=False), 0)).sum()
    return float(np.sum((ma-mb)**2) + np.trace(ca) + np.trace(cb) - 2*trace_root)


def main():
    ctx = launch('baseline-analysis', 'scripts/v16/baseline_analysis.py',
                 parameters={'seed': SEED, 'bootstrap': 1000, 'unit': 'source', 'selection': False})
    guard = mutex('baseline-analysis')
    limits = threadpool_limits(limits=2)
    dest = OUT/'baseline-analysis'; dest.mkdir()
    pins = [LIGHT/'manifest1400.csv', LIGHT/'raw_metrics/evaluation/per_sample.csv',
            LIGHT/'raw_metrics/fad_pq/pq_records.jsonl', LIGHT/'raw_metrics/fad_pq/clap_embeddings.npz']
    put(dest/'intent.json', {'utc':now(), 'inputs':[artifact(p) for p in pins],
                           'kind':'reuse baseline metrics and embeddings', 'new_method_scoring':False})
    manifest = pd.read_csv(pins[0], dtype={'source_id':str})
    scores = pd.read_csv(pins[1], dtype={'source_id':str})
    meta = manifest.set_index('sample_id')
    pq = [json.loads(line) for line in pins[2].read_text().splitlines()]
    pq_rows = []
    for row in pq:
        sid = row['sample_id']; source = str(meta.loc[sid, 'source_id'])
        ids = meta[meta.source_id == source].index if row['branch']=='clean' else [sid]
        for sample in ids:
            pq_rows.append(dict(sample_id=sample, source_id=source,
                                group=meta.loc[sample,'degradation_group'], branch=row['branch'],
                                metric='pq', value=row['scores']['PQ']))
    scores = pd.concat([scores, pd.DataFrame(pq_rows)], ignore_index=True)
    assert not scores.duplicated(['sample_id','branch','metric']).any()
    summary = []
    subsets = {'All': set(meta.index), 'Single': set(meta[meta.degradation_group=='Single'].index),
               'Double':set(meta[meta.degradation_group=='Double'].index),
               'Triple':set(meta[meta.degradation_group=='Triple'].index),
               'Double/Triple':set(meta[meta.degradation_group!='Single'].index)}
    attrs = sorted(set(';'.join(manifest.degradations_specifics).split(';')))
    for attr in attrs:
        subsets['type:'+attr] = set(meta[[attr in x.split(';') for x in meta.degradations_specifics]].index)
    for subset, ids in subsets.items():
        stop()
        data = scores[scores.sample_id.isin(ids)]
        for (branch, metric), group in data.groupby(['branch','metric']):
            summary.append(dict(subset=subset, branch=branch, metric=metric, **bootstrap(group)))
    pd.DataFrame(summary).to_csv(dest/'scalar_bootstrap.csv', index=False)
    print(json.dumps({'phase':'scalar_bootstrap','cells':len(summary)}), flush=True)

    split_path = Path('outputs/v11_20261107T134644Z/split-final.json')
    cohort = pd.DataFrame(read(split_path)['rows']).set_index('id')
    overlap = sorted(set(meta.index) & set(cohort.index))
    source_overlap = set(meta.source_id) & set(cohort.source_id.astype(str))
    assert len(overlap)==98 and len(source_overlap)==98
    joined = []; receipts=[]
    table = scores.set_index(['sample_id','branch','metric'])
    for sid in overlap:
        for role, branch in [('input','input'),('baseline','sonicmaster')]:
            p=Path('outputs/v15_20261107T234821Z/r2-alt-cpu-metrics/metrics')/role/(sid+'.json')
            rec=read(p); receipts.append(artifact(p)); m=rec['metrics']
            vals=dict(ssim=m['mel_ssim'], kl_x1000=1000*m['kl'], pq=m['pq'], **m['attributes'])
            if 'clip' in vals: vals['clip']*=1000
            for metric,value in vals.items():
                if (sid,branch,metric) not in table.index:continue
                gpu=float(table.loc[(sid,branch,metric),'value'])
                joined.append(dict(sample_id=sid,source_id=str(meta.loc[sid,'source_id']),
                                   v11_split=cohort.loc[sid,'v11_split'],branch=branch,
                                   metric=metric,gpu=gpu,mac=float(value),value=float(value)-gpu))
    j=pd.DataFrame(joined); j.to_csv(dest/'device_per_sample.csv',index=False)
    device=[]
    for (branch,metric), group in j.groupby(['branch','metric']):
        device.append(dict(branch=branch,metric=metric,**bootstrap(group),
                           mae=float(group.value.abs().mean()),max_abs=float(group.value.abs().max())))
    pd.DataFrame(device).to_csv(dest/'device_summary.csv',index=False)
    put(dest/'overlap.json',{'sample_count':len(overlap),'source_count':len(source_overlap),
        'counts_by_historical_subsplit':dict(Counter(cohort.loc[overlap,'v11_split'])),
        'sample_ids':overlap,'official_split':'test','cohort':artifact(split_path),
        'mac_receipts':receipts,'interpretation':'pipeline deviation; not isolated device causality'})
    lines=['# Run1400 / R2-alt overlap and pipeline deviation','',
        'Verified: 98 exact (source, variant) pairs / 98 sources overlap. All are official test. '+
        'Historical subsplits do not authorize selection. Original metrics are retained.', '',
        'These contrasts mix device, output encoding, support and metric implementation. '+
        'They are pipeline deviation estimates until the canonical same-WAV evaluator audit resolves those factors.', '',
        '| Branch | Metric | Mac − GPU | 95% source CI | MAE | N |',
        '|---|---|---:|---|---:|---:|']
    for x in device:
        lines.append(f"| {x['branch']} | {x['metric']} | {x['mean']:.8g} | [{x['ci_low']:.8g}, {x['ci_high']:.8g}] | {x['mae']:.8g} | {x['n_sources']} |")
    lines+=['',f'Evidence: `{dest}/device_per_sample.csv`, `device_summary.csv`, `overlap.json`. Bootstrap: 1000 source resamples, seed 20261108.']
    (DOCS/'OVERLAP_1400_vs_474.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'phase':'overlap','samples':len(overlap)}),flush=True)

    archive=np.load(pins[3],allow_pickle=False)
    ids=list(meta.index); sources=sorted(set(meta.source_id))
    target=np.stack([archive[str(meta.loc[sid,'source_id'])+'::clean'] for sid in ids])
    embeddings={branch:np.stack([archive[sid+'::'+branch] for sid in ids])
                for branch in ['input','vae','sonicmaster']}
    baseline_fad=read(LIGHT/'raw_metrics/fad_pq/fad_clap.json')['rows']; parity=[]
    for row in baseline_fad:
        keep=np.array([True if row['group']=='all' else
                       (meta.loc[sid,'degradation_group']=='Single')==(row['group']=='single') for sid in ids])
        actual=frechet(embeddings[row['branch']][keep],target[keep])
        parity.append(dict(**row,actual=actual,error=abs(actual-row['fad_clap'])))
    put(dest/'fad_cache_parity.json',{'checks':parity,'max_abs_error':max(x['error'] for x in parity)})
    assert max(x['error'] for x in parity)<1e-6, 'Cache FAD formula mismatch; retain failure'
    rows=[]
    for nominal,ns in zip([100,200,400,700,1000,1400],[14,29,57,100,143,200]):
        for seed in range(SEED,SEED+5):
            stop(); chosen=set(np.random.default_rng(seed).choice(sources,ns,replace=False))
            keep=np.array([str(meta.loc[sid,'source_id']) in chosen for sid in ids])
            for branch, emb in embeddings.items():
                value=frechet(emb[keep],target[keep])
                rows.append(dict(nominal_n=nominal,n_samples=int(keep.sum()),n_sources=ns,seed=seed,branch=branch,fad=value))
            print(json.dumps({'phase':'fad_size','nominal_n':nominal,'seed':seed}),flush=True)
    df=pd.DataFrame(rows); df.to_csv(dest/'fad_vs_n.csv',index=False)
    fits=[]
    for branch, group in df.groupby('branch'):
        slope,intercept=np.polyfit(1/group.n_samples,group.fad,1)
        pred=intercept+slope/group.n_samples
        fits.append(dict(branch=branch,intercept=float(intercept),slope=float(slope),
                         r2=float(1-((group.fad-pred)**2).sum()/((group.fad-group.fad.mean())**2).sum()),
                         observed_1400=float(group[group.n_samples==1400].fad.mean())))
    put(dest/'fad_extrapolation.json',{'fits':fits,'unit':'source-complete subsets',
        'interpretation':'descriptive finite-cohort extrapolation, not unbiased population proof',
        'recipe':'teammate cached embeddings; paired repeated clean; no encoder recomputation',
        'seed':SEED,'negative_intercept_clamped':False})
    lines=['# FAD sample-size analysis','',
        'Verified: all 9 cached published FAD cells reproduce within 1e-6 absolute using a PSD sandwich eigendecomposition. '+
        'No CLAP inference was repeated. This is the teammate embedding recipe, not relabelled as the v15 CPU-v2 encoder.', '',
        'Nominal sample sizes 100/200/400/700/1000/1400 become 98/203/399/700/1001/1400 to retain all 7 variants per selected source. '+
        'Five seeds per size; clean is paired and repeated per variant. At n=1400 all five subsets are identical.', '',
        '| Branch | FAD at 1400 | Intercept at 1/n=0 | R² |', '|---|---:|---:|---:|']
    for x in fits:lines.append(f"| {x['branch']} | {x['observed_1400']:.6f} | {x['intercept']:.6f} | {x['r2']:.4f} |")
    lines+=['','The intercept is descriptive. Subsets overlap, clean/processed distributions are paired, and there are only 200 independent sources. '+
        'A linear 1/n fit cannot prove the population FAD or eliminate differences in sample selection, embedding crop, device or evaluator. '+
        'Paper comparison and bootstrap uncertainty are separate pending checks.', '', f'Evidence: `{dest}/fad_vs_n.csv`, `fad_extrapolation.json`, `fad_cache_parity.json`.']
    (DOCS/'FAD_SAMPLE_SIZE.md').write_text('\n'.join(lines)+'\n')
    files=[p for p in dest.iterdir() if p.is_file()]
    put(dest/'result.json',{'utc':now(),'status':'complete','scalar_cells':len(summary),
        'overlap_samples':len(overlap),'fad_subset_rows':len(rows),'outputs':[artifact(p) for p in files]})
    record(ctx,'v16_baseline_analysis',[dest/'result.json'],seed=SEED,split='official_test',
           owner='teammate baseline; Codex descriptive analysis',selection=False)


if __name__=='__main__': main()
