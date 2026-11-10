"""Independent stored-score statistics. No audio, model, network, or selection IO."""
import math
import numpy as np
import pandas as pd
from scipy.linalg import eigh, eigvalsh
from scipy.stats import t as student_t

SEED, REPS = 20261108, 1000
ATTRS = ('clarity','boom','airy','bright','dark','mud','warm','vocal','mic','xband',
         'comp','punch','small','big','mix','real','volume','stereo','clip')
SCALARS = ('ssim','pq','kl_x1000','mr_stft','lsd')
METRICS = SCALARS + ATTRS + ('fad_clap',)
GROUPS = ('All','Single','Double','Triple') + tuple('attribute:'+a for a in ATTRS)
COMPARATORS = ('sonicmaster','input','blend_0p5','vrg_residual_1')
FIXED = ('B1-0','B1-C')
BRANCHES = ('input','vae','sonicmaster','blend_0p5','blend_alpha_0p1',
            'vrg_residual_0p25','vrg_residual_1') + FIXED


def draws(source_ids):
    units, inverse = np.unique(np.asarray(source_ids, dtype=str), return_inverse=True)
    sampled = np.random.default_rng(SEED).integers(len(units), size=(REPS,len(units)))
    return units, inverse, sampled


def bootstrap(source_ids, values):
    grouped = pd.DataFrame({'source_id':np.asarray(source_ids,dtype=str),
                            'value':np.asarray(values,dtype=float)}).groupby('source_id').value.agg(['sum','count'])
    assert len(grouped) and np.isfinite(values).all()
    sums, counts = grouped['sum'].to_numpy(), grouped['count'].to_numpy()
    indices = np.random.default_rng(SEED).integers(len(grouped), size=(REPS,len(grouped)))
    boot = sums[indices].sum(1)/counts[indices].sum(1)
    lo, hi = np.quantile(boot,[.025,.975])
    return dict(mean=float(sums.sum()/counts.sum()),ci_low=float(lo),ci_high=float(hi),
                n_samples=int(counts.sum()),n_sources=len(grouped))


def paired(source_ids, a, b, metric):
    a,b = np.asarray(a,dtype=float),np.asarray(b,dtype=float)
    assert a.ndim == 1 and a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    result = dict(n_samples=len(a),n_sources=len(set(map(str,source_ids))),
        mean_method=float(a.mean()) if len(a) else None,
        mean_comparator=float(b.mean()) if len(b) else None,
        delta_method_minus_comparator=float((a-b).mean()) if len(a) else None,
        ci_low=None,ci_high=None,cluster_se=None,one_sided_p=None,
        bootstrap_resamples=REPS,seed=SEED,higher_is_better=metric in ('ssim','pq'))
    if result['n_sources'] < 2: return result
    units, inverse, sampled = draws(source_ids)
    counts = np.bincount(inverse).astype(float)
    totals = np.bincount(inverse,weights=a-b)
    delta = result['delta_method_minus_comparator']
    lo,hi = np.quantile(totals[sampled].sum(1)/counts[sampled].sum(1),[.025,.975])
    se = float(np.sqrt(len(units)/(len(units)-1)*np.sum((totals-counts*delta)**2))/counts.sum())
    result.update(ci_low=float(lo),ci_high=float(hi),cluster_se=se)
    if se > 0:
        result['one_sided_p'] = float(student_t.sf((1 if metric in ('ssim','pq') else -1)*delta/se,len(units)-1))
    return result


def holm(pvalues):
    p = np.array([1. if v is None else v for v in pvalues],dtype=float)
    assert np.isfinite(p).all() and ((p>=0)&(p<=1)).all()
    order = np.argsort(p,kind='stable'); adjusted = np.empty(len(p))
    adjusted[order] = np.minimum(1.,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    return [dict(raw_p=v,adjusted_p=None if v is None else float(adjusted[i]),
        family_size=len(p),nonestimable_slot_reserved=v is None,
        reject_at_0p05=bool(v is not None and adjusted[i]<=.05)) for i,v in enumerate(pvalues)]


def interval(values, point):
    finite = [v for v in values if v is not None and np.isfinite(v)]
    complete = len(finite)==REPS
    lo,hi = np.quantile(finite,[.025,.975]) if complete else (None,None)
    return dict(point=point,ci_low=None if lo is None else float(lo),
        ci_high=None if hi is None else float(hi),complete_resamples=len(finite),
        status='DESCRIPTIVE_PERCENTILE_INTERVAL' if complete else 'UNRESOLVED_BOOTSTRAP',
        bootstrap_resamples=REPS,seed=SEED,inferential_p=None)


class FAD:
    """Exact covariance algebra in the complete clean span, no rank truncation.

    Full-space mean and variance remain intact. Only the covariance sandwich
    is projected into a QR basis spanning every reference vector.
    """
    def __init__(self, source_ids, arrays):
        self.units,self.inverse,self.sampled = draws(source_ids)
        self.counts = np.bincount(self.inverse).astype(float)
        clean = np.asarray(arrays['clean'],dtype=float)
        q,_ = np.linalg.qr(np.unique(clean,axis=0).T,mode='reduced')
        self.stats = {}
        for branch,value in arrays.items():
            a = np.asarray(value,dtype=float); assert a.shape==clean.shape and np.isfinite(a).all()
            projected = a@q
            sums=np.zeros((len(self.units),a.shape[1])); np.add.at(sums,self.inverse,a)
            psums=np.zeros((len(self.units),q.shape[1])); np.add.at(psums,self.inverse,projected)
            squares=np.bincount(self.inverse,weights=np.square(a).sum(1))
            outer=np.stack([projected[self.inverse==i].T@projected[self.inverse==i] for i in range(len(self.units))])
            self.stats[branch]=(sums,psums,squares,outer.reshape(len(self.units),-1),q.shape[1])

    def moment(self,branch,weights):
        sums,psums,squares,outer,dim=self.stats[branch]; n=float(weights@self.counts)
        mean=weights@sums/n; pmean=weights@psums/n
        trace=(float(weights@squares)-n*float(mean@mean))/(n-1)
        covariance=((weights@outer).reshape(dim,dim)-n*np.outer(pmean,pmean))/(n-1)
        return mean,trace,(covariance+covariance.T)/2

    def values(self,weights,branches):
        mean,trace,cov=self.moment('clean',weights)
        vals,vecs=eigh(cov,check_finite=False)
        root=(vecs*np.sqrt(np.maximum(vals,0)))@vecs.T
        result={}
        for branch in branches:
            ma,ta,ca=self.moment(branch,weights)
            mid=root@ca@root
            tr=float(np.sqrt(np.maximum(eigvalsh((mid+mid.T)/2,check_finite=False),0)).sum())
            result[branch]=float(np.square(ma-mean).sum()+ta+trace-2*tr)
        assert all(np.isfinite(v) for v in result.values())
        return result


def guard(rows, arrays, branches, denominators=None):
    units,inverse,sampled=draws([r['source_id'] for r in rows])
    present=[a for a in ATTRS if any(a in r['attributes'] for r in rows)]
    counts=np.zeros((len(units),len(present)))
    sums={b:np.zeros_like(counts) for b in branches}
    for j,attr in enumerate(present):
        mask=np.array([attr in r['attributes'] for r in rows])
        counts[:,j]=np.bincount(inverse[mask],minlength=len(units))
        for b in branches:sums[b][:,j]=np.bincount(inverse[mask],weights=arrays[b,attr][mask],minlength=len(units))
    def calculate(weights):
        count=weights@counts
        if not (count>0).all():return None,None,None
        means={b:(weights@s)/count for b,s in sums.items()}
        den=means['input'] if denominators is None else np.array([denominators.get(a,np.nan) for a in present])
        valid=np.isfinite(den)&(den>1e-6)
        normalized={b:np.where(valid,np.maximum(0,means[b]-means['sonicmaster'])/np.where(valid,den,1),np.nan) for b in branches}
        return means,den,normalized
    means,den,normalized=calculate(np.ones(len(units)))
    points={}
    for b in branches:
        records=[]
        for attr in ATTRS:
            r=dict(attribute=attr,n=0,sources=0,included=True,eligible=False,normalized_deterioration=None,denominator=None)
            if attr in present:
                j=present.index(attr); n=int(counts[:,j].sum()); ns=int((counts[:,j]>0).sum())
                r.update(n=n,sources=ns,eligible=n>=10 and ns>=5,
                    normalized_deterioration=float(normalized[b][j]) if np.isfinite(normalized[b][j]) else None,
                    denominator=float(den[j]) if np.isfinite(den[j]) else None,
                    input_mean_error=float(means['input'][j]),baseline_mean_error=float(means['sonicmaster'][j]),
                    candidate_mean_error=float(means[b][j]))
            records.append(r)
        average=float(normalized[b].mean()) if np.isfinite(normalized[b]).all() else None
        points[b]=dict(average=average,attributes=records,
            denominator_scope='same_cohort_descriptive' if denominators is None else 'frozen_official_val')
    boots={b:[] for b in branches}
    if len(units)>1:
        for sample in sampled:
            _,_,normalized=calculate(np.bincount(sample,minlength=len(units)))
            for b in branches:boots[b].append(float(normalized[b].mean()) if normalized is not None and np.isfinite(normalized[b]).all() else None)
    return points,boots


def condition(value):
    return 'NA' if value is None else 'PASS' if value else 'FAIL'


def criteria(method, contrasts, means, guards, complete=True):
    def c(metric,comparator='sonicmaster'):return contrasts[metric,method,comparator]
    def known(v):return v is not None and np.isfinite(v)
    s,p=c('ssim'),c('pq'); km,ks=means['kl_x1000',method],means['kl_x1000','sonicmaster']
    checks=[s['ci_low']>0 if known(s['ci_low']) else None,
        p['delta_method_minus_comparator']>=-.10 if known(p['delta_method_minus_comparator']) else None,
        km<=1.05*ks if known(km) and known(ks) else None]
    fidelity=[]
    for metric in ('ssim','mr_stft','lsd'):
        bounds=[c(metric,b)['ci_low' if metric=='ssim' else 'ci_high'] for b in ('input','blend_0p5')]
        fidelity.append(all(v>0 if metric=='ssim' else v<0 for v in bounds) if all(known(v) for v in bounds) else None)
    checks += [True if any(v is True for v in fidelity) else None if None in fidelity else False,complete]
    g=guards.get(method)
    checks.append(None if g is None or g['average'] is None else
        g['average']<=.02 and all(r['normalized_deterioration']<=.05 for r in g['attributes'] if r['eligible']))
    ds=c('ssim','vrg_residual_1')['delta_method_minus_comparator']
    a,b=(guards.get(x,{}).get('average') for x in (method,'vrg_residual_1'))
    dg=a-b if known(a) and known(b) else None
    checks.append(ds>=0 and dg<=0 and (ds>0 or dg<0) if known(ds) and known(dg) else None)
    states={str(i+1):condition(v) for i,v in enumerate(checks)}
    return dict(criteria=states,status='FAIL' if 'FAIL' in states.values() else 'NA' if 'NA' in states.values() else 'PASS',
        fidelity_common_metric={m:condition(v) for m,v in zip(('ssim','mr_stft','lsd'),fidelity)},
        residual_ssim_delta=ds,residual_guard_delta=dg)


def select(rows,group):
    return np.array([group=='All' or r['group']==group or
        (group.startswith('attribute:') and group[10:] in r['attributes']) for r in rows])


def validate(rows, scores, embeddings, branches):
    ids=[r['sample_id'] for r in rows]; assert len(ids)==len(set(ids)) and len(ids)>0
    assert all(str(r.get('source_id','')) and r.get('source_id') is not None and r['sample_id'] for r in rows)
    assert all(r['group'] in GROUPS[1:4] and len(r['attributes'])==len(set(r['attributes']))
        and set(r['attributes'])<=set(ATTRS) and r['attributes'] for r in rows)
    frame=pd.DataFrame(scores); assert not frame.duplicated(['sample_id','branch','metric']).any()
    expected={(r['sample_id'],b,m) for r in rows for b in branches for m in SCALARS+tuple(r['attributes'])}
    table=frame.set_index(['sample_id','branch','metric']).value.to_dict()
    assert set(table)==expected and all(np.isfinite(v) and not isinstance(v,bool) for v in table.values())
    arrays={(b,m):np.array([table.get((sid,b,m),np.nan) for sid in ids]) for b in branches for m in SCALARS+ATTRS}
    emb={(r['sample_id'],r['branch']):r['embedding'] for r in embeddings}
    assert len(emb)==len(embeddings) and set(emb)=={(sid,b) for sid in ids for b in branches+('clean',)}
    vectors={b:np.array([emb[sid,b] for sid in ids],dtype=float) for b in branches+('clean',)}
    assert all(a.ndim==2 and len(a)==len(rows) and np.isfinite(a).all() for a in vectors.values())
    return arrays,vectors


def analyze_group(rows,arrays,vectors,methods,branches,*,group,denominators=None,fad_bootstrap=True,checkpoint=lambda:None):
    means,contrasts={},[]; sources=[r['source_id'] for r in rows]
    for metric in SCALARS+ATTRS:
        mask=np.array([True if metric in SCALARS else metric in r['attributes'] for r in rows],dtype=bool)
        source=np.asarray(sources)[mask]
        for branch in branches:means[metric,branch]=float(arrays[branch,metric][mask].mean()) if mask.any() else None
        for method in methods:
            for comparator in COMPARATORS:
                contrasts.append(dict(group=group,metric=metric,method=method,comparator=comparator,
                    **paired(source,arrays[method,metric][mask],arrays[comparator,metric][mask],metric)))
    guards,guard_boot=guard(rows,arrays,branches,denominators) if rows else ({},{})
    guard_deltas=[]
    for m in methods:
        for b in COMPARATORS:
            a,c=(guards.get(k,{}).get('average') for k in (m,b))
            values=[x-y if x is not None and y is not None else None for x,y in zip(guard_boot.get(m,[]),guard_boot.get(b,[]))]
            guard_deltas.append(dict(method=m,comparator=b,**interval(values,None if a is None or c is None else a-c)))
    fad_points={b:None for b in branches}; fad_boot={b:[] for b in set(methods+COMPARATORS)}
    if len(rows)>=2:
        estimator=FAD(sources,vectors); fad_points=estimator.values(np.ones(len(estimator.units)),branches)
        if fad_bootstrap and len(estimator.units)>1:
            for i,draw in enumerate(estimator.sampled):
                if i%25==0:checkpoint()
                value=estimator.values(np.bincount(draw,minlength=len(estimator.units)),tuple(fad_boot))
                for b,v in value.items():fad_boot[b].append(v)
    for b,v in fad_points.items():means['fad_clap',b]=v
    for m in methods:
        for b in COMPARATORS:
            point=fad_points[m]-fad_points[b] if fad_points[m] is not None else None
            ci=interval([a-c for a,c in zip(fad_boot[m],fad_boot[b])],point)
            contrasts.append(dict(group=group,metric='fad_clap',method=m,comparator=b,
                n_samples=len(rows),n_sources=len(set(sources)),delta_method_minus_comparator=point,
                one_sided_p=None,**ci))
    indexed={(r['metric'],r['method'],r['comparator']):r for r in contrasts}
    verdicts={m:criteria(m,indexed,means,guards) for m in methods}
    return dict(group=group,samples=len(rows),sources=len(set(sources)),
        means=[dict(metric=k[0],branch=k[1],mean=v) for k,v in means.items()],
        contrasts=contrasts,guards=guards,guard_contrasts=guard_deltas,verdicts=verdicts,
        fad_bootstrap=fad_bootstrap,metric_calls=0)


def assemble(groups,methods):
    assert [r['group'] for r in groups]==list(GROUPS)
    contrasts=[c for g in groups for c in g['contrasts']]
    assert len(contrasts)==23*25*len(methods)*4
    for c,h in zip(contrasts,holm([r['one_sided_p'] for r in contrasts])):c['holm']=h
    return dict(groups=groups,family_size=len(contrasts),seed=SEED,resamples=REPS,
        scientific_label='CONFIRMATORY_FIXED_AMENDED_PROTOCOL' if methods==FIXED else 'EXPLORATORY',
        verdicts=groups[0]['verdicts'],metric_calls=0,selection=False,
        limitation='Locked percentile CIs are not simultaneous intervals; all Holm slots retained. FAD and guard intervals are descriptive; no invented inferential p-values.')


def add_oracle(arrays,vectors):
    order=('input','sonicmaster','B1-0','B1-C')
    winners=np.argmax(np.stack([arrays[b,'ssim'] for b in order]),axis=0)
    for m in SCALARS+ATTRS:
        arrays['oracle_upper_bound',m]=np.stack([arrays[b,m] for b in order])[winners,np.arange(len(winners))]
    vectors['oracle_upper_bound']=np.stack([vectors[b] for b in order])[winners,np.arange(len(winners))]
    return dict(branch_order=order,counts={b:int((winners==i).sum()) for i,b in enumerate(order)},label='upper bound, not a method')
