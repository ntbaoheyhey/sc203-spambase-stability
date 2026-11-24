"""Synthetic tests of aggregate source bootstrap and missing-support behavior."""
from common import *
import numpy as np
from b1_aggregate_statistics import fad_contrasts,guard_contrasts
from b1_analysis_contract import METHODS,COMPARATORS
from baseline_analysis import frechet
from threadpoolctl import threadpool_limits
import sys


def main():
    name=sys.argv[1]
    assert re.fullmatch('b1-aggregate-controls-v[2-9][0-9]*',name)
    ctx=launch(name,__file__,parameters=dict(scope='synthetic',seed=20261108,
        resamples=1000,embedding_dimension=4,real_audio_scored=False,gate_change=False))
    dest=OUT/name;dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_aggregate_statistics.py'),fad=artifact('scripts/v16/baseline_analysis.py')))
    limits=threadpool_limits(limits=1)
    samples=[dict(sample_id=f'{i}_{v}',source_id=str(i),attributes=['bright']) for i in range(6) for v in range(2)]
    rng=np.random.default_rng(20261108);clean=rng.normal(size=(12,4))
    arrays={b:clean.copy() for b in set(METHODS+COMPARATORS)}
    arrays['sonicmaster']=clean+np.array([.2,0,0,0])
    arrays['B1-C']=clean+np.array([.1,0,0,0])
    f=fad_contrasts(samples,arrays,clean,frechet)
    checks=[]
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def contrast(result,m,b):return next(r for r in result['contrasts'] if r['method']==m and r['comparator']==b)
    a=contrast(f,'B1-0','sonicmaster')
    check('known_translated_distribution_delta',abs(a['point']+.04)<1e-12)
    check('all_draws_preserve_translated_delta',abs(a['ci_low']+.04)<1e-7 and abs(a['ci_high']+.04)<1e-7)
    check('six_source_clusters',a['n_sources']==6 and f['source_draws'].shape==(1000,6))
    check('identity_exact_paired_delta',contrast(f,'B1-0','input')['point']==0 and contrast(f,'B1-0','input')['ci_low']==0)
    check('no_fake_aggregate_pvalue',all(r['inferential_p'] is None for r in f['contrasts']))
    errors={b:{r['sample_id']:{'bright':1. if b=='input' else .1} for r in samples} for b in arrays}
    for b,error in [('B1-0',.11),('B1-C',.12),('vrg_residual_1',.15)]:
        for r in samples:errors[b][r['sample_id']]['bright']=error
    g=guard_contrasts(samples,errors,include_clip=False)
    a=contrast(g,'B1-0','vrg_residual_1')
    check('known_guard_difference',abs(a['point']+.04)<1e-12)
    check('guard_source_draws_match_fad',np.array_equal(g['source_draws'],f['source_draws']))
    check('guard_complete_support_interval',a['complete_resamples']==1000 and abs(a['ci_low']+.04)<1e-12)
    sparse=[dict(r,attributes=r['attributes']+(['dark'] if r['source_id']=='0' else [])) for r in samples]
    sparse_errors={b:{sid:dict(v) for sid,v in values.items()} for b,values in errors.items()}
    for b,table in sparse_errors.items():
        for r in sparse:
            if 'dark' in r['attributes']:table[r['sample_id']]['dark']=1. if b=='input' else .1
    h=guard_contrasts(sparse,sparse_errors,include_clip=False)
    check('missing_attribute_draws_not_dropped',h['draws_missing_original_attribute_support']>0 and all(r['ci_low'] is None for r in h['contrasts']))
    h=guard_contrasts(samples,errors,include_clip=False,frozen_denominators={})
    check('missing_frozen_normalizer_unresolved',all(r['point'] is None and r['ci_low'] is None for r in h['contrasts']))
    missing_id=[dict(r) for r in samples];missing_id[0]['source_id']=None
    try:fad_contrasts(missing_id,arrays,clean,frechet);ok=False
    except ValueError:ok=True
    check('missing_source_identity_rejected',ok)
    for name,e in [('missing_branch',{k:v for k,v in arrays.items() if k!='B1-C'}),
                   ('short_matrix',dict(arrays,**{'B1-C':arrays['B1-C'][:-1]}))]:
        try:fad_contrasts(samples,e,clean,frechet);ok=False
        except ValueError:ok=True
        check(name+'_rejected',ok)
    put(dest/'synthetic_fad_contrasts.json',f['contrasts'])
    put(dest/'synthetic_guard_contrasts.json',g['contrasts'])
    np.save(dest/'source_draws.npy',f['source_draws'])
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
        real_audio_scored=False,real_B1_scores=False,original_gates_unchanged=True)
    put(dest/'result.json',result)
    record(ctx,'v16_'+name.replace('-','_'),[dest/'intent.json',dest/'result.json',
        dest/'synthetic_fad_contrasts.json',dest/'synthetic_guard_contrasts.json',dest/'source_draws.npy'],
        status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
