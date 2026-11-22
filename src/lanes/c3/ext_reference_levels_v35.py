"""Absolute C/Cv cells for the C1-163 table from the already verified C1-161 outputs."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


def read_table(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def mounted(root,ref,file):
    slug=ref.split('/')[1]
    hits=[p for p in root.rglob('ext_codec/'+file) if slug in p.parts]
    if len(hits)!=1:raise ValueError('Missing or ambiguous C1-161 table '+file)
    return hits[0]


def main(spec,out):
    root=Path.cwd().parent/'input'
    if root.parent.name!='kaggle' or not root.is_dir():raise ValueError('Original score analysis runs on Kaggle')
    out.mkdir(exist_ok=True)
    raw=read_table(mounted(root,spec['gpu'],'distances.csv'))
    verified=read_table(mounted(root,spec['k4'],'distances_k4.csv'))
    old=read_table(mounted(root,spec['k4'],'effects_k4.csv'))
    def index(rows):
        table={(r['source_id'],r['model']):r for r in rows}
        if len(rows)!=len(table) or len(table)!=120:raise ValueError('Original roster mismatch')
        return table
    left,right=index(raw),index(verified)
    if set(left)!=set(right) or any(r['match']!='True' for r in right.values()):raise ValueError('K4 missing')
    known={(r['model'],r['weighting']):r for r in old}
    result=[]
    metrics=('d_clean_original','d_codec_original','delta_after_minus_before','d_codec_clean')
    for model in spec['models']:
        keys=sorted(k for k in right if k[1]==model and right[k]['eligible']=='True')
        for field in metrics:
            use=[k for k in keys if right[k][field]!='']
            if not use:raise ValueError('No valid values on the paired population')
            weighted={}
            for weighting in ('song','artist'):
                independent=defaultdict(list);gpu=defaultdict(list)
                for key in use:
                    r,g=right[key],left[key]
                    if g['eligible']!=r['eligible'] or g['credited_artist']!=r['credited_artist']:
                        raise ValueError('Reference eligibility differs')
                    unit=key[0] if weighting=='song' else r['credited_artist']
                    independent[unit].append(float(r[field]))
                    gpu[unit].append(float(g[field]))
                units=sorted(independent);n=len(units)
                a=np.array([math.fsum(independent[u])/len(independent[u]) for u in units])
                b=np.array([np.mean(gpu[u]) for u in units])
                ix=np.random.default_rng(20261120).integers(n,size=(10000,n))
                draws=a[ix].mean(axis=1)
                counts=np.zeros((len(ix),n),dtype=int)
                np.add.at(counts,(np.arange(len(ix))[:,None],ix),1)
                second=counts@b/n
                mean=float(np.mean(a));lo,hi=np.percentile(draws,[2.5,97.5])
                if not np.allclose(draws,second,atol=2e-12,rtol=0):raise ValueError('GPU and K4 resamples differ')
                if field=='delta_after_minus_before':
                    prev=known[model,weighting]
                    if not np.allclose([mean,lo,hi],[float(prev[k]) for k in ('mean_delta','ci95_low','ci95_high')],atol=2e-12,rtol=0):
                        raise ValueError('Published C1-161 contrast changed')
                weighted[weighting]=mean
                result.append(dict(model=model,metric=field,weighting=weighting,n_registered=40,n_active=len(keys),
                           n_paired_songs=len(use),n_paired_artists=len({right[k]['credited_artist'] for k in use}),
                           estimate=mean,ci95_low=lo,ci95_high=hi,artist_minus_song=mean-weighted['song'],
                           n_undefined_on_paired=len(keys)-len(use),draws=10000,seed=20261120,k4=True))
    with (out/'reference_levels.csv').open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=result[0]);w.writeheader();w.writerows(result)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE',design_commit=spec['design'],source_design=spec['source_design'],
            n_rows=len(result),n_original_rows=len(right),refs=[spec['gpu'],spec['k4']],gpu_hours=0),indent=2)+'\n')
