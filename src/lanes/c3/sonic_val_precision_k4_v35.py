"""C1-187: check the original r2 calculations against independent reductions on the same pilot draws."""
import csv
import hashlib
import json
import math
from pathlib import Path
import sys


def pilot_array(spec,panel):
    import numpy as np
    source_ids=sorted(spec['profiles'][panel])
    endpoints=('mel_ssim','mmsnr') if panel=='FOCUS_union' else spec['models']
    distances={}
    if panel=='vocal_panel':
        for sid,key,arm,model,value in spec['distances']:
            pair=(sid,arm,model)
            if key in distances.setdefault(pair,{}):
                raise ValueError('Duplicate original vocal variant')
            distances[pair][key]=value
    rows=[]
    for sid in source_ids:
        curve=[]
        for arm in spec['arms']:
            data=spec['profiles'][panel][sid][arm]
            if panel=='FOCUS_union':
                values=[data[k] for k in endpoints]
            else:
                values=[]
                for model in endpoints:
                    parts=distances[sid,arm,model]
                    if len(parts)!=7:
                        raise ValueError('Incomplete vocal pilot')
                    values.append(-math.fsum(parts.values())/7)
            curve.append([data['pq'],*values])
        rows.append(curve)
    return endpoints,np.asarray(rows,dtype=np.float64)


def recompute_draws(sources, n, count, rng, crossing):
    import numpy as np
    m=len(sources)
    multiplicities=rng.multinomial(n,np.full(m,1/m),size=count)
    curves=np.zeros((count,*sources.shape[1:]),dtype=np.float64)
    for i,source in enumerate(sources):
        curves+=multiplicities[:,i,None,None]*source
    return np.array([crossing(curve) for curve in curves/n])


def check_design(spec, out, crossing):
    import numpy as np
    from scipy.integrate import quad
    from scipy.special import betaincinv, ndtr
    from scipy.stats import chi2
    seed=20261120
    with (out/'matched_precision.csv').open(newline='') as f:
        original=list(csv.DictReader(f))
    with (out/'localisation_scenarios.csv').open(newline='') as f:
        scenarios=list(csv.DictReader(f))
    maximum=0.
    def check(actual, expected):
        nonlocal maximum
        delta=abs(float(actual)-float(expected))
        if not math.isfinite(delta) or delta>1e-8:
            raise ValueError('Independent design results differ')
        maximum=max(maximum,delta)
    primary=[];checked=0
    for panel,available in [('FOCUS_union',spec['counts']['focus_union']),('vocal_panel',spec['counts']['vocal'])]:
        endpoints,array=pilot_array(spec,panel)
        records=[r for r in original if r['panel']==panel]
        point=crossing(np.mean(array,axis=0))
        for n in sorted({int(r['n_design']) for r in records}):
            sample=recompute_draws(array,n,10000,np.random.default_rng(seed),crossing)
            finite=np.isfinite(sample).all(axis=1)
            selected=sample[finite]
            bounds=np.quantile(selected,[.025,.975],axis=0)
            outer_width=[];outer_sd=[];outer_cross=[]
            if n==available:
                rng=np.random.default_rng(seed+1)
                for _ in range(200):
                    ids=rng.integers(len(array),size=len(array))
                    inner=recompute_draws(array[ids],n,500,rng,crossing)
                    ok=np.isfinite(inner).all(axis=1)
                    outer_cross.append(int(ok.sum()))
                    if ok.sum()>=2:
                        lo,hi=np.quantile(inner[ok],[.025,.975],axis=0)
                        outer_width.append((hi-lo)/2)
                        outer_sd.append(np.std(inner[ok],axis=0,ddof=1)*np.sqrt(n))
            for row in (r for r in records if int(r['n_design'])==n):
                i=list(endpoints).index(row['endpoint'])
                width=float((bounds[1,i]-bounds[0,i])/2)
                check(row['pilot_effect'],point[i])
                check(row['conditional_half_width'],width)
                check(row['prediction_ci_low'],bounds[0,i]);check(row['prediction_ci_high'],bounds[1,i])
                check(row['effective_source_sd'],np.std(selected[:,i],ddof=1)*np.sqrt(n))
                if ((int(row['n_cross']),int(row['n_no_cross']),int(row['draws']))!=(len(selected),10000-len(selected),10000)
                        or int(row['n_pilot_sources'])!=len(array) or int(row['n_available'])!=available):
                    raise ValueError('Independent design counts differ')
                checked+=1
                if n!=available:
                    continue
                widths=np.asarray(outer_width)[:,i]
                if (int(row['outer_pilots_with_sd']),int(row['outer_pilots']),int(row['inner_draws']))!=(len(widths),200,500):
                    raise ValueError('Independent nested pilot counts differ')
                for tag,values in [('outer_half_width',widths),('outer_sd',np.asarray(outer_sd)[:,i]),
                                   ('outer_cross_fraction',np.asarray(outer_cross)/500)]:
                    lo,hi=np.quantile(values,[.025,.975])
                    check(row[tag+'_low'],lo);check(row[tag+'_high'],hi)
                primary.append(dict(row,outer_half_width_min=float(min(widths)),outer_half_width_max=float(max(widths)),
                                    outer_cross_draws_min=min(outer_cross),outer_cross_draws_max=max(outer_cross),
                                    outer_pilots_without_width=200-len(widths)))
    def critical(n):
        z=betaincinv((n-1)/2,.5,.05)
        return math.sqrt((n-1)*(1-z)/z)
    for row in scenarios:
        n=int(row['n_available']);sigma=float(row['assumed_paired_song_sd'])
        if n!=spec['counts'][row['panel']]:
            raise ValueError('Localisation scenario population changed')
        df=n-1; cutoff=critical(n); theta=.05*math.sqrt(n)/sigma
        def integrand(v):
            q=cutoff*math.sqrt(v/df)
            return float((ndtr(q-theta)-ndtr(-q-theta))*chi2.pdf(v,df))
        upper=chi2.isf(1e-14,df)
        beta,_=quad(integrand,0,upper,points=[df],epsabs=2e-12,epsrel=2e-12)
        check(row['gaussian_paired_t_power'],1-beta)
        check(row['expected_half_width'],cutoff*sigma/math.sqrt(n))
        need=int(row['n_required_half_width_0025'])
        if critical(need)*sigma/math.sqrt(need)>.025 or (need>2 and critical(need-1)*sigma/math.sqrt(need-1)<=.025):
            raise ValueError('Independent required sample size differs')
    if checked!=len(original) or len(primary)!=5 or len(scenarios)!=30:
        raise ValueError('Missing registered design outputs')
    with (out/'primary_precision_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(primary[0]));writer.writeheader();writer.writerows(primary)
    return dict(matched_rows_checked=checked,primary_rows_with_nested_check=len(primary),
                localisation_scenarios_checked=len(scenarios),max_absolute_difference=maximum,
                method='independent per-source sums and scalar segment enumeration; beta critical value and conditional normal integration')


def main(spec,out):
    from threadpoolctl import threadpool_limits
    cwd=Path.cwd()
    if cwd.name!='working' or cwd.parent.name!='kaggle' or not (cwd.parent/'input').is_dir():
        raise RuntimeError('Real C1-187 precision runs on private Kaggle')
    for stem,source in spec.pop('modules').items():
        if stem not in ('frozen_precision_r2','independent_ext'):
            raise ValueError('Unexpected design module')
        (cwd/(stem+'.py')).write_text(source)
    sys.path.insert(0,str(cwd))
    from frozen_precision_r2 import main as original_design
    from independent_ext import independent_effect
    original_design(spec,out)
    with threadpool_limits(limits=1):
        verification=check_design(spec,out,independent_effect)
    result=json.loads((out/'result.json').read_bytes())
    result.update(release='C1-187',ref=spec['ref'],version=1,analysis_manifest_sha256=spec['analysis_manifest_sha256'],
                  execution_manifest_sha256=spec['execution_manifest_sha256'],panel_variant_counts=spec['panel_variant_counts'],
                  original_r2_ref=spec['original_r2_ref'],pilot_sha256=spec['pilot_sha256'],
                  r2_worker_sha256=spec['r2_worker_sha256'],independent_check=verification)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
