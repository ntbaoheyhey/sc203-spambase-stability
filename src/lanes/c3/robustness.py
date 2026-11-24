"""Post-hoc influence and design-power sensitivity; execution only on Kaggle."""
import json
from pathlib import Path


def run_robustness(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    import scipy
    from scipy.stats import nct,t
    from scipy.optimize import brentq
    assert np.__version__=='2.1.3'
    results=[]
    for entry in payload['vectors']:
        ids=entry['source_ids'];a,b,d=paired_values(entry['candidate'],entry['baseline'],ids)
        assert len(ids)==64
        base=paired_summary(a,b,ids,20263240)
        old=entry['previous_influence']
        assert matches_point(base['mean'],old['mean'])
        inf=influence(d,ids)
        assert matches_point(inf['source_sd'],old['source_sd'])
        loo=[]
        for index,sid in enumerate(ids):
            kept=np.delete(d,index)
            ci=mean_interval(kept,source_plan(63,20263241))
            assert matches_point(ci['mean'],old['leave_one_out'][index]['mean'])
            loo.append(dict(deleted_source=sid,**ci,positive_lower=ci['lower']>0))
        order=np.argsort(-d,kind='stable')
        deletion=[]
        for count in [1,2,4,8]:
            removed=order[:count];kept=np.delete(d,removed)
            ci=mean_interval(kept,source_plan(len(kept),20263242))
            deletion.append(dict(deleted_sources=[ids[int(i)] for i in removed],
                count=count,**ci,positive_lower=ci['lower']>0,
                interpretation='Outcome-selected adverse-deletion stress test; interval is descriptive, not valid post-selection inference'))
        results.append(dict(study=entry['study'],contrast=entry['contrast'],mode=entry['mode'],metric=entry['metric'],
            original=base,paired_dz=inf['paired_dz'],source_sd=inf['source_sd'],
            leave_one_out=loo,loo_all_means_positive=all(r['mean']>0 for r in loo),
            loo_all_lower_positive=all(r['positive_lower'] for r in loo),
            loo_mean_range=[min(r['mean'] for r in loo),max(r['mean'] for r in loo)],
            loo_lower_range=[min(r['lower'] for r in loo),max(r['lower'] for r in loo)],
            worst_case_deletion=deletion))
    power=[]
    for alpha,label in [(0.025,'one-sided threshold corresponding to pointwise two-sided95%'),
                         (0.05/12,'one-sided threshold corresponding to H4 six-contrast adjusted two-sided intervals')]:
        critical=float(t.ppf(1-alpha,15))
        curve=[]
        for effect in [0.,.2,.5,.8,1.]:
            curve.append(dict(standardized_excess=effect,power=float(nct.sf(critical,15,effect*4))))
        minimum=float(brentq(lambda effect:nct.sf(critical,15,effect*4)-.8,0.,5.))
        power.append(dict(n=16,alpha=alpha,label=label,curve=curve,standardized_excess_for_80pct=minimum))
    result=dict(status='COMPLETE_C3_POSTHOC_ROBUSTNESS',compute_location='Kaggle',post_hoc=True,
        vectors=results,design_power=power,identity_audit=payload['identity_audit'],
        clustered_bootstrap='NOT_RUN: no duplicate clean-byte groups; artist/album membership unavailable, independence remains unproved',
        full_composite_win_robustness=False,perceptual_noise_floor_established=False,
        seeds=dict(full=20263240,leave_one_out=20263241,adverse_deletion=20263242),draws=10000,
        versions=dict(numpy=np.__version__,scipy=scipy.__version__),
        limitations=['Pointwise post-hoc intervals are descriptive and do not replace frozen verdicts',
                    'Deletion stress tests do not validate the entire five-gate WIN',
                    'Power is an iid Gaussian paired-t design sensitivity, not observed power or exact power of bootstrap OR/NI/composite gates',
                    'No artist/checkpoint independence or human metric-noise calibration is established'])
    out=Path('c3-robustness');out.mkdir(exist_ok=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],vectors=len(results))),flush=True)
