"""Source-resampling planning scenarios for matched fidelity, DFT0 and PQ NI."""
import csv
from pathlib import Path
import numpy as np

METRICS=('pq','mel_ssim','mmsnr')
GRID=['S',*[f'BLEND_{i:02}' for i in range(1,10)],'X']


def endpoints(means):
    # Order: IAD, its DFT0, 11 blend operating points. Refit crossings in each draw.
    iad,dft=means[:,0,:],means[:,1,:]
    curve=means[:,2:,:]
    best=np.full((len(means),2),-np.inf)
    for k in range(10):
        l,r=curve[:,k],curve[:,k+1]
        den=r[:,0]-l[:,0]
        flat=(abs(den)<1e-12)&(abs(iad[:,0]-l[:,0])<1e-12)
        best[flat]=np.maximum(best[flat],np.maximum(l[flat,1:],r[flat,1:]))
        frac=np.divide(iad[:,0]-l[:,0],den,out=np.full(len(den),np.nan),where=abs(den)>=1e-12)
        h=(frac>=0)&(frac<=1)
        best[h]=np.maximum(best[h],l[h,1:]*(1-frac[h,None])+r[h,1:]*frac[h,None])
    return np.column_stack([iad[:,1:]-best,iad[:,1:]-dft[:,1:],iad[:,0]-dft[:,0]])


def cube(spec,arm,control):
    data={(k,a):v for k,a,v in spec['data']}
    members=spec['rows']
    sources=sorted({v['source_id'] for v in members.values()})
    vectors=[]
    for sid in sources:
        keys=[k for k,v in members.items() if v['source_id']==sid and (v['vocal_label']=='vocal' or
              (len(v['types'])==1 and v['types'][0] in ('dark','xband','comp','volume') and not v['hidden_clipping'][0]))]
        arms=[arm,control]+GRID
        if not keys or any(m not in data.get((k,a),{}) for a in arms for k in keys for m in METRICS):continue
        vectors.append([[np.mean([data[k,a][m] for k in keys]) for m in METRICS] for a in arms])
    return np.array(vectors)


def main(spec,out):
    out.mkdir(exist_ok=True)
    records=[]
    all_arms={a for k,a,v in spec['data']}
    for arm in sorted(a for a in all_arms if a.startswith(('IAD_ORACLE_w','IAD_SONIC_w'))):
        ctrl='DFT0_ORACLE' if arm.startswith('IAD_ORACLE') else 'DFT0_SONIC'
        sample=cube(spec,arm,ctrl);nfit=len(sample)
        if nfit<2:
            records.append(dict(arm=arm,control=ctrl,n_fit=nfit,status='NEED_COMMON_CURVE_AND_CONTROL'));continue
        mu=endpoints(sample.mean(axis=0,keepdims=True))[0]
        if not np.isfinite(mu).all():
            records.append(dict(arm=arm,control=ctrl,n_fit=nfit,status='PILOT_TARGET_OUTSIDE_BLEND_SUPPORT'));continue
        p=np.full(nfit,1/nfit)
        for n in (64,90,128,192,256):
            rng=np.random.default_rng(np.random.SeedSequence([20261120,n]))
            def deviations():
                weights=rng.multinomial(n,p,size=10000)/n
                return endpoints(np.einsum('dn,nak->dak',weights,sample,optimize=True))-mu
            null=deviations();sim=deviations();ok=np.isfinite(sim).all(axis=1)
            # An unsupported draw fails. For the upper-tail null count, all undefined
            # draws are counted as at least as extreme, conservatively.
            for effect_mel,effect_snr,true_pq in ((.015,.25,0.),(.03,.5,0.),(.03,.5,-.025),(.045,.75,.025)):
                effects=[effect_mel,effect_snr,effect_mel,effect_snr,true_pq+.05]
                pvals=[]
                for j,effect in enumerate(effects):
                    finite=null[:,j][np.isfinite(null[:,j])]
                    ranks=np.searchsorted(np.sort(finite),sim[:,j]+effect,side='left')
                    pvals.append((10001-ranks)/10001)
                pvals=np.array(pvals).T
                ordered=np.sort(pvals[:,:4],axis=1)
                four=(ordered<=(.0125/np.arange(4,0,-1))).all(axis=1)
                passed=ok&four&(pvals[:,4]<=.0125)
                rate=float(passed.mean());mc=np.sqrt(rate*(1-rate)/10000)
                records.append(dict(arm=arm,control=ctrl,n_fit=nfit,n_planned=n,status='PILOT_SCENARIO',
                    assumed_matched_mel=effect_mel,assumed_matched_snr=effect_snr,
                    assumed_dft_mel=effect_mel,assumed_dft_snr=effect_snr,assumed_pq_minus_dft=true_pq,
                    alpha_event=.0125,draws=10000,unsupported=int((~ok).sum()),
                    probability_four_fidelity_and_support=float((ok&four).mean()),
                    probability_with_pq_NI=rate,mc_standard_error=mc,
                    excluded_from_partial_power='ViSQOL, KL, panel FAD, type-specific safeguards, gate calibration'))
    path=out/'matched_power.csv'
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in records for k in r)));w.writeheader();w.writerows(records)
    print('Matched-PQ planning rows',len(records),flush=True)
