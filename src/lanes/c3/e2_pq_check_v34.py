"""Independent E2 K4 reconstruction from raw scores on all four sources."""
import csv
from pathlib import Path
import numpy as np


def main(spec,out):
    out.mkdir(exist_ok=True)
    grid=['S',*[f'BLEND_{i:02}' for i in range(1,10)],'X']
    candidates=['C_ORACLE_ROUNDTRIP',*[f'IAD_ORACLE_w{i:04}' for i in (250,500,750,1000)]]
    s={(k,a):v for k,a,v in spec['data']}
    m=spec['rows']
    source_ids=sorted({m[k]['source_id'] for k,a in s if a=='DFT0_ORACLE'})
    assert len(source_ids)==4
    raw=[]
    for sid in source_ids:
        keys=[k for k in m if m[k]['source_id']==sid]
        assert len(keys)==7
        raw.append([[np.mean([s[k,a][j] for k in keys]) for j in ('pq','mel_ssim','mmsnr')] for a in grid+candidates])
    x=np.array(raw);assert np.isfinite(x).all()
    plan=np.random.default_rng(20261120).integers(4,size=(10000,4))
    points=np.concatenate((x.mean(axis=0,keepdims=True),x[plan].mean(axis=1)))
    results=[]
    for arm_index,arm in enumerate(candidates,len(grid)):
        target=points[:,arm_index,:];curve=points[:,:len(grid),:]
        gaps=np.full((len(points),len(grid)-1,2),np.nan)
        flat=np.zeros(len(points),dtype=bool)
        for side in range(len(grid)-1):
            left,right=curve[:,side,:],curve[:,side+1,:]
            delta=right[:,0]-left[:,0]
            at_flat=(np.abs(delta)<1e-12)&(np.abs(target[:,0]-left[:,0])<1e-12)
            flat|=at_flat
            gaps[at_flat,side,:]=target[at_flat,1:]-np.maximum(left[at_flat,1:],right[at_flat,1:])
            frac=np.divide(target[:,0]-left[:,0],delta,out=np.full(len(delta),np.nan),where=np.abs(delta)>=1e-12)
            valid=(frac>=0)&(frac<=1)
            value=(1-frac[:,None])*left[:,1:]+frac[:,None]*right[:,1:]
            gaps[valid,side,:]=target[valid,1:]-value[valid]
        eligible=np.isfinite(gaps[:,:,0]).sum(axis=1)
        valid=eligible>0
        for j,metric in enumerate(('mel_ssim','mmsnr')):
            # When multiple branches cross, the higher-fidelity baseline for this metric is conservative.
            est=np.where(np.isfinite(gaps[:,:,j]),gaps[:,:,j],np.inf).min(axis=1)
            vals=est[1:][valid[1:]]
            cond=np.quantile(vals,[.025,.975]) if len(vals) else [None,None]
            undef=int((~valid[1:]).sum())
            results.append(dict(arm=arm,metric=metric,population='E2_all_4_sources_28_pairs',
                n_sources=len(x),pq_target=target[0,0],point=est[0] if valid[0] else None,
                point_status='IDENTIFIED' if valid[0] else 'OUTSIDE_SUPPORT',draws=10000,seed=20261120,
                no_intersection_draws=int((eligible[1:]==0).sum()),flat_target_draws=int(flat[1:].sum()),
                multiple_segment_draws=int((eligible[1:]>1).sum()),undefined_draws=undef,
                ci95_lo=cond[0] if undef==0 and valid[0] else None,ci95_hi=cond[1] if undef==0 and valid[0] else None,
                conditional_lo=cond[0],conditional_hi=cond[1]))
    with (out/'e2_matched_pq_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0]);writer.writeheader();writer.writerows(results)
    print('K4 E2',len(results),flush=True)
