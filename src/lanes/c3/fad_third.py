"""Third minimal FAD point calculation: covariance eigenspaces, no C1 imports.

Scientific arithmetic executes only on Kaggle. This diagnostic preserves the
locked comparison tolerance and does not replace the reference gate estimator.
"""
import base64
import gzip
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits


def covariance_distance(x, y):
    # Full feature covariance, projected onto its algebraic sample support.
    cx=np.cov(x, rowvar=False, ddof=1)
    cy=np.cov(y, rowvar=False, ddof=1)
    values, vectors=np.linalg.eigh(cx)
    rank_bound=len(x)-1
    retained=values[-rank_bound:]
    discarded=values[:-rank_bound]
    roundoff_bound=128*np.finfo(np.float64).eps*values[-1]
    assert np.max(np.abs(discarded))<=roundoff_bound
    assert retained[0]>roundoff_bound, 'Unexpected extra rank deficiency'
    root=vectors[:,-rank_bound:]*np.sqrt(retained)
    middle=root.T@cy@root
    ev=np.linalg.eigvalsh((middle+middle.T)/2)
    assert ev[0]>0, 'Unexpected covariance overlap rank deficiency'
    cross=float(np.sqrt(ev).sum())
    delta=x.mean(axis=0)-y.mean(axis=0)
    value=float(np.dot(delta,delta)+np.trace(cx)+np.trace(cy)-2*cross)
    return dict(value=value,rank=rank_bound,discarded_eigen_max_abs=float(np.max(np.abs(discarded))),
                machine_roundoff_bound=float(roundoff_bound),min_retained_eigen=float(retained[0]),
                min_cross_eigen=float(ev[0]),trace_cross=cross)


def close(a,b):
    return bool(abs(a-b)<=1e-9*max(abs(a),abs(b)))


def run_third(payload):
    assert Path.cwd().parts[:3]==('/', 'kaggle', 'working'), 'Kaggle only'
    assert np.__version__=='2.1.3'
    data={}
    for arm,item in payload['arrays'].items():
        raw=gzip.decompress(base64.b85decode(item['gzip_b85']))
        assert hashlib.sha256(raw).hexdigest()==item['sha256']
        assert item['dtype']=='<f8' and item['shape']==[64,512]
        data[arm]=np.frombuffer(raw,dtype='<f8').reshape(item['shape'])
    with threadpool_limits(limits=2):
        points={a:covariance_distance(data['C'],v) for a,v in data.items() if a!='C'}
    comparisons=[]
    for name,(a,b) in payload['contrasts'].items():
        delta=points[a]['value']-points[b]['value']
        prior=next(x for x in payload['c3_result']['comparisons'] if x['contrast']==name)
        target=payload['expected'][name]['mean']
        comparisons.append(dict(contrast=name,third_mean=delta,c3_svd_mean=prior['mean'],c1_mean=target,
            third_matches_c3=close(delta,prior['mean']),third_matches_c1=close(delta,target),
            absolute_delta_from_c3=abs(delta-prior['mean']),absolute_delta_from_c1=abs(delta-target),
            c1_relative_tolerance=1e-9*max(abs(delta),abs(target)),c3_ci_status=prior['ci_status'],
            c3_ci95=prior['ci95'],c1_ci95=prior['expected_ci95'],c3_ni_upper_pass=prior['ni_upper_pass']))
    out=dict(status='COMPLETE_C3_THIRD_FAD_POINT',study=payload['study'],mode=payload['mode'],
        method='Full covariance eigendecomposition, sample-support projection, symmetric cross eigenvalues',
        points=points,comparisons=comparisons,source_ids=payload['source_ids'],
        source_payload_sha256=payload['source_payload_sha256'],c3_result_sha256=payload['c3_result_sha256'],
        numpy=np.__version__,python=platform.python_version(),compute_location='Kaggle',
        changed_statistical_tolerance=False,c1_verdict_changed=False)
    dest=Path('c3-fad-third');dest.mkdir(exist_ok=True)
    (dest/'result.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'status':out['status'],'mode':out['mode']}),flush=True)
