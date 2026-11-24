"""Locked reproduction decisions and source bootstrap, independent of observed results."""
import numpy as np
from scipy.linalg import sqrtm
from sonic_panel.metrics import frechet_distance


def match_cell(observed, paper, decimals):
    return abs(float(observed)-float(paper)) <= .2*abs(float(paper)) + .5*10**(-decimals)


def same_direction(x, y):
    def sign(v):return 0 if abs(v)<=1e-12 else (1 if v>0 else -1)
    return sign(x)==sign(y)


def decide_table(cells, deviation=True):
    if not cells or any(c.get('missing',False) for c in cells):
        return {'raw_level':'chưa đủ dữ liệu để phán bảng','level':'chưa đủ dữ liệu để phán bảng','recognized':False}
    numeric=all(match_cell(c[role],c['paper_'+role],c['decimals']) for c in cells for role in ['baseline','input'])
    qualitative=all(same_direction(c['baseline']-c['input'],c['paper_baseline']-c['paper_input']) for c in cells)
    raw='khớp' if numeric else ('khớp định tính' if qualitative else 'không khớp')
    level='khớp định tính' if raw=='khớp' and deviation else raw
    return {'raw_level':raw,'level':level,'recognized':True,
            'cells_within_tolerance':sum(match_cell(c[role],c['paper_'+role],c['decimals']) for c in cells for role in ['baseline','input']),
            'cells_total':2*len(cells),'directions_match':sum(same_direction(c['baseline']-c['input'],c['paper_baseline']-c['paper_input']) for c in cells),
            'directions_total':len(cells),'protocol_deviation':deviation}


def frechet_scipy(embeddings, references):
    """Independent sqrtm evaluation in the retained PSD subspace; same two cutoffs."""
    x,y=np.asarray(embeddings,dtype=np.float64),np.asarray(references,dtype=np.float64)
    delta=x.mean(0)-y.mean(0);c1=np.cov(x,rowvar=False,ddof=1);c2=np.cov(y,rowvar=False,ddof=1)
    vals,vecs=np.linalg.eigh((c1+c1.T)/2)
    tol=np.finfo(np.float64).eps*x.shape[1]*max(float(vals.max()),1.)*10
    keep=vals>=tol
    root=(vecs[:,keep]*np.sqrt(vals[keep]))@vecs[:,keep].T
    cross=root@c2@root;cross=(cross+cross.T)/2
    vals,vecs=np.linalg.eigh(cross);tol=np.finfo(np.float64).eps*x.shape[1]*max(float(vals.max()),1.)*10
    q=vecs[:,vals>=tol]
    if q.shape[1]:
        value=sqrtm(q.T@cross@q)
        assert np.max(np.abs(np.imag(value)))<1e-7
        tr=float(np.real(np.trace(value)))
    else:tr=0.
    distance=float(delta@delta+np.trace(c1)+np.trace(c2)-2*tr)
    if distance < -1e-7:raise ValueError('Negative independent FAD')
    return max(0.,distance)


def weighted_frechet(x,y,counts):
    """Exact multinomial source bootstrap, collapsing repeated rows with their weights."""
    x,y=np.asarray(x,dtype=np.float64),np.asarray(y,dtype=np.float64)
    counts=np.asarray(counts,dtype=np.float64);n=counts.sum()
    valid=counts>0;counts=counts[valid];x=x[valid];y=y[valid]
    mx=counts@x/n;my=counts@y/n
    a=(x-mx)*np.sqrt(counts/(n-1))[:,None]
    b=(y-my)*np.sqrt(counts/(n-1))[:,None]
    gram=a@a.T;vals,vecs=np.linalg.eigh((gram+gram.T)/2)
    tol=np.finfo(np.float64).eps*x.shape[1]*max(float(vals.max()),1.)*10
    cross=vecs[:,vals>=tol].T@(a@b.T)
    singular=np.linalg.svd(cross,compute_uv=False)
    tol2=np.finfo(np.float64).eps*x.shape[1]*max(float(np.max(singular**2,initial=0)),1.)*10
    value=float((mx-my)@(mx-my)+np.sum(a*a)+np.sum(b*b)-2*singular[singular**2>=tol2].sum())
    if value < -1e-7:raise ValueError('Negative weighted FAD')
    return max(0.,value)


def bootstrap_scalar(values, seed=9203, resamples=10000):
    x=np.asarray(values,dtype=np.float64)
    if not len(x) or not np.isfinite(x).all():raise ValueError('Missing/nonfinite bootstrap values')
    idx=np.random.default_rng(seed).integers(len(x),size=(resamples,len(x)))
    b=x[idx].mean(axis=1)
    return {'mean':float(x.mean()),'ci95':np.percentile(b,[2.5,97.5]).tolist(),'n_sources':len(x),'resamples':resamples,'seed':seed},b
