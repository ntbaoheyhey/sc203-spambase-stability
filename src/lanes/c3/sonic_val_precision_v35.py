"""Simulate paired source resampling for C1-165 without opening any VAL outcomes."""
import csv
import json
import math
from collections import defaultdict

import numpy as np

SEED=20261120


def matched(curves):
    """Prefer the strongest comparator at every crossing for each oriented endpoint."""
    target = curves[:,0,0]
    grid = curves[:,1:,0]
    best = np.full((len(curves),curves.shape[2]-1),-np.inf)
    for i in range(grid.shape[1]-1):
        left, right = grid[:,i],grid[:,i+1]
        y0,y1 = curves[:,i+1,1:],curves[:,i+2,1:]
        hit = (target>=np.minimum(left,right)-1e-12)&(target<=np.maximum(left,right)+1e-12)
        flat = abs(right-left)<=1e-12
        slope = hit & ~flat
        if slope.any():
            fraction = np.clip((target[slope]-left[slope])/(right[slope]-left[slope]),0,1)
            best[slope] = np.maximum(best[slope], y0[slope]+fraction[:,None]*(y1[slope]-y0[slope]))
        plateau = hit & flat & (abs(target-left)<=1e-12)
        if plateau.any():
            best[plateau] = np.maximum(best[plateau],np.maximum(y0[plateau],y1[plateau]))
    return np.where(np.isfinite(best),curves[:,0,1:]-best,np.nan)


def simulate(array,n,draws,rng):
    m=len(array)
    weights=rng.multinomial(n,np.full(m,1/m),size=draws)/n
    return matched((weights@array.reshape(m,-1)).reshape(draws,*array.shape[1:]))


def write(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def main(spec,out):
    from scipy.stats import t,ncf
    from threadpoolctl import threadpool_limits
    out.mkdir(exist_ok=True)
    arms=spec['arms'];models=spec['models']
    dist=defaultdict(list)
    for sid,key,arm,model,value in spec['distances']:
        dist[sid,arm,model].append(value)
    results=[]
    with threadpool_limits(limits=1):
        for scope,profiles in spec['profiles'].items():
            sids=sorted(profiles)
            if scope=='FOCUS_union':
                metrics=['mel_ssim','mmsnr']; targets=[.03,.5];n_available=spec['counts']['focus_union']
                a=np.array([[[profiles[s][arm][k] for k in ('pq',*metrics)] for arm in arms] for s in sids])
            else:
                metrics=models;targets=[.05]*3;n_available=spec['counts']['vocal']
                assert all(len(dist[s,arm,m])==7 for s in sids for arm in arms for m in models)
                a=np.array([[[profiles[s][arm]['pq'],*[-np.mean(dist[s,arm,m]) for m in models]] for arm in arms] for s in sids])
            central=matched(a.mean(axis=0,keepdims=True))[0]
            grid=sorted(set([len(sids),40,64,90,128,192,256,384,512,768,1024,n_available]))
            for n in grid:
                estimates=simulate(a,n,10000,np.random.default_rng(SEED))
                eligible=np.isfinite(estimates[:,0])
                valid=estimates[eligible]
                if not len(valid):continue
                low,high=np.quantile(valid,[.025,.975],axis=0)
                outer_widths=[];outer_sd=[];outer_coverage=[]
                if n==n_available:
                    outer_rng=np.random.default_rng(SEED+1)
                    for _ in range(200):
                        source_sample=a[outer_rng.integers(len(a),size=len(a))]
                        inner=simulate(source_sample,n,500,outer_rng)
                        ok=np.isfinite(inner[:,0])
                        outer_coverage.append(ok.mean())
                        if ok.sum()>=2:
                            lo,hi=np.quantile(inner[ok],[.025,.975],axis=0)
                            outer_widths.append((hi-lo)/2)
                            outer_sd.append(inner[ok].std(axis=0,ddof=1)*np.sqrt(n))
                for i,(metric,target) in enumerate(zip(metrics,targets)):
                    half=float((high[i]-low[i])/2)
                    row=dict(panel=scope,endpoint=metric,n_pilot_sources=len(a),n_design=n,n_available=n_available,
                             target_delta=target,target_half_width=target/2,pilot_effect=float(central[i]),
                             prediction_ci_low=low[i],prediction_ci_high=high[i],conditional_half_width=half,
                             meets_half_width=half<=target/2,n_cross=int(eligible.sum()),n_no_cross=int((~eligible).sum()),draws=10000,
                             effective_source_sd=valid[:,i].std(ddof=1)*math.sqrt(n),outer_pilots_with_sd=len(outer_sd),
                             outer_pilots=200 if outer_coverage else 0,inner_draws=500 if outer_coverage else 0,
                             outer_sd_low=None,outer_sd_high=None,outer_half_width_low=None,outer_half_width_high=None,
                             outer_cross_fraction_low=None,outer_cross_fraction_high=None)
                    if outer_sd:
                        row['outer_sd_low'],row['outer_sd_high']=np.quantile(np.asarray(outer_sd)[:,i],[.025,.975])
                        row['outer_half_width_low'],row['outer_half_width_high']=np.quantile(np.asarray(outer_widths)[:,i],[.025,.975])
                        row['outer_cross_fraction_low'],row['outer_cross_fraction_high']=np.quantile(outer_coverage,[.025,.975])
                    results.append(row)
    scenarios=[]
    for panel in ('vocal','vocal_any_focus_single','vocal_dark','vocal_xband','vocal_comp','vocal_volume'):
        n=spec['counts'][panel]
        for sigma in (.05,.10,.15,.25,.40):
            target=.05
            critical=t.ppf(.975,n-1);noncentral=target*math.sqrt(n)/sigma
            need=2
            while t.ppf(.975,need-1)*sigma/math.sqrt(need)>.025:
                need+=1
            # Squaring a noncentral t gives F(1, n-1, noncentral**2). Its CDF
            # stays finite in the high-power tail on the pinned Kaggle runtime.
            power = float(1 - ncf.cdf(critical**2, 1, n-1, noncentral**2))
            if not math.isfinite(power) or not 0 <= power <= 1:
                raise ValueError('Nonfinite paired-t power')
            scenarios.append(dict(panel=panel,n_available=n,assumed_paired_song_sd=sigma,target_A_minus_B=target,
                 expected_half_width=critical*sigma/math.sqrt(n),n_required_half_width_0025=need,
                 gaussian_paired_t_power=power,
                 basis='SD scenario for each separator; Gaussian iid song-level differences'))
    write(out/'matched_precision.csv',results);write(out/'localisation_scenarios.csv',scenarios)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE',design='C1-165',seed=SEED,counts=spec['counts'],
            fit_focus=28,fit_vocal=17,n_matched_rows=len(results),n_scenario_rows=len(scenarios),
            opened_val_outcomes=0,gpu_hours=0),indent=2)+'\n')
