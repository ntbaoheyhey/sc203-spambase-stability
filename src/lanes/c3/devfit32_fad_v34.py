"""Whole-functional paired-variant FAD with the pinned 512-dimensional eigenvalue cutoff."""
import csv
import numpy as np


def centered(gram,weights):
    center=gram@weights
    mean_square=float(center@weights)
    return gram-center[:,None]-center[None,:]+mean_square,mean_square


class PairedFAD:
    """The same covariance functional in the smaller space of observed sample rows."""
    def __init__(self, candidate,clean):
        c=np.asarray(clean,dtype=np.float64)
        x=np.asarray(candidate,dtype=np.float64)
        if x.ndim!=3 or c.shape!=(x.shape[0],x.shape[2]):
            raise ValueError('Expected source × variant × embedding and one clean vector per source')
        self.n,self.variants,self.dim=x.shape
        x=x.reshape(-1,self.dim)
        self.xx=x@x.T;self.yy=c@c.T;self.xy=x@c.T

    def point(self,counts):
        s=np.flatnonzero(counts)
        if not len(s):raise ValueError('Empty source draw')
        ix=(s[:,None]*self.variants+np.arange(self.variants)[None,:]).ravel()
        cx=np.repeat(counts[s],self.variants);cy=counts[s]*self.variants
        n=float(cx.sum());wx=cx/n;wy=cy/n
        gx,mx=centered(self.xx[np.ix_(ix,ix)],wx)
        gy,my=centered(self.yy[np.ix_(s,s)],wy)
        k=self.xy[np.ix_(ix,s)]
        ux=wx@k;uy=k@wy;crossmean=float(wx@uy)
        sx=np.sqrt(cx/(n-1.0));sy=np.sqrt(cy/(n-1.0))
        gram=gx*sx[:,None]*sx[None,:]
        cross=(k-ux[None,:]-uy[:,None]+crossmean)*sx[:,None]*sy[None,:]
        evals,basis=np.linalg.eigh((gram+gram.T)*.5)
        tolerance=np.finfo(np.float64).eps*self.dim*10
        keep=evals>=tolerance*max(float(evals[-1]),1.)
        projected=cross.T@basis[:,keep]
        eigen=np.linalg.eigvalsh(projected@projected.T)
        roots=np.sqrt(eigen[eigen>=tolerance*max(float(eigen[-1]),1.)]).sum()
        trace=np.dot(np.diag(gx),cx)/(n-1)+np.dot(np.diag(gy),cy)/(n-1)
        return max(0.,float(mx+my-2*crossmean+trace-2*roots))


def summarize(vecs,members,out,point):
    from threadpoolctl import threadpool_limits
    sources=sorted({r['source_id'] for r in members.values()})
    ids=[[k for k in sorted(members) if members[k]['source_id']==s] for s in sources]
    assert len(sources)==32 and all(len(ks)==7 for ks in ids)
    arms = sorted({a for _, a in vecs} - {'C'})
    missing = []
    clean = {}
    for sid, keys in zip(sources, ids):
        vectors = [vecs.get((key, 'C')) for key in keys]
        if any(v is None for v in vectors):
            continue
        if not all(np.array_equal(vectors[0], v) for v in vectors):
            raise ValueError('Clean embedding varies within a shared source')
        clean[sid] = vectors[0]
    complete_arms = []
    for arm in arms or ['C']:
        valid = sum(sid in clean and all((key, arm) in vecs for key in keys)
                    for sid, keys in zip(sources, ids))
        if valid < 32:
            missing.append(dict(arm=arm, reference='absolute', n_sources=valid, n_pairs=valid*7,
                                mean=None, lo=None, hi=None, design='paired_variants', draws=0,
                                seed=20261120, status='INSUFFICIENT_COMPLETE_SOURCES'))
        else:
            complete_arms.append(arm)
    c = np.array([clean[s] for s in sources if s in clean])
    plan=np.random.default_rng(20261120).integers(32,size=(10000,32))
    counts=np.array([np.bincount(row,minlength=32) for row in plan])
    values={};points={}
    with threadpool_limits(limits=1):
        for arm in complete_arms:
            v=np.array([[vecs[k,arm] for k in keys] for keys in ids]);assert v.shape==(32,7,512)
            func=PairedFAD(v,c);p=func.point(np.ones(32,dtype=int))
            original=point(v.reshape(-1,512),np.repeat(c,7,axis=0))['value']
            if not np.isclose(p,original,atol=1.e-8,rtol=1.e-7):raise ValueError('Pinned FAD parity failed')
            points[arm]=original
            values[arm]=np.array([func.point(row) for row in counts])
    output=list(missing)
    for a,arr in values.items():
        for ref in ['absolute']+(['S'] if 'S' in values else []):
            v=arr if ref=='absolute' else arr-values[ref];p=points[a] if ref=='absolute' else points[a]-points[ref]
            lo,hi=np.quantile(v,[.025,.975])
            output.append(dict(arm=a,reference=ref,n_sources=32,n_pairs=224,mean=p,lo=lo,hi=hi,
                               design='paired_variants',draws=10000,seed=20261120,status='COMPLETE'))
    if output:
        with (out/'fad32.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=output[0]);w.writeheader();w.writerows(output)
    return output
