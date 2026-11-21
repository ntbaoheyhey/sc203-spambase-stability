"""Source-resampling planning scenarios for matched fidelity, DFT0 and PQ NI."""
import csv
from pathlib import Path
import numpy as np

from e0_focus_v34 import blend_grid

METRICS=('pq','mel_ssim','mmsnr')


def crossing_fractions(iad, curve):
    """Yield the inclusive interval of solutions on each adjacent segment for every draw."""
    for k in range(curve.shape[1]-1):
        left, right = curve[:,k], curve[:,k+1]
        span = right[:, 0] - left[:, 0]
        flat = (span == 0) & (iad[:, 0] == left[:, 0])
        fraction = np.divide(iad[:, 0] - left[:, 0], span, out=np.full(len(iad), np.nan),
                             where=span != 0)
        fraction[(fraction < 0) | (fraction > 1)] = np.nan
        yield k, np.where(flat,0.,fraction), np.where(flat,1.,fraction)


def matched_fidelity(iad, curve):
    """Return observed fidelity gaps against the strongest crossing for each endpoint."""
    best = np.full(iad[:,1:].shape, -np.inf)
    for k, lower, upper in crossing_fractions(iad,curve):
        inside = np.isfinite(lower)
        left, right = curve[inside,k,1:], curve[inside,k+1,1:]
        lo, hi = lower[inside,None], upper[inside,None]
        best[inside] = np.maximum(best[inside], np.maximum((1-lo)*left+lo*right, (1-hi)*left+hi*right))
    # Missing support stays explicit for a point estimate and every individual draw.
    gaps = iad[:, 1:] - best
    gaps[~np.isfinite(best)] = np.nan
    return gaps


def endpoints(means):
    # Columns are IAD, DFT0, then the ordered blend grid.
    iad, dft = means[:, 0, :], means[:, 1, :]
    return np.column_stack((matched_fidelity(iad, means[:, 2:, :]),
                            iad[:, 1:] - dft[:, 1:], iad[:, 0] - dft[:, 0]))


def cube(spec,arm,control):
    data={(k,a):v for k,a,v in spec['data']}
    members=spec['rows']
    sources=sorted({v['source_id'] for v in members.values()})
    vectors=[]
    arms=[arm,control]+blend_grid(spec)
    for sid in sources:
        keys=[k for k,v in members.items() if v['source_id']==sid and (v['vocal_label']=='vocal' or
              (len(v['types'])==1 and v['types'][0] in ('dark','xband','comp','volume') and not v['hidden_clipping'][0]))]
        if not keys or any(m not in data.get((k,a),{}) for a in arms for k in keys for m in METRICS):continue
        vectors.append([[np.mean([data[k,a][m] for k in keys]) for m in METRICS] for a in arms])
    return np.array(vectors)


def main(spec,out):
    out.mkdir(exist_ok=True)
    records=[]
    all_arms={a for k,a,v in spec['data']}
    practical_prefix = spec.get('e0_candidate_family','IAD_SONIC') + '_w'
    for arm in sorted(a for a in all_arms if a.startswith(('IAD_ORACLE_w',practical_prefix))):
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
    for row in records:
        row['grid_points'] = len(blend_grid(spec))
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in records for k in r)));w.writeheader();w.writerows(records)
    print('Matched-PQ planning rows',len(records),flush=True)
