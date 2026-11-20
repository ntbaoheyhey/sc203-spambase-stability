"""Post-clean-room diagnosis of the observed C1 numerical eigenvalue cutoff.

Not independent evidence of statistical validity. No C1 analysis is imported.
The independent SVD and third covariance calculations remain separately pinned.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits


def cutoff_root(matrix):
    eigen,basis=np.linalg.eigh((matrix+matrix.T)*0.5)
    cutoff=np.finfo(np.float64).eps*len(eigen)*max(float(eigen[-1]),1.0)*10
    assert eigen[0]>=-max(cutoff,1e-12)
    discarded=eigen[(eigen>0)&(eigen<cutoff)]
    retained=np.where(eigen<cutoff,0,eigen)
    return (basis*np.sqrt(retained))@basis.T,dict(cutoff=float(cutoff),
        discarded_positive=discarded.tolist(),retained_rank=int(np.count_nonzero(retained)))


def point(x,y):
    a=np.cov(x,rowvar=False,ddof=1);b=np.cov(y,rowvar=False,ddof=1)
    root,d1=cutoff_root(a);cross,d2=cutoff_root(root@b@root)
    diff=x.mean(axis=0)-y.mean(axis=0)
    return dict(value=max(0.0,float(np.dot(diff,diff)+np.trace(a+b-2*cross))),
                covariance_diagnostic=d1,cross_diagnostic=d2)


def run_diagnostic(payload):
    assert Path.cwd().parts[:3]==('/', 'kaggle', 'working'),'Kaggle only'
    assert np.__version__=='2.1.3'
    arrays={}
    for a,item in payload['arrays'].items():
        raw=gzip.decompress(base64.b85decode(item['gzip_b85']))
        assert hashlib.sha256(raw).hexdigest()==item['sha256']
        assert item['shape']==[64,512] and item['dtype']=='<f8'
        arrays[a]=np.frombuffer(raw,dtype='<f8').reshape(item['shape'])
    with threadpool_limits(limits=2):
        points={a:point(v,arrays['C']) for a,v in arrays.items() if a!='C'}
        reversed_points={a:point(arrays['C'],v) for a,v in arrays.items() if a!='C'}
    comparisons=[]
    for name,(a,b) in payload['contrasts'].items():
        delta=points[a]['value']-points[b]['value'];target=payload['expected'][name]['mean']
        comparisons.append(dict(contrast=name,cutoff_delta=delta,c1_delta=target,
            cutoff_matches_c1=bool(abs(delta-target)<=1e-9*max(abs(delta),abs(target))),
            absolute_delta_from_c1=abs(delta-target),
            reversed_orientation_delta=reversed_points[a]['value']-reversed_points[b]['value']))
    out=dict(status='COMPLETE_C3_FAD_CUTOFF_DIAGNOSIS',study=payload['study'],mode=payload['mode'],
        points=points,reversed_points=reversed_points,comparisons=comparisons,
        observed_c1_source_sha256='1254703c13b182adb00cce42bba755181cb0d40c93f146b050abbd9f2524e1be',
        source_payload_sha256=payload['source_payload_sha256'],compute_location='Kaggle',
        independent_statistical_evidence=False,c1_verdict_changed=False)
    dest=Path('c3-fad-cutoff');dest.mkdir(exist_ok=True)
    (dest/'result.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'status':out['status'],'mode':out['mode']}),flush=True)
