"""Locked first-half selection and held-out pilot gates for K2/K3."""
from pilot_contract import interval


def boundary_decision(rows, ids, item):
    assert len(ids)==len(set(ids))==16 and item in ['k2','k3']
    baseline='hard' if item=='k2' else 'B645'
    variants=['peak','L1','L5'] if item=='k2' else ['Z646','R646']
    target='whole' if item=='k2' else 'last3'
    def contrast(arm, subset):
        result={}
        for metric in ['visqol','pq']:
            values=[];missing=[]
            for sid in subset:
                a=rows.get((sid,arm,False,target),{}).get(metric)
                b=rows.get((sid,baseline,False,target),{}).get(metric)
                if a is None or b is None:missing.append(sid)
                else:values.append(a-b)
            result[metric]=dict(**interval(values),missing_sources=missing)
        return result
    selection={arm:contrast(arm,ids[:8]) for arm in variants}
    confirmation={arm:contrast(arm,ids[8:]) for arm in variants}
    all16={arm:contrast(arm,ids) for arm in variants}
    complete=all(r['n']==8 for stage in [selection,confirmation] for arm in stage.values() for r in arm.values())
    chosen=None;action='INCONCLUSIVE_MISSING_PRIMARY'
    if complete:
        chosen=max(variants,key=lambda a:(selection[a]['visqol']['mean'],selection[a]['pq']['mean'],-variants.index(a)))
        action='KILL' if all(r['mean']<=0 for r in confirmation[chosen].values()) else 'SCALE_TO_64'
    return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_PILOT',
                item=item,target=target,baseline=baseline,chosen_on_selection=chosen,
                selection_sources=ids[:8],confirmation_sources=ids[8:],selection=selection,
                confirmation=confirmation,all16=all16,raw=True,confirmatory_WIN=False,
                decision_support='common' if item=='k2' else 'full',
                scale_confirmatory_sources='56 excluding first8 used for selection; all64 descriptive')
