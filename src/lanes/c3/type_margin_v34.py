"""Four preregistered FOCUS non-inferiority margins from original fast scores."""
import csv
from collections import defaultdict
import numpy as np


def main(spec,out):
    out.mkdir(exist_ok=True)
    m=spec['rows'];scores={(k,a):v for k,a,v in spec['data']}
    expected={'dark':('abs_error_after',8),'xband':('cosine_abs_error_after',8),
              'comp':('abs_error_after',5),'volume':('abs_error_after',17)}
    rows=[]
    for label,(suffix,n_target) in expected.items():
        metric='attr.'+label+'.'+suffix;per_source=defaultdict(list);eligible=set()
        for key,r in m.items():
            if r['types'] != [label] or r['hidden_clipping'][0]:continue
            eligible.add(r['source_id'])
            x=scores.get((key,'X'),{}).get(metric);s=scores.get((key,'S'),{}).get(metric)
            if x is not None and s is not None:per_source[r['source_id']].append(x-s)
        values=np.array([np.mean(per_source[s]) for s in sorted(per_source)])
        n=len(values);assert len(eligible)==n_target and n>=2
        draw=np.random.default_rng(20261120).integers(n,size=(10000,n))
        lo,hi=np.quantile(values[draw].mean(axis=1),[.025,.975])
        rows.append(dict(type=label,metric=metric,n_sources=n,n_eligible=n_target,
            n_pairs=sum(map(len,per_source.values())),mean=float(values.mean()),lo=lo,hi=hi,
            paired_sd=float(values.std(ddof=1)),ni_margin=.10*max(0.,lo),draws=10000,seed=20261120))
    with (out/'focus_type_margins.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    print('FOCUS margins',len(rows),flush=True)
