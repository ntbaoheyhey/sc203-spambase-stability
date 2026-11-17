"""K5 fixed first-eight selection, second-eight confirmation, raw whole support."""
from pilot_contract import interval


def schedule_decision(rows, ids):
    assert len(ids)==len(set(ids))==16
    variants=['T10','R10']
    def contrast(arm, subset):
        result={}
        for metric in ['visqol','pq']:
            values=[];missing=[]
            for sid in subset:
                a=rows.get((sid,arm,False,'whole'),{}).get(metric)
                b=rows.get((sid,'U10',False,'whole'),{}).get(metric)
                if a is None or b is None:missing.append(sid)
                else:values.append(a-b)
            result[metric]=dict(**interval(values),missing_sources=missing)
        return result
    selection={a:contrast(a,ids[:8]) for a in variants}
    confirmation={a:contrast(a,ids[8:]) for a in variants}
    complete=all(r['n']==8 for stage in [selection,confirmation] for arm in stage.values() for r in arm.values())
    chosen=None;action='INCONCLUSIVE_MISSING_PRIMARY'
    if complete:
        chosen=max(variants,key=lambda a:(selection[a]['visqol']['mean'],selection[a]['pq']['mean'],-variants.index(a)))
        action='KILL' if all(r['mean']<=0 for r in confirmation[chosen].values()) else 'SCALE_TO_64'
    return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_PILOT',
        item='k5',target='whole',baseline='U10',chosen_on_selection=chosen,
        selection_sources=ids[:8],confirmation_sources=ids[8:],selection=selection,
        confirmation=confirmation,all16={a:contrast(a,ids) for a in variants},
        raw=True,confirmatory_WIN=False,decision_support='common',
        scale_confirmatory_sources='56 excluding first8 used for selection; all64 descriptive')
