"""Whole-functional FAD using the pinned feature-space cutoff and paired source draws."""
import csv

import numpy as np


def centered(gram, weights):
    center = gram @ weights
    mean_square = float(center @ weights)
    return gram - center[:, None] - center[None, :] + mean_square, mean_square


class PairedFAD:
    """Compute the same Gaussian distance through Gram matrices over observed rows."""
    def __init__(self, candidate, clean):
        self.groups = [np.asarray(a, dtype=np.float64) for a in candidate]
        self.clean = np.asarray(clean, dtype=np.float64)
        self.n, self.dim = self.clean.shape
        if len(self.groups) != self.n or any(a.ndim != 2 or not len(a) or a.shape[1] != self.dim for a in self.groups):
            raise ValueError('Expected one nonempty variant matrix for every clean source')
        self.sizes = np.array([len(a) for a in self.groups])
        self.row_source = np.repeat(np.arange(self.n), self.sizes)
        x = np.concatenate(self.groups)
        self.xx = x @ x.T
        self.yy = self.clean @ self.clean.T
        self.xy = x @ self.clean.T

    def weights(self, counts):
        counts = np.asarray(counts, dtype=np.float64)
        if counts.shape != (self.n,) or (counts < 0).any() or not counts.sum():
            raise ValueError('Invalid source multiplicities')
        n_drawn = counts.sum()
        source_weights = counts / n_drawn
        variant_weights = (source_weights / self.sizes)[self.row_source]
        # Equal weight per sampled source occurrence. The ddof correction counts
        # each occurrence separately, even when the Gram matrix folds copies together.
        denominator = 1.0 - np.sum(counts / self.sizes) / n_drawn**2
        if denominator <= 0:
            raise ValueError('Sample covariance needs more than one weighted row')
        return source_weights, variant_weights, denominator

    def point(self, counts):
        source_weights, variant_weights, denominator = self.weights(counts)
        s = np.flatnonzero(source_weights)
        ix = np.flatnonzero(variant_weights)
        wx, wy = variant_weights[ix], source_weights[s]
        gx, mx = centered(self.xx[np.ix_(ix, ix)], wx)
        gy, my = centered(self.yy[np.ix_(s, s)], wy)
        k = self.xy[np.ix_(ix, s)]
        ux, uy = wx @ k, k @ wy
        cross_mean = float(wx @ uy)
        sx, sy = np.sqrt(wx/denominator), np.sqrt(wy/denominator)
        gram = gx * sx[:, None] * sx[None, :]
        cross = (k - ux[None, :] - uy[:, None] + cross_mean) * sx[:, None] * sy[None, :]
        evals, basis = np.linalg.eigh((gram + gram.T)*.5)
        tolerance = np.finfo(np.float64).eps * self.dim * 10
        keep = evals >= tolerance * max(float(evals[-1]), 1.)
        projected = cross.T @ basis[:, keep]
        eigen = np.linalg.eigvalsh(projected @ projected.T)
        roots = np.sqrt(eigen[eigen >= tolerance * max(float(eigen[-1]), 1.)]).sum()
        trace = (np.dot(np.diag(gx), wx) + np.dot(np.diag(gy), wy)) / denominator
        return max(0., float(mx + my - 2*cross_mean + trace - 2*roots))

    def dense(self, counts, cutoff_root):
        wy, wx, denominator = self.weights(counts)
        x = np.concatenate(self.groups)
        mx, my = wx @ x, wy @ self.clean
        dx, dy = x-mx, self.clean-my
        a = (dx.T * wx) @ dx / denominator
        b = (dy.T * wy) @ dy / denominator
        root, _ = cutoff_root(a)
        cross, _ = cutoff_root(root @ b @ root)
        return max(0., float((mx-my) @ (mx-my) + np.trace(a+b-2*cross)))


def summarize(vecs, members, out, point):
    from threadpoolctl import threadpool_limits
    from fad_cutoff_diagnostic import cutoff_root
    selected = ('dark', 'xband', 'comp', 'volume')
    focus = {k for k,r in members.items() if r['vocal_label']=='vocal' or
             (len(r['types'])==1 and r['types'][0] in selected and not r['hidden_clipping'][0])}
    output = []
    for scope, keys in [('DEV_FIT32', set(members)), ('FOCUS_union', focus)]:
        sources = sorted({members[k]['source_id'] for k in keys})
        target = 32 if scope=='DEV_FIT32' else 28
        assert len(sources)==target
        ids = [[k for k in sorted(keys) if members[k]['source_id']==s] for s in sources]
        clean = {}
        for sid, group in zip(sources, ids):
            vectors = [vecs.get((key,'C')) for key in group]
            if any(v is None for v in vectors): continue
            if not all(np.array_equal(vectors[0],v) for v in vectors):
                raise ValueError('Clean embedding varies within a source at the same support')
            clean[sid] = vectors[0]
        plan = np.random.default_rng(20261120).integers(target,size=(10000,target))
        counts = np.array([np.bincount(row,minlength=target) for row in plan])
        sampled, points = {}, {}
        arms = sorted({a for k,a in vecs if k in keys}-{'C'})
        with threadpool_limits(limits=1):
            for arm in arms or ['C']:
                valid = [group for sid,group in zip(sources,ids)
                         if sid in clean and all((k,arm) in vecs for k in group)]
                prefix = dict(scope=scope,arm=arm,n_sources=len(valid),n_pairs=sum(map(len,valid)),
                              design='paired_variants_equal_source',seed=20261120)
                if len(valid)<target:
                    output.append(dict(prefix,reference='absolute',mean=None,lo=None,hi=None,
                                       draws=0,status='INSUFFICIENT_COMPLETE_SOURCES'))
                    continue
                groups = [np.array([vecs[k,arm] for k in group]) for group in ids]
                c = np.array([clean[sid] for sid in sources])
                estimator = PairedFAD(groups,c)
                once = np.ones(target,dtype=int)
                original = (point(np.concatenate(groups),np.repeat(c,7,axis=0))['value'] if scope=='DEV_FIT32'
                            else estimator.dense(once,cutoff_root))
                for count,expected in [(once,original),(counts[0],estimator.dense(counts[0],cutoff_root))]:
                    if not np.isclose(estimator.point(count),expected,atol=1e-8,rtol=1e-7):
                        raise ValueError('Weighted FAD differs from the dense pinned formula')
                points[arm] = original
                sampled[arm] = np.array([estimator.point(row) for row in counts])
        for arm, arr in sampled.items():
            for ref in ['absolute']+(['S'] if 'S' in sampled else []):
                values = arr if ref=='absolute' else arr-sampled[ref]
                estimate = points[arm] if ref=='absolute' else points[arm]-points[ref]
                lo,hi = np.quantile(values,[.025,.975])
                output.append(dict(scope=scope,arm=arm,n_sources=target,n_pairs=len(keys),
                                   design='paired_variants_equal_source',seed=20261120,reference=ref,
                                   mean=estimate,lo=lo,hi=hi,draws=10000,status='COMPLETE'))
    with (out/'fad32.csv').open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=output[0]);w.writeheader();w.writerows(output)
    return output
