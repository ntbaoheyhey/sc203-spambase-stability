"""Paired source-bootstrap gates; called on Kaggle only."""
import numpy as np

def fad(a,b):
    a=np.asarray(a,dtype=np.float64);b=np.asarray(b,dtype=np.float64)
    ma=a.mean(0);mb=b.mean(0);ac=(a-ma)/np.sqrt(len(a)-1);bc=(b-mb)/np.sqrt(len(b)-1)
    return float(max(0.,(ma-mb)@(ma-mb)+np.sum(ac*ac)+np.sum(bc*bc)-2*np.linalg.svd(ac@bc.T,compute_uv=False).sum()))

def reference_fad(a,b):
    # Exact AST-extracted pinned implementation, not an independent approximation.
    from pinned_fad import frechet_distance
    return frechet_distance(a,b)

def vector(rows,arm,metric):
    if metric=='visqol':return np.array([r['scores'][arm]['visqol']['value'] for r in rows])
    return np.array([r['scores'][arm][metric] for r in rows])

def scalar_contrasts(rows,method,comparator):
    assert len(rows)==24 and len({r['source_id'] for r in rows})==24
    idx=np.random.default_rng(20261115).integers(24,size=(10000,24));tests={}
    for metric in ['pq','visqol','ssim','kl_x1000']:
        a=vector(rows,method,metric);b=vector(rows,comparator,metric)
        assert a.shape==b.shape==(24,) and np.isfinite(a).all() and np.isfinite(b).all()
        d=a-b;boot=d[idx].mean(1)
        tests[metric]=dict(mean=float(d.mean()),mean_method=float(a.mean()),mean_comparator=float(b.mean()),
            ci95=np.quantile(boot,[.025,.975]).tolist(),ci_family=np.quantile(boot,[.05/12,1-.05/12]).tolist())
    return tests

def scalar_ni(tests):
    return tests['pq']['ci95'][0]>=-.1 and tests['visqol']['ci95'][0]>=-.05 and tests['ssim']['ci95'][0]>=-.01 and tests['kl_x1000']['ci95'][1]<=.1

def necessary_gate(rows,method):
    assert len(rows)==24 and len({r['source_id'] for r in rows})==24
    tests=scalar_contrasts(rows,method,'sonicmaster')
    gain=any(tests[k]['ci_family'][0]>0 for k in ['pq','visqol'])
    ni=scalar_ni(tests)
    return dict(verdict='PENDING_FULL_COMPARATORS' if gain and ni else 'KILL',necessary_not_sufficient=True,reason='gain_and_scalar_noninferiority_vs_S' if gain and ni else 'failed_preregistered_necessary_gate_vs_S',contrasts=tests,draws=10000,unit='source',method=method,no_WIN_without_full_frontier_and_FAD=True)

def full_gate(rows,method):
    comparators=['sonicmaster','M1','input','blend0.1','blend0.25','blend0.5','blend0.75']
    tests={c:scalar_contrasts(rows,method,c) for c in comparators}
    clean=np.array([r['clean']['clap'] for r in rows],dtype=np.float64)
    arrays={a:np.array([r['scores'][a]['clap'] for r in rows],dtype=np.float64) for a in [method,*comparators]}
    parity={a:abs(fad(v,clean)-reference_fad(v,clean)) for a,v in arrays.items()}
    assert max(parity.values())<1e-6,'FAD parity on actual cohort failed; no verdict'
    idx=np.random.default_rng(20261116).integers(24,size=(2000,24))
    values={a:fad(v,clean) for a,v in arrays.items()}
    boot={a:np.array([fad(v[ix],clean[ix]) for ix in idx]) for a,v in arrays.items()}
    for c in comparators:
        tests[c]['fad']=dict(mean=values[method]-values[c],mean_method=values[method],mean_comparator=values[c],
            ci95=np.quantile(boot[method]-boot[c],[.025,.975]).tolist())
    endpoints=[k for k in ['pq','visqol'] if all(tests[c][k]['ci_family'][0]>0 for c in comparators)]
    ni=all(scalar_ni(tests[c]) and tests[c]['fad']['ci95'][1]<=.02 for c in comparators)
    return dict(verdict='WIN' if endpoints and ni else 'KILL',method=method,winning_endpoints=endpoints,
        all_noninferiority_pass=ni,contrasts=tests,fad_parity=parity,n_sources=24,scalar_draws=10000,fad_draws=2000,
        family='3methods x 2endpoints Bonferroni; same endpoint all comparators',unit='source',exploratory=True)
