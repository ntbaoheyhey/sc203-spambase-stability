"""Planted-data validation only; no stored benchmark values are read."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np
from threadpoolctl import threadpool_limits
import s2_lite as s
sys.path.insert(0,'scripts/v16')
from b1_statistics import paired_summary, holm_adjust
from b1_aggregate_statistics import guard_contrasts
from baseline_analysis import frechet


def main():
    started=time.monotonic(); checks=[]
    source=['a','a','a','b','c','c']; a=np.array([1.,2.,3.,4.,5.,6.]); b=a*.2
    actual=s.paired(source,a,b,'ssim')
    reference=paired_summary(list(map(str,range(6))),source,a,b,True)
    for k,v in actual.items():
        if k in reference: assert v==reference[k], (k,v,reference[k])
    units,inverse,draw=s.draws(source)
    brute=[np.concatenate([np.flatnonzero(inverse==i) for i in d]) for d in draw]
    np.testing.assert_allclose(np.quantile([(a-b)[ix].mean() for ix in brute],[.025,.975]),[actual['ci_low'],actual['ci_high']],rtol=0,atol=1e-14)
    assert s.paired(['a'],[1],[0],'ssim')['ci_low'] is None
    assert s.paired(['a','b'],[1,1],[0,0],'ssim')['one_sided_p'] is None
    checks.append('Source bootstrap: unequal cluster sizes, exact multiplicities, seed, CI, cluster-t, singleton and degenerate cases')
    ps=[.001,.012,.04,None,.2]; hs=s.holm(ps)
    assert hs==list(holm_adjust(dict(enumerate(ps))).values())
    np.testing.assert_allclose([h['adjusted_p'] for h in hs if h['adjusted_p'] is not None],[.005,.048,.12,.4])
    for n in (4600,2300):assert s.holm([.000001]+[None]*(n-1))[0]['adjusted_p']==n*.000001
    checks.append('Holm: planted adjusted p-values, missing slots and both complete planned families')
    branches=s.FIXED+s.COMPARATORS
    rows=[dict(sample_id='synthetic-'+str(i),source_id='s'+str(i//2),attributes=['comp'],group='Single') for i in range(12)]
    errors={b:{r['sample_id']:{'comp':1.+.03*j+(-1)**i*.1} for i,r in enumerate(rows)} for j,b in enumerate(branches)}
    arrays={(b,'comp'):np.array([errors[b][r['sample_id']]['comp'] for r in rows]) for b in branches}
    for den in (None,{'comp':2.}):
        pts,boots=s.guard(rows,arrays,branches,den)
        ref=guard_contrasts(rows,errors,include_clip=True,frozen_denominators=den)
        for b in branches:
            np.testing.assert_allclose(pts[b]['average'],ref['point_guards'][b]['average_normalized_deterioration'],atol=1e-14)
        for m in s.FIXED:
            for b in s.COMPARATORS:np.testing.assert_allclose(np.array(boots[m])-boots[b],ref['bootstrap_differences'][m,b],atol=1e-14)
    pts,boots=s.guard(rows,arrays,branches,{})
    assert pts['B1-0']['average'] is None and all(v is None for v in boots['B1-0'])
    positive={('input','comp'):np.ones(12),('sonicmaster','comp'):np.ones(12),('B1-0','comp'):np.tile([.5,1.5],6)}
    assert s.guard(rows,positive,('input','sonicmaster','B1-0'))[0]['B1-0']['average']==0
    rare=copy.deepcopy(rows); rare[-1]['attributes']=['comp','volume']
    rare_arrays=dict(arrays)
    for b in branches:rare_arrays[b,'volume']=np.ones(12)
    assert any(v is None for v in s.guard(rare,rare_arrays,branches)[1]['B1-0'])
    checks.append('Guard: post-mean positive part, both denominator scopes, missing frozen denominator and support-losing resamples')
    rng=np.random.default_rng(42); clean=np.repeat(rng.normal(size=(6,20)),2,axis=0)
    vectors={'clean':clean,'method':rng.normal(size=(12,20))}
    fad=s.FAD([r['source_id'] for r in rows],vectors); errors_fad=[]
    for weights in [np.ones(6)]+[np.bincount(d,minlength=6) for d in fad.sampled[:25]]:
        ix=np.repeat(np.arange(12),weights.astype(int)[fad.inverse])
        value=fad.values(weights,('method',))['method']; expected=frechet(vectors['method'][ix],clean[ix])
        errors_fad.append(abs(value-expected)); assert abs(value-expected)<3e-6,(value,expected)
    checks.append('FAD: full covariance formula vs complete-clean-span algebra on repeated sources and resamples; tolerance 3e-6 for singular-covariance eigensolver roundoff')
    contrasts={(metric,'B1-0',b):dict(ci_low=.01 if metric=='ssim' else -.03,ci_high=.03 if metric=='ssim' else -.01,delta_method_minus_comparator=.02 if metric=='ssim' else 0.) for metric in s.SCALARS for b in s.COMPARATORS}
    means={('kl_x1000',b):1. for b in branches}
    guards={b:dict(average=0.,attributes=[dict(eligible=True,normalized_deterioration=0.)]) for b in branches}
    def result(c=contrasts,m=means,g=guards,complete=True):return s.criteria('B1-0',c,m,g,complete)
    assert result()['status']=='PASS'
    for number in range(1,8):
        c,m,g=map(copy.deepcopy,(contrasts,means,guards)); complete=True
        if number==1:c['ssim','B1-0','sonicmaster']['ci_low']=0.
        if number==2:c['pq','B1-0','sonicmaster']['delta_method_minus_comparator']=-.10001
        if number==3:m['kl_x1000','B1-0']=1.05001
        if number==4:
            for metric in ('ssim','mr_stft','lsd'):c[metric,'B1-0','input'].update(ci_low=-.1,ci_high=.1)
        if number==5:complete=False
        if number==6:g['B1-0']['average']=.02001
        if number==7:c['ssim','B1-0','vrg_residual_1']['delta_method_minus_comparator']=0.
        assert result(c,m,g,complete)['criteria'][str(number)]=='FAIL', number
        c,m,g=map(copy.deepcopy,(contrasts,means,guards)); complete=True
        if number==1:c['ssim','B1-0','sonicmaster']['ci_low']=None
        if number==2:c['pq','B1-0','sonicmaster']['delta_method_minus_comparator']=None
        if number==3:m['kl_x1000','B1-0']=None
        if number==4:
            for metric in ('ssim','mr_stft','lsd'):c[metric,'B1-0','input'].update(ci_low=None,ci_high=None)
        if number==5:complete=None
        if number==6:g['B1-0']['average']=None
        if number==7:g['vrg_residual_1']['average']=None
        assert result(c,m,g,complete)['criteria'][str(number)]=='NA', number
    g=copy.deepcopy(guards); g['B1-0']['attributes'][0]['normalized_deterioration']=.05001
    assert result(g=g)['criteria']['6']=='FAIL'
    g['B1-0']['attributes'][0]['eligible']=False
    assert result(g=g)['criteria']['6']=='PASS'
    checks.append('All seven criteria: planted PASS, FAIL and NA; exact thresholds, eligible-attribute limit, residual strict point dominance and common fidelity metric')
    sample=[dict(r,attributes=['comp']) for r in rows]
    scores=[dict(sample_id=r['sample_id'],branch=b,metric=m,value=1.) for r in sample for b in s.BRANCHES for m in s.SCALARS+('comp',)]
    emb=[dict(sample_id=r['sample_id'],branch=b,embedding=[1.,2.]) for r in sample for b in s.BRANCHES+('clean',)]
    s.validate(sample,scores,emb,s.BRANCHES)
    for ss in (scores+scores[:1],scores[1:],scores[:-1]+[dict(scores[-1],value=float('nan'))]):
        try:s.validate(sample,ss,emb,s.BRANCHES)
        except AssertionError:pass
        else:raise AssertionError('bad scores accepted')
    checks.append('Strict score coverage: duplicates, missing values and nonfinite values rejected')
    p=Path('outputs/v16_20261108T162135Z/v20b/synthetic.json')
    receipt=dict(status='PASS',checks=checks,fad_max_absolute_roundoff=max(errors_fad),new_metric_calls=0,official_values_read=False,wall_s=time.monotonic()-started,
      sources=[dict(path=f,sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest()) for f in ['scripts/v20/s2_lite.py',str(Path(__file__).relative_to(Path.cwd()))]])
    p.write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n'); print(json.dumps(receipt))


if __name__=='__main__':
    with threadpool_limits(limits=2):main()
