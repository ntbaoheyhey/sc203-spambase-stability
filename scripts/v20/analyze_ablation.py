"""Stored train-score analysis; no audio/model/network operations."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import warnings
import numpy as np
from scipy.stats import spearmanr, t as student_t
from s2_lite import holm, FAD

SEED=20261110
REPS=1000
PRIMARY=tuple('R'+str(i) for i in range(8))
METRICS=('ssim','kl_x1000','pq','lsd','mr_stft','visqol','aligned_ssim')


def value(record,metric):
    scores=record['scores']
    if metric=='visqol':return scores['visqol']['value']
    if metric=='aligned_ssim':return scores['alignment']['aligned_ssim']
    return scores[metric]


def estimate(values,draws):
    a=np.asarray(values,dtype=float)
    assert a.ndim==1 and np.isfinite(a).all()
    samples=a[draws].mean(1)
    lo,hi=np.quantile(samples,[.025,.975])
    return dict(mean=float(a.mean()),ci_low=float(lo),ci_high=float(hi),sources=len(a))


def ratio_interval(numerator,denominator,draws):
    n=np.asarray(numerator,dtype=float);d=np.asarray(denominator,dtype=float)
    assert n.shape==d.shape and np.isfinite(n).all() and np.isfinite(d).all()
    nd=n[draws].mean(1);dd=d[draws].mean(1)
    if d.mean()<=0 or np.any(dd<=0):
        return dict(mean=None,ci_low=None,ci_high=None,status='NONPOSITIVE_DENOMINATOR',
            nonpositive_bootstrap_denominators=int(np.sum(dd<=0)))
    samples=nd/dd;lo,hi=np.quantile(samples,[.025,.975])
    return dict(mean=float(n.mean()/d.mean()),ci_low=float(lo),ci_high=float(hi),status='ESTIMABLE')


def source_p(values,direction):
    a=np.asarray(values,dtype=float)*direction
    se=float(a.std(ddof=1)/np.sqrt(len(a)))
    if se==0:return 0. if a.mean()>0 else 1.
    return float(student_t.sf(a.mean()/se,len(a)-1))


def correlation(x,y):
    x=np.asarray(x,dtype=float);y=np.asarray(y,dtype=float)
    assert x.shape==y.shape and np.isfinite(x).all() and np.isfinite(y).all()
    if len(x)<3 or np.ptp(x)==0 or np.ptp(y)==0:
        return dict(rho=None,n=len(x),reason='constant or insufficient values')
    with warnings.catch_warnings():
        warnings.simplefilter('error');r=spearmanr(x,y)
    return dict(rho=float(r.statistic),n=len(x),p=None,
        inference='descriptive only; repeated rows within source are dependent')


def analyze(records,latents,sources):
    sources=sorted(sources)
    assert len(sources)>=2 and len(sources)==len(set(sources))
    assert all(r['official_split']=='train' for r in records)
    assert {r['source_id'] for r in records}==set(sources)
    assert len({(r['source_id'],r['key']) for r in records})==len(records)
    grouped=collections.defaultdict(list)
    for r in records:grouped[r['source_id'],r['row']].append(r)
    rows=sorted({r['row'] for r in records})
    assert set(PRIMARY)<=set(rows)
    assert all((s,row) in grouped for s in sources for row in rows),'No missing-source imputation'
    expected={'R0':1,'R1':1,'R2':1,'R3':3,'R4':7,'R5':7,'R6':7,'R7':7}
    for s in sources:
        for row,n in expected.items():assert len(grouped[s,row])==n,(s,row)
    draws=np.random.default_rng(SEED).integers(len(sources),size=(REPS,len(sources)))
    arrays={(row,m):np.array([np.mean([value(r,m) for r in grouped[s,row]]) for s in sources])
        for row in rows for m in METRICS}
    table={row:{m:estimate(arrays[row,m],draws) for m in METRICS} for row in rows}
    for row in rows:
        rr=[r for r in records if r['row']==row]
        clean=np.array([grouped[r['source_id'],'R0'][0]['scores']['clap'] for r in rr])
        embedded=np.array([r['scores']['clap'] for r in rr])
        f=FAD([r['source_id'] for r in rr],dict(clean=clean,output=embedded))
        table[row]['fad_clap_point']=f.values(np.ones(len(f.units)),['output'])['output']
    ssim=lambda r:arrays[r,'ssim']
    gains={r:arrays[r,'aligned_ssim']-ssim(r) for r in rows}
    delta={'H1':ssim('R2')-ssim('R5'),'H2':ssim('R3')-ssim('R2'),
        'H3':np.stack([gains[r] for r in PRIMARY]).mean(0),
        'H4':ssim('R4')-ssim('R3')}
    thresholds={'H1':-.10,'H2':-.02,'H3':.02,'H4':-.02}
    hypotheses={}
    p=[source_p(delta[h],1 if h=='H3' else -1) for h in delta]
    adjusted=holm(p)
    for i,(h,d) in enumerate(delta.items()):
        result=estimate(d,draws);direction=1 if h=='H3' else -1
        result.update(threshold=thresholds[h],effect_threshold_met=bool(direction*result['mean']>=direction*thresholds[h]),
            ci_excludes_zero_in_expected_direction=bool(result['ci_low']>0 if direction==1 else result['ci_high']<0),
            holm=adjusted[i],within_extension_band=bool(abs(result['mean']-thresholds[h])<=.01))
        result['supported']=bool(result['effect_threshold_met'] and result['ci_excludes_zero_in_expected_direction'] and adjusted[i]['reject_at_0p05'])
        hypotheses[h]=result
    total=ssim('R0')-ssim('R3')
    shares={name:ratio_interval(n,total,draws) for name,n in
        [('codec',ssim('R0')-ssim('R2')),('generation',ssim('R2')-ssim('R3')),('timing',gains['R3'])]}
    measurement=estimate(ssim('R6')-ssim('R5'),draws)
    measurement.update(published_run1400_drop=-.2318,absolute_discrepancy=abs(measurement['mean']+.2318))
    measurement['requires_diagnosis']=measurement['absolute_discrepancy']>.05
    extend=any(h['within_extension_band'] for h in hypotheses.values()) and len(sources)<90
    if measurement['requires_diagnosis']:branch='MEASUREMENT_DIAGNOSIS_REQUIRED'
    elif extend:branch='REGISTERED_EXTENSION_REQUIRED'
    elif any(s['mean'] is None for s in shares.values()):branch='UNRESOLVED_WAIT_USER'
    elif shares['timing']['mean']>.5:branch='TIMING_WAIT_USER'
    elif shares['codec']['mean']>=.70:branch='CODEC_G2_ALLOWED'
    elif shares['generation']['mean']>=.50:branch='GENERATION_SDEDIT_DESIGN_WAIT_USER'
    else:branch='UNRESOLVED_WAIT_USER'
    primary_records=[r for r in records if r['row'] in PRIMARY]
    comparisons=('visqol','lsd','mr_stft','pq')
    correlations={'all_records':{m:correlation([value(r,'ssim') for r in primary_records],
        [value(r,m) for r in primary_records]) for m in comparisons},'source_row_means':{},'row_pairs':{}}
    for m in comparisons:
        correlations['source_row_means'][m]=correlation(np.concatenate([arrays[r,'ssim'] for r in PRIMARY]),
            np.concatenate([arrays[r,m] for r in PRIMARY]))
    for a,b in itertools.combinations(PRIMARY,2):
        correlations['row_pairs'][a+'-'+b]={m:dict(
            pooled_source_means=correlation(np.r_[arrays[a,'ssim'],arrays[b,'ssim']],np.r_[arrays[a,m],arrays[b,m]]),
            paired_deltas=correlation(arrays[a,'ssim']-arrays[b,'ssim'],arrays[a,m]-arrays[b,m])) for m in comparisons}
    sensitivity={r:{m:estimate(arrays[r,m]-arrays['R0',m],draws) for m in METRICS}
        for r in rows if r.startswith('sensitivity:')}
    latent_groups=collections.defaultdict(list)
    assert len({(r['source_id'],r['key']) for r in latents})==len(latents)
    for r in latents:latent_groups[r['source_id'],r['row']].append(r)
    latent_summary={}
    for row in ('R3','R3-steps25','R7'):
        assert all((s,row) in latent_groups for s in sources)
        assert all(len(latent_groups[s,row])=={'R3':3,'R3-steps25':1,'R7':7}[row] for s in sources)
        measures={}
        for metric in ('l2','relative_l2','cosine_distance'):
            vals=np.array([np.mean([r['z_vs_ec'][metric] for r in latent_groups[s,row]]) for s in sources])
            measures['z_vs_ec_'+metric]=estimate(vals,draws)
            if row=='R7':
                baseline=np.array([np.mean([r['ex_vs_ec'][metric] for r in latent_groups[s,row]]) for s in sources])
                measures['ex_vs_ec_'+metric]=estimate(baseline,draws)
                measures['generated_minus_input_'+metric]=estimate(vals-baseline,draws)
        latent_summary[row]=measures
    mismatch=[dict(source_id=r['source_id'],key=r['key']) for r in latents
        if r['row']=='R7' and not r['pcm16_bit_identical']]
    sides={}
    for a,b in [('R3-steps25','R3'),('R2-MS','R2'),('R2-MS-GPU','R2-MS')]:
        # The 25-step contrast uses the same seed 0, not the three-seed mean.
        baseline=arrays[b,'ssim']
        if a=='R3-steps25':
            baseline=np.array([next(r for r in grouped[s,'R3'] if r['seed']==0)['scores']['ssim'] for s in sources])
        sides[a+'-minus-'+b]=estimate(arrays[a,'ssim']-baseline,draws)
    export={r:{m:estimate(arrays[r+'-float',m]-arrays[r,m],draws) for m in METRICS}
        for r in ('R3','R7','R3-steps25')}
    return dict(status='COMPLETE',scientific_label='TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION',sources=sources,
        records=len(records),seed=SEED,resamples=REPS,source_aggregation='equal variant/seed mean, then equal sources',
        row_table=table,aligned_gain={r:estimate(g,draws) for r,g in gains.items()},hypotheses=hypotheses,
        component_shares=shares,measurement_check=measurement,extension_required=extend,decision_branch=branch,
        g2_allowed=branch=='CODEC_G2_ALLOWED',correlations=correlations,sensitivity_deltas=sensitivity,
        latent_summary=latent_summary,side_contrasts=sides,float_minus_pcm16=export,r7_rerender_mismatches=mismatch,
        r7_float_export_contrast_interpretable=not mismatch,
        latent_caveat='Distances and reconstruction losses diagnose this pipeline; they do not prove a universal decoder bound',
        metric_orientation=dict(ssim='higher',visqol='higher',pq='higher',lsd='lower',mr_stft='lower'))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('manifest');parser.add_argument('destination');parser.add_argument('results',nargs='+')
    args=parser.parse_args();dest=Path(args.destination);assert not dest.exists()
    manifest=json.loads(Path(args.manifest).read_text());records=[];latents=[];seen=set();evidence=[]
    for name in args.results:
        path=Path(name);data=json.loads(path.read_text());assert data['status']=='COMPLETE'
        ids={r['source_id'] for r in data['rows']};assert not ids & seen;seen|=ids
        records.extend(data['rows']);latents.extend(data['latents'])
        evidence.append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    assert seen==set(manifest['sources'])
    result=analyze(records,latents,manifest['sources']);result['evidence']=evidence
    result['manifest_sha256']=hashlib.sha256(Path(args.manifest).read_bytes()).hexdigest()
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x') as f:json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps({k:result[k] for k in ('status','records','decision_branch','g2_allowed')}))


if __name__=='__main__':main()
