"""Scalar Python aggregation and SciPy centered-SVD audit of frozen M4 outputs."""
from common import *
import math
import csv
import numpy as np
from fad_stability import independent_fad


def mean(v):return math.fsum(float(x) for x in v)/len(v)
def quantile(v,p):
    a=sorted(float(x) for x in v);t=(len(a)-1)*p;i=math.floor(t);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(t-i)


def main():
    ctx=launch('independent-m4','scripts/v14/independent_m4.py');lock=mutex(); dest=OUT/'independent-m4';dest.mkdir()
    plan=read(OUT/'m4/audit-plan.json');checks=[]
    for i,a in enumerate(plan['aggregate_samples']):
        stop(); v=a['values'];n=len(v);ix=np.random.default_rng(plan['seed']).integers(n,size=(plan['bootstrap'],n));boots=[mean([v[j] for j in kk]) for kk in ix]
        if a['kind']=='mean': actual={'mean':mean(v),'ci_low':quantile(boots,.025),'ci_high':quantile(boots,.975)}
        else:
            wins=[float(x>0) for x in v];wb=[mean([wins[j] for j in kk]) for kk in ix]
            actual={'copy_wins':sum(x>0 for x in v),'model_wins':sum(x<0 for x in v),'ties':sum(x==0 for x in v),'copy_win_probability':mean(wins),'prob_ci_low':quantile(wb,.025),'prob_ci_high':quantile(wb,.975),'copy_favorable_delta':mean(v),'delta_ci_low':quantile(boots,.025),'delta_ci_high':quantile(boots,.975)}
        for key,value in actual.items():
            error=abs(value-a['row'][key]);checks.append(dict(index=i,kind=a['kind'],metric=a['row']['metric'],field=key,error=error,passed=error<=1e-10))
    cache=np.load(V12/'pilot-cache.npz');ix=np.load(OUT/'m4/bootstrap-indices.npy');fadchecks=[]
    methods={'Copy':cache['emb'][:,0],'SonicMaster':cache['emb'][:,4]}
    rows=read(V12/'pilot-rows.json');prev=list(csv.DictReader((V12/'m4-per-source.csv').open()))
    for name in ['M3_selected_OOF','PQ_feasible_oracle']:
        lookup={r['source_id']:r for r in prev if r['method']==name};alpha=[0,.25,.5,.75,1,1.25]
        methods[name]=np.array([cache['emb'][i,alpha.index(float(lookup[r['source_id']]['alpha']))] for i,r in enumerate(rows)])
    means=list(csv.DictReader((OUT/'m4/means.csv').open()))
    for method,ee in methods.items():
        stop(); target=cache['target'];boot=[independent_fad(ee[k],target[k]) for k in ix];point=independent_fad(ee,target)
        expected=next(r for r in means if r['method']==method and r['metric']=='fad_clap')
        for key,value in [('mean',point),('ci_low',quantile(boot,.025)),('ci_high',quantile(boot,.975))]:
            error=abs(value-float(expected[key]));fadchecks.append(dict(method=method,field=key,error=error,passed=error<=1e-7))
        print('independent FAD',method,flush=True)
    result={'utc':now(),'status':'PASS' if all(r['passed'] for r in checks+fadchecks) else 'FAIL','aggregate_checks':checks,'FAD_checks':fadchecks,'aggregate_sample_rows':len(plan['aggregate_samples']),'FAD_sample_rows':len(methods),'FAD_total_rows':sum(r['metric']=='fad_clap' for r in means),'FAD_fraction':len(methods)/sum(r['metric']=='fad_clap' for r in means),'aggregate_tolerance':1e-10,'FAD_tolerance':1e-7,'scope':'Python math.fsum and explicit sorted-linear percentile, fresh same-seed source indices; SciPy centered-feature SVD vs primary NumPy raw-Gram eigendecomposition. No shared fitting. Statistics only; same cached learned embeddings; P13 remains FAIL. Full predeclared batch retained even on mismatch.'}
    put(dest/'result.json',result);record(ctx,'v14_independent_m4',[dest/'result.json'],status=result['status'])

if __name__=='__main__':main()
