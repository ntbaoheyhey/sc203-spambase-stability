"""Independent synthetic fixtures for source clustering and multiplicity."""
from common import *
import numpy as np
from b1_statistics import paired_summary,holm_adjust


def main():
    ctx=launch('b1-statistical-controls',__file__,parameters=dict(
        split='synthetic',seed=20261108,resamples=1000,new_methods_scored=False))
    dest=OUT/'b1-statistical-controls';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),implementation=artifact('scripts/v16/b1_statistics.py'),
        specification=artifact(DOCS/'B1_STATISTICAL_IMPLEMENTATION.md'),parameters=ctx['parameters']))
    checks=[]
    def check(name,ok):checks.append(dict(name=name,passed=bool(ok)))
    ids=['a','b','c'];sources=['one','two','three'];d=[-1.,1.,3.]
    r=paired_summary(ids,sources,d,[0.]*3,True)
    check('paired_mean',r['delta_method_minus_comparator']==1.)
    check('independent_source_standard_error',np.isclose(r['cluster_se'],np.std(d,ddof=1)/np.sqrt(3)))
    # Repeating all variants within each source must not create more sources,
    # narrower source intervals or a falsely smaller inferential SE.
    duplicated=paired_summary([f'{i}_{j}' for i in ids for j in range(7)],
        np.repeat(sources,7),np.repeat(d,7),np.zeros(21),True)
    check('variant_duplication_keeps_sources',duplicated['n_sources']==3)
    for k in ['ci_low','ci_high','cluster_se','one_sided_p']:
        check('variant_duplication_'+k,np.isclose(r[k],duplicated[k]))
    # Unequal source counts: sample weighting gives 1.5, source means give1.
    unequal=paired_summary(['a','b1','b2','b3'],['one','two','two','two'],[0,2,2,2],[0]*4,True)
    check('unequal_source_counts_keep_sample_estimand',unequal['delta_method_minus_comparator']==1.5)
    low=paired_summary(ids,sources,[-x for x in d],[0.]*3,False)
    check('directional_p_matches',np.isclose(low['one_sided_p'],r['one_sided_p']))
    one=paired_summary(['a','b'],['same','same'],[1,2],[0,0],True)
    check('single_source_noninferential',one['one_sided_p'] is None and one['ci_low'] is None)
    constant=paired_summary(ids,sources,[1]*3,[0]*3,True)
    check('degenerate_not_fake_significance',constant['one_sided_p'] is None and constant['inference']=='DEGENERATE_ZERO_SE')
    h=holm_adjust({'a':.01,'b':.04,'c':.03,'missing':None})
    check('holm_known_calculation',np.isclose(h['a']['adjusted_p'],.04) and np.isclose(h['b']['adjusted_p'],.09) and np.isclose(h['c']['adjusted_p'],.09))
    check('holm_missing_slot_retained',h['missing']['adjusted_p'] is None and all(x['family_size']==4 for x in h.values()))
    check('holm_monotone_rejections',h['a']['reject_at_0p05'] and not h['b']['reject_at_0p05'] and not h['c']['reject_at_0p05'])
    for name,args in [
        ('duplicate_sample_ids',(['a','a'],['x','y'],[1,2],[0,0],True)),
        ('nonfinite_scores',(['a','b'],['x','y'],[1,np.nan],[0,0],True)),
        ('unmatched_lengths',(['a','b'],['x','y'],[1],[0,0],True))]:
        try:paired_summary(*args);ok=False
        except ValueError:ok=True
        check(name+'_rejected',ok)
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
        new_methods_scored=False,gate_changed=False)
    put(dest/'result.json',result)
    record(ctx,'v16_b1_statistical_controls',[dest/'intent.json',dest/'result.json'],status=result['status'],split='synthetic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
