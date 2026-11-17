"""Preregistered source-bootstrap pilot gates; numerical execution on Kaggle only."""
from functools import lru_cache

@lru_cache(maxsize=32)
def indices(n):
    import numpy as np
    return np.random.default_rng(20261117).integers(n,size=(10000,n))

def interval(values):
    import numpy as np
    a=np.asarray(values,dtype=np.float64)
    if len(a)<2:return dict(n=len(a),mean=float(a.mean()) if len(a) else None,ci95=None)
    ix=indices(len(a))
    return dict(n=len(a),mean=float(a.mean()),ci95=np.quantile(a[ix].mean(1),[.025,.975]).tolist())


def pilot_decision(rows,ids,spec):
    target='tail' if spec['item']=='k1plus' else 'whole'
    baseline=spec['baseline_arm']
    def contrast(arm,subset):
        report={}
        for metric in ['visqol','pq']:
            values=[];missing=[]
            for sid in subset:
                a=rows.get((sid,arm,False,target),{}).get(metric)
                b=rows.get((sid,baseline,False,target),{}).get(metric)
                if a is None or b is None:missing.append(sid)
                else:values.append(a-b)
            report[metric]=dict(**interval(values),missing_sources=missing)
        return report
    if spec['item']=='k1plus':
        metrics=contrast('S_on',ids)
        complete=all(v['n']==16 for v in metrics.values())
        action='INCONCLUSIVE_MISSING_PRIMARY' if not complete else ('KILL' if all(v['mean']<=0 for v in metrics.values()) else 'SCALE_TO_64')
        return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_PILOT',target=target,metrics=metrics,baseline=baseline,fix='S_on',confirmatory_WIN=False,raw=True)
    selection={arm:contrast(arm,ids[:8]) for arm in ['oracle_g1','oracle_g2']}
    confirmation={arm:contrast(arm,ids[8:]) for arm in ['oracle_g1','oracle_g2']}
    all16={arm:contrast(arm,ids) for arm in ['oracle_g1','oracle_g2']}
    complete=all(v['n']==8 for stage in [selection,confirmation] for arm in stage.values() for v in arm.values())
    chosen=None
    if complete:
        chosen=max(['oracle_g1','oracle_g2'],key=lambda arm:(selection[arm]['visqol']['mean'],selection[arm]['pq']['mean'],arm=='oracle_g1'))
        killed=all(r['visqol']['mean']<.05 and r['pq']['mean']<.10 for r in confirmation.values())
        action='KILL' if killed else 'RUN_INPUT_SELF_REF_PILOT'
    else:action='INCONCLUSIVE_MISSING_PRIMARY'
    return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_ORACLE_PILOT',target=target,baseline=baseline,selection_sources=ids[:8],confirmation_sources=ids[8:],selection=selection,confirmation=confirmation,all16=all16,chosen_oracle_on_selection=chosen,confirmatory_WIN=False,oracle_deployable=False,raw=True)

