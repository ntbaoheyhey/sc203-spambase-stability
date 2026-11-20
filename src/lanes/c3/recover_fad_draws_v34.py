"""Summarize the saved n=4 FAD bootstrap without computing new embeddings or draws."""
import base64
import csv
import hashlib
import io
from pathlib import Path
import numpy as np


def main(spec,out):
    blob=base64.b64decode(spec['draws'])
    assert hashlib.sha256(blob).hexdigest()==spec['sha256']
    out.mkdir(exist_ok=True)
    rows=[]
    with np.load(io.BytesIO(blob),allow_pickle=False) as data:
        indices=data['source_draw_indices']
        assert indices.shape==(10000,4)
        full=np.all(np.sort(indices,axis=1)==np.arange(4),axis=1)
        assert full.any()
        def summary(key,arm,val,ref):
            assert np.isfinite(val).all() and val.shape==(10000,)
            assert np.allclose(val[full],val[full][0],rtol=1e-8,atol=1e-10)
            lo,hi=np.quantile(val,[.025,.975])
            rows.append(dict(design=key,arm=arm,reference=ref,n_sources=4,n_pairs=28,
                             point=val[full][0],lo=lo,hi=hi,draws=len(indices),seed=20261120))
        for key in sorted(data.files):
            if key in ('source_draw_indices','anchor_before_repeat_delta'): continue
            design,arm=next((key[:-len(a)-1],a) for a in ('Cv_FLOAT','S','X') if key.endswith('_'+a))
            values=data[key]
            summary(design,arm,values,'absolute')
            summary(design,arm,values-data[design+'_S'],'S')
        for i,component in enumerate(('anchor','anchor_repeat','anchor_repeat_minus_initial')):
            summary('anchor_repeat',component,data['anchor_before_repeat_delta'][:,i],'absolute')
    with (out/'fad_e2_reference.csv').open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('Recovered saved FAD functional',len(rows),flush=True)
