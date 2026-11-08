"""Prespecified listening analysis, exercised only with explicitly synthetic data.

Wilcoxon uses listener means conditional on the clip set; two-way bootstrap
resamples listeners and sources. Never treat individual ratings as independent.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.stats import norm, t, wilcoxon

CONTRASTS=[('SonicMaster','Copy'),('FixedBlend','SonicMaster'),('Loudness_DSP','SonicMaster')]


def holm(values):
    p=np.asarray(values,dtype=float);out=np.empty(len(p));prior=0.
    for k,i in enumerate(np.argsort(p)):
        prior=max(prior,min(1.,float(p[i])*(len(p)-k)));out[i]=prior
    return out


def crossed_variance(d):
    d=np.asarray(d,dtype=float); n,c=d.shape
    if min(n,c)<3 or not np.isfinite(d).all():raise ValueError('Need at least3 listeners and3 sources')
    mean=d.mean(); residual=d-d.mean(1)[:,None]-d.mean(0)[None,:]+mean
    ve=float((residual**2).sum()/((n-1)*(c-1)))
    vl=max(0.,float(c*np.var(d.mean(1),ddof=1)-ve)/c)
    vc=max(0.,float(n*np.var(d.mean(0),ddof=1)-ve)/n)
    return {'listener':vl,'source':vc,'interaction':ve}


def two_way_ci(d,seed=15007,repeats=10000):
    d=np.asarray(d,dtype=float);n,c=d.shape;rng=np.random.default_rng(seed)
    values=np.empty(repeats)
    for i in range(repeats):
        li=rng.integers(n,size=n);so=rng.integers(c,size=c)
        values[i]=d[li[:,None],so].mean()
    return np.percentile(values,[2.5,97.5]).tolist()


def matrix(rows,method,reference):
    listeners=sorted({r['anonymous_id'] for r in rows});sources=sorted({r['source_id'] for r in rows})
    keyed={}
    for r in rows:
        if r['condition'] not in [method,reference]:continue
        k=(r['anonymous_id'],r['source_id'],r['condition'])
        if k in keyed:raise ValueError('Duplicate rating')
        score=float(r['score'])
        if not np.isfinite(score) or not 0<=score<=100:raise ValueError('Invalid score')
        keyed[k]=score
    if len(keyed)!=len(listeners)*len(sources)*2:raise ValueError('Incomplete crossed design; report missingness, do not silently drop')
    d=np.array([[keyed[l,s,method]-keyed[l,s,reference] for s in sources] for l in listeners])
    return d,listeners,sources


def analyze(rows,repeats=10000):
    result=[]
    for method,reference in CONTRASTS:
        d,li,so=matrix(rows,method,reference);means=d.mean(1)
        p=float(wilcoxon(means,method='auto').pvalue) if np.any(means) else 1.
        result.append({'method':method,'reference':reference,'mean_difference':float(d.mean()),
            'two_way_ci95':two_way_ci(d,repeats=repeats),'wilcoxon_listener_mean_p':p,
            'listeners':len(li),'sources':len(so),'variance_components':crossed_variance(d),
            'p_scope':'listener-level signed-rank, conditional on these clips; CI is two-way exploratory bootstrap'})
    for r,p in zip(result,holm([r['wilcoxon_listener_mean_p'] for r in result])):r['holm_p']=float(p)
    return result


def simulated_power(components,n,c=24,repeats=1000,seed=15007,effect=5.,family=3):
    rng=np.random.default_rng(seed); successes=0
    for _ in range(repeats):
        d=effect+rng.normal(0,np.sqrt(components['listener']),size=(n,1))+rng.normal(0,np.sqrt(components['source']),size=(1,c))+rng.normal(0,np.sqrt(components['interaction']),size=(n,c))
        v=crossed_variance(d);parts=np.array([v['listener']/n,v['source']/c,v['interaction']/(n*c)])
        total=parts.sum()
        if total==0:p=0. if d.mean()!=0 else 1.
        else:
            df=total**2/np.sum(parts**2/np.array([n-1,c-1,(n-1)*(c-1)]))
            p=float(2*t.sf(abs(d.mean())/np.sqrt(total),df))
        successes+=p<.05/family
    p=successes/repeats;se=np.sqrt(p*(1-p)/repeats)
    return {'listeners':n,'sources':c,'power':p,'mc_se':float(se),'repeats':repeats,'effect':effect,
        'components':components,'family_alpha':.05,'planning_test':'crossed-moment t, Satterthwaite; Bonferroni conservative for Holm',
        'note':'planning approximation; validate final N with preregistered fitted mixed model and pilot uncertainty'}


def synthetic_rows(n=12,c=24,seed=15007):
    rng=np.random.default_rng(seed);base=65+rng.normal(0,2,(n,1))+rng.normal(0,3,(1,c));rows=[]
    offsets={'Copy':0.,'SonicMaster':5.,'FixedBlend':0.,'Loudness_DSP':0.}
    for name,offset in offsets.items():
        scores=np.clip(base+offset+rng.normal(0,.5,(n,c)),0,100)
        for i in range(n):
            for j in range(c):rows.append({'anonymous_id':f'P{i+1:03d}','source_id':f'SYNTH{j+1:03d}','condition':name,'score':float(scores[i,j]),'synthetic':True})
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--synthetic',action='store_true');args=parser.parse_args()
    rows=list(csv.DictReader(args.input.open()))
    flags={str(r.get('synthetic','')).lower() for r in rows}
    if args.synthetic and flags!={'true'}:raise ValueError('Synthetic inputs must be marked true')
    if not args.synthetic and 'true' in flags:raise ValueError('Never present synthetic observations as human results')
    result={'synthetic':args.synthetic,'no_human_result_claim':args.synthetic,'analysis':analyze(rows)}
    with args.output.open('x') as stream:json.dump(result,stream,indent=2,allow_nan=False)


if __name__=='__main__':main()
