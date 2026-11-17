"""K7 proxy clock, primary-window reduction and held-out decision; Kaggle only."""
import math
from pathlib import Path
from pilot_contract import interval
SR=44100
N=3966960
ORIGINAL=3969000
VARIANTS=['E10','L5','L15','N10']
TARGET_CENTERS=(22.5,25.,27.5,37.5,45.,52.5,65.,67.5,77.5)
TARGETS=tuple(f'blend_{i:02d}' for i in range(len(TARGET_CENTERS)))


def eligible(start,stop):
    return all(stop<=a*SR or start>=b*SR for a,b in [(29,31),(59,61)])


def windows(n=N):
    assert Path('/kaggle/input').exists() and n==N
    from k4_contract import windows as native_windows
    regions=[r for r in native_windows(n) if r['region'] not in ['head','tail']]
    regions += [dict(region=name,kind='target',start=round((center-1.5)*SR),stop=round((center+1.5)*SR)) for name,center in zip(TARGETS,TARGET_CENTERS)]
    assert all(eligible(r['start'],r['stop']) for r in regions if r['region'] in TARGETS)
    return [dict(r,mechanism_eligible=eligible(r['start'],r['stop'])) for r in regions]


def whole_segments():
    return [(0,30*SR),(30*SR,60*SR),(60*SR,N)]


def whole_values(wave,clean,lag,limits,evaluator,vis,pq_score):
    """Apply the pinned <=30s CLAP/PQ and <=10s ViSQOL across all 90s."""
    assert Path('/kaggle/input').exists()
    import numpy as np
    from k4_contract import crop
    embeddings=[];pq=[];visqol=[];supports=[]
    for start,stop in whole_segments():
        a,b,support=crop(wave,clean,dict(start=start,stop=stop),lag,limits)
        assert a is not None and len(a)>29*SR
        supports.append(support);embeddings.append(evaluator.clap(a));pq.append(pq_score(a))
        for lo in range(start,stop,10*SR):
            x,y,_=crop(wave,clean,dict(start=lo,stop=min(lo+10*SR,stop)),lag,limits)
            assert x is not None and len(x)>9*SR
            visqol.append(vis(x,y,SR))
    assert len(pq)==3 and len(embeddings)==3 and len(visqol)==9
    embed=np.asarray(embeddings,dtype=np.float64)
    assert embed.shape==(3,512) and np.isfinite(embed).all() and np.isfinite(pq+visqol).all()
    return dict(pq=float(np.mean(pq)),visqol=float(np.mean(visqol)),pq_crops=pq,visqol_crops=visqol,
        whole_segment_support=supports,whole_contract='Three reference-clock 30s segments; nine <=10s ViSQOL crops; mean of three pinned CLAP vectors, no renormalization'),embed.mean(0).tolist()


def add_target_mean(rows,ids,arms):
    """Require every locked window; average within source before resampling."""
    assert Path('/kaggle/input').exists()
    for sid in ids:
        for arm in arms:
            for aligned in [False,True]:
                values={}
                for metric in ['visqol','pq']:
                    x=[rows.get((sid,arm,aligned,reg),{}).get(metric) for reg in TARGETS]
                    values[metric]=sum(x)/len(x) if all(v is not None and math.isfinite(v) for v in x) else None
                key=(sid,arm,aligned,'blend_mean');assert key not in rows
                rows[key]=dict(source_id=sid,arm=arm,aligned=aligned,region='blend_mean',**values)
    return rows


def stitch_decision(rows,ids):
    assert Path('/kaggle/input').exists() and len(ids)==len(set(ids))==16
    def contrast(arm,subset):
        result={}
        for metric in ['visqol','pq']:
            values=[];missing=[]
            for sid in subset:
                a=rows.get((sid,arm,False,'blend_mean'),{}).get(metric)
                b=rows.get((sid,'L10',False,'blend_mean'),{}).get(metric)
                if a is None or b is None or not math.isfinite(a) or not math.isfinite(b):missing.append(sid)
                else:values.append(a-b)
            result[metric]=dict(**interval(values),missing_sources=missing)
        return result
    selection={a:contrast(a,ids[:8]) for a in VARIANTS};confirmation={a:contrast(a,ids[8:]) for a in VARIANTS}
    complete=all(r['n']==8 for stage in [selection,confirmation] for arm in stage.values() for r in arm.values())
    chosen=None;action='INCONCLUSIVE_MISSING_PRIMARY'
    if complete:
        chosen=max(VARIANTS,key=lambda a:(selection[a]['visqol']['mean'],selection[a]['pq']['mean'],-VARIANTS.index(a)))
        action='KILL' if all(r['mean']<=0 for r in confirmation[chosen].values()) else 'SCALE_TO_64'
    return dict(next_action=action,verdict='KILL' if action=='KILL' else 'INCONCLUSIVE_PILOT',item='k7',target='blend_mean',
        baseline='L10',chosen_on_selection=chosen,selection_sources=ids[:8],confirmation_sources=ids[8:],
        selection=selection,confirmation=confirmation,all16={a:contrast(a,ids) for a in VARIANTS},raw=True,
        confirmatory_WIN=False,natural_contiguous_90s=False,scale_confirmatory_sources='56 excluding selection8; all64 descriptive')
