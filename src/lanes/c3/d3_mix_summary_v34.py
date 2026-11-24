"""Join D3's existing fast scores with the missing whole-mix measurements."""
import csv
import json
from collections import defaultdict

import numpy as np


def summarize(spec, rows_path, out):
    values=spec['previous']
    with rows_path.open() as stream:
        for line in stream:
            r=json.loads(line)
            assert r['plan_id']==spec['plan_id']
            if r['component'] in ('pq','visqol'):
                v=values[r['row_id']][r['arm']]
                assert r['component'] not in v
                v[r['component']]=float(r['values'][r['component']])
    keys=defaultdict(list)
    for k,r in spec['membership'].items():
        keys[r['source_id']].append(k)
    target = len(keys)
    assert target >= 2 and all(len(group)==7 for group in keys.values())
    source_rows, summary=[],[]
    for arm in ('SEP_SM','SEP_SM_V'):
        for metric in spec.get('mix_metrics', ('pq','visqol','mel_ssim','mmsnr','lsd','kl')):
            diffs=[]
            for sid,group in sorted(keys.items()):
                complete=[k for k in group if metric in values[k][arm] and metric in values[k]['S']]
                x=np.array([values[k][arm][metric]-values[k]['S'][metric] for k in sorted(complete)])
                assert np.isfinite(x).all()
                value=float(x.mean()) if len(x)==len(group) else None
                source_rows.append(dict(source_id=sid,arm=arm,reference='S',metric=metric,
                                        n_pairs=len(x),target_pairs=len(group),delta=value))
                if value is not None:
                    diffs.append(value)
            n=len(diffs)
            lo,hi=None,None
            if n==target:
                draw=np.random.default_rng(20261120).integers(n,size=(10000,n))
                lo,hi=np.percentile(np.asarray(diffs)[draw].mean(axis=1),[2.5,97.5])
            summary.append(dict(arm=arm,reference='S',metric=metric,n_sources=n,target_sources=target,
                                n_pairs=7*n,target_pairs=len(spec['membership']),delta=float(np.mean(diffs)) if n else None,
                                lo=lo,hi=hi,draws=10000 if n==target else 0,seed=20261120))
    for name,table in [('d3_mix_sources.csv',source_rows),('d3_mix_paired.csv',summary)]:
        with (out/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=table[0])
            writer.writeheader()
            writer.writerows(table)
