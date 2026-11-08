"""Post-hoc description of fixed lag flags using existing baseline scores only."""
from common import *
from collections import Counter
import numpy as np
import pandas as pd
from baseline_analysis import bootstrap, SEED


def main():
    ctx=launch('lag-baseline-profile', __file__, parameters=dict(seed=SEED,
        bootstrap_reps=1000, unit='source', selection=False, post_hoc=True,
        audio_reads=0, metric_calls=0, gates_changed=False))
    dest=OUT/'lag-baseline-profile'; dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    paths=[light/'manifest1400.csv', light/'raw_metrics/evaluation/per_sample.csv',
           light/'raw_metrics/fad_pq/pq_records.jsonl',
           OUT/'step0-summary/lag_diagnostics.csv', OUT/'step0-summary/result.json']
    pins=[artifact(p) for p in paths]
    put(dest/'intent.json', dict(utc=now(), inputs=pins, parameters=ctx['parameters'],
        rule='Reuse original any-pair, any-channel absolute lag >1 or silent/edge',
        strata=['flagged','unflagged'],
        contrasts=['ssim_V_minus_X','ssim_S_minus_V','ssim_S_minus_X','pq_S_minus_X','kl_x1000_S_minus_X'],
        inference='Descriptive intervals only; no group comparisons, causal inference or method selection'))
    manifest=pd.read_csv(paths[0],dtype={'source_id':str}).set_index('sample_id')
    lag=pd.read_csv(paths[3],dtype={'source_id':str})
    assert len(manifest)==1400 and manifest.source_id.nunique()==200
    assert len(lag)==2800 and not lag.duplicated(['sample_id','pair']).any()
    assert set(lag['pair'])=={'input_vae','vae_sonicmaster'}
    assert set(lag.sample_id)==set(manifest.index)
    assert all(manifest.loc[r.sample_id,'source_id']==r.source_id for r in lag.itertuples())
    lag['flag']=(lag[['mono_lag','left_lag','right_lag']].abs()>1).any(axis=1)|lag.silent_or_edge
    flags=lag.groupby('sample_id').flag.any().reindex(manifest.index)
    assert int(flags.sum())==read(paths[4])['lag_flags']==387
    scores=pd.read_csv(paths[1],dtype={'source_id':str})
    values=scores[scores.metric.isin(['ssim','kl_x1000'])].set_index(['sample_id','branch','metric']).value
    assert not values.index.duplicated().any() and len(values)==1400*3*2
    pq={}
    for row in map(json.loads,paths[2].read_text().splitlines()):
        if row['branch']=='clean': continue
        key=(row['sample_id'],row['branch'])
        assert key not in pq
        pq[key]=float(row['scores']['PQ'])
    assert len(pq)==4200
    rows=[]
    for sid,m in manifest.iterrows():
        x,v,s=(float(values[sid,b,'ssim']) for b in ('input','vae','sonicmaster'))
        rows.append(dict(sample_id=sid,source_id=m.source_id,group=m.degradation_group,
            attributes=m.degradations_specifics,flagged=bool(flags[sid]),
            ssim_V_minus_X=v-x,ssim_S_minus_V=s-v,ssim_S_minus_X=s-x,
            pq_S_minus_X=pq[sid,'sonicmaster']-pq[sid,'input'],
            kl_x1000_S_minus_X=float(values[sid,'sonicmaster','kl_x1000']-values[sid,'input','kl_x1000'])))
    frame=pd.DataFrame(rows)
    attrs=sorted({a for value in frame.attributes for a in value.split(';')})
    assert len(attrs)==19
    groups={'All':np.ones(len(frame),dtype=bool)}
    groups.update({name:frame.group.eq(name) for name in ('Single','Double','Triple')})
    groups.update({'type:'+a:frame.attributes.map(lambda s:a in s.split(';')) for a in attrs})
    summaries=[]; coverage=[]
    metrics=['ssim_V_minus_X','ssim_S_minus_V','ssim_S_minus_X','pq_S_minus_X','kl_x1000_S_minus_X']
    for name,mask in groups.items():
        stop(); subset=frame.loc[mask]
        coverage.append(dict(group=name,n_samples=len(subset),n_sources=subset.source_id.nunique(),
            flagged_samples=int(subset.flagged.sum()),
            sources_with_flag=subset.loc[subset.flagged,'source_id'].nunique(),
            flag_fraction=float(subset.flagged.mean())))
        for flag in (False,True):
            part=subset.loc[subset.flagged.eq(flag)]
            for metric in metrics:
                stat=(bootstrap(part.rename(columns={metric:'value'})[['source_id','value']])
                      if len(part) else dict(mean=None,ci_low=None,ci_high=None,n_samples=0,n_sources=0))
                summaries.append(dict(group=name,stratum='flagged' if flag else 'unflagged',metric=metric,**stat))
    frame.to_csv(dest/'per_sample.csv',index=False)
    pd.DataFrame(coverage).to_csv(dest/'coverage.csv',index=False)
    pd.DataFrame(summaries).to_csv(dest/'stratified_baseline_deltas.csv',index=False)
    categories=Counter()
    for sid,part in lag.groupby('sample_id'):
        selected=tuple(sorted(part.loc[part.flag,'pair']))
        categories['+'.join(selected) if selected else 'unflagged']+=1
    result=dict(utc=now(),status='PASS',sample_count=1400,source_count=200,
        flagged_samples=int(flags.sum()),pair_flag_categories=dict(categories),
        groups=len(groups),descriptive_cells=len(summaries),source_bootstrap_reps=1000,
        original_support_retained=True,official_audio_reads=0,metric_calls=0,
        selected_configuration=None,gates_changed=False,inputs_unchanged=all(artifact(p)==pin for p,pin in zip(paths,pins)))
    assert result['inputs_unchanged']
    put(dest/'result.json',result)
    text=['# Baseline profile of the original lag flags','',
        'Post-hoc descriptive analysis of existing run1400 baseline scores. No waveform was read, no metric was recomputed, and no B1 configuration or subset was chosen. The original 387/1400 flags and the failed gate remain unchanged.','',
        'Flags reuse the original any-pair/any-channel absolute correlation lag above one sample or silent/edge rule. They do not identify physical delay. Degradation types overlap; source, variant and effect composition differ between strata. These contrasts cannot establish a causal timing penalty.','',
        '| Group | Samples / sources | Flagged samples / sources | Flagged % |','|---|---:|---:|---:|']
    for row in coverage:
        text.append(f"| {row['group']} | {row['n_samples']} / {row['n_sources']} | {row['flagged_samples']} / {row['sources_with_flag']} | {100*row['flag_fraction']:.2f} |")
    text += ['', '| All: stratum | Contrast | Mean [95% source CI] | Samples / sources |', '|---|---|---|---:|']
    for row in summaries:
        if row['group']=='All':
            text.append(f"| {row['stratum']} | {row['metric']} | {row['mean']:+.6f} [{row['ci_low']:+.6f}, {row['ci_high']:+.6f}] | {row['n_samples']} / {row['n_sources']} |")
    text += ['', 'All 23 groups × two strata × five contrasts are retained in the CSV, including empty strata. Intervals use 1,000 source-cluster resamples with seed 20261108 and are descriptive, without multiplicity-adjusted significance claims. The original branch support/metric recipes are retained; this is not the proposed common-support canonical-runtime B1 comparison.',
        '', 'A higher or lower baseline gain within a flagged stratum does not validate alignment, decide a route, or show that B1 helps. No test-derived threshold, exclusion, correction or method choice follows from this diagnostic.',
        '', f'Evidence: `{dest}/result.json`, `coverage.csv`, `stratified_baseline_deltas.csv`, `per_sample.csv`.']
    document=DOCS/'LAG_FLAG_BASELINE_PROFILE.md'
    document.write_text('\n'.join(text)+'\n')
    record(ctx,'v16_lag_baseline_profile',[*sorted(dest.iterdir()),document],status='PASS',seed=SEED,
           split='official_test_descriptive_existing_baselines',selection=False)
    print(json.dumps(result))


if __name__=='__main__': main()
