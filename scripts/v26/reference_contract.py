"""K6 deployable reference selection on first8 and confirmation on second8."""
import math
from pilot_contract import interval

VARIANTS=['input_g1','input_g2','self_g1','self_g2']


def reference_decision(rows,ids):
    assert len(ids)==len(set(ids))==16
    def contrast(arm,subset):
        result={}
        for metric in ['visqol','pq']:
            values=[];missing=[]
            for sid in subset:
                a=rows.get((sid,arm,False,'whole'),{}).get(metric)
                b=rows.get((sid,'zero_g1',False,'whole'),{}).get(metric)
                if a is None or b is None or not math.isfinite(a) or not math.isfinite(b):missing.append(sid)
                else:values.append(a-b)
            result[metric]=dict(**interval(values),missing_sources=missing)
        return result
    selection={a:contrast(a,ids[:8]) for a in VARIANTS}
    confirmation={a:contrast(a,ids[8:]) for a in VARIANTS}
    complete=all(r['n']==8 for stage in [selection,confirmation] for arm in stage.values() for r in arm.values())
    chosen=self_chosen=None;action='INCONCLUSIVE_MISSING_PRIMARY';self_verdict='INCONCLUSIVE'
    if complete:
        key=lambda a:(selection[a]['visqol']['mean'],selection[a]['pq']['mean'],-VARIANTS.index(a))
        chosen=max(VARIANTS,key=key);self_chosen=max(['self_g1','self_g2'],key=key)
        action='KILL' if all(r['mean']<=0 for r in confirmation[chosen].values()) else 'SCALE_SELECTED_REFERENCE_TO_64'
        self_verdict='KILL' if all(r['mean']<=0 for r in confirmation[self_chosen].values()) else 'POSITIVE_PILOT_POINT_ONLY'
    return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_DEPLOYABLE_PILOT',
        item='k6',phase='deployable-pilot',target='whole',baseline='zero_g1',chosen_on_selection=chosen,
        chosen_self_guidance_on_selection=self_chosen,self_ref_verdict=self_verdict,
        selection_sources=ids[:8],confirmation_sources=ids[8:],selection=selection,confirmation=confirmation,
        all16={a:contrast(a,ids) for a in VARIANTS},raw=True,confirmatory_WIN=False,oracle_in_selection=False,
        scale_confirmatory_sources='56 excluding first8 used for selection; all64 descriptive')
