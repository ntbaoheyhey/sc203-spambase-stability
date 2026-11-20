"""Whole-functional FAD using the pinned feature-space cutoff and paired source draws."""
import csv
import hashlib

import numpy as np

BOOTSTRAP_DRAWS = 10000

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


def summarize(vecs, members, out, point, expected_practical=()):
    from threadpoolctl import threadpool_limits
    from fad_cutoff_diagnostic import cutoff_root
    from e0_focus_v34 import population
    from e3_comparisons_v34 import practical_references
    _, vocal, focus = population(members)
    output = []
    for scope, keys, target in [('DEV_FIT32', set(members), 32), ('FOCUS_union', focus, 28),
                                ('vocal_panel', vocal, 17)]:
        sources = sorted({members[k]['source_id'] for k in keys})
        assert len(sources)==target
        ids = [[k for k in sorted(keys) if members[k]['source_id']==s] for s in sources]
        clean = {}
        for sid, group in zip(sources, ids):
            vectors = [vecs.get((key,'C')) for key in group]
            if any(v is None for v in vectors): continue
            if not all(np.array_equal(vectors[0],v) for v in vectors):
                raise ValueError('Clean embedding varies within a source at the same support')
            clean[sid] = vectors[0]
        plan = np.random.default_rng(20261120).integers(target,size=(BOOTSTRAP_DRAWS,target))
        counts = np.array([np.bincount(row,minlength=target) for row in plan])
        sampled, points, support, identical = {}, {}, {}, {}
        arms = sorted(({a for k,a in vecs if k in keys} | set(expected_practical))-{'C'}) or ['C']
        size = {sid:len(group) for sid,group in zip(sources,ids)}
        with threadpool_limits(limits=1):
            for arm in arms:
                support[arm] = {sid for sid,group in zip(sources,ids)
                                if sid in clean and all((k,arm) in vecs for k in group)}
                if len(support[arm])<target:
                    continue
                groups = [np.asarray([vecs[k,arm] for k in group],dtype=np.float64) for group in ids]
                # Within one panel, row order, weights, clean vectors and draws are identical for every arm.
                matrix = np.concatenate(groups)
                digest = hashlib.sha256(matrix.tobytes()).digest()
                if digest in identical:
                    previous = identical[digest]
                    points[arm], sampled[arm] = points[previous], sampled[previous]
                    continue
                c = np.array([clean[sid] for sid in sources])
                estimator = PairedFAD(groups,c)
                once = np.ones(target,dtype=int)
                original = (point(matrix,np.repeat(c,7,axis=0))['value'] if scope in ('DEV_FIT32','vocal_panel')
                            else estimator.dense(once,cutoff_root))
                for count,expected in [(once,original),(counts[0],estimator.dense(counts[0],cutoff_root))]:
                    if not np.isclose(estimator.point(count),expected,atol=1e-8,rtol=1e-7):
                        raise ValueError('Weighted FAD differs from the dense pinned formula')
                points[arm] = original
                sampled[arm] = np.array([estimator.point(row) for row in counts])
                identical[digest] = arm
        for arm in arms:
            practical = arm.startswith('IAD') and not arm.startswith('IAD_ORACLE')
            references = practical_references(arm) if practical else (['S'] if 'S' in support else [])
            for ref in ['absolute', *references]:
                common = support[arm] if ref=='absolute' else support[arm] & support.get(ref,set())
                prefix = dict(scope=scope,arm=arm,reference=ref,n_sources=len(common),target_sources=target,
                              n_pairs=sum(size[s] for s in common),target_pairs=len(keys),
                              design='paired_variants_equal_source',seed=20261120)
                if len(common)<target:
                    output.append(dict(prefix,mean=None,lo=None,hi=None,draws=0,status='INSUFFICIENT_COMPLETE_SOURCES'))
                    continue
                values = sampled[arm] if ref=='absolute' else sampled[arm]-sampled[ref]
                estimate = points[arm] if ref=='absolute' else points[arm]-points[ref]
                lo,hi = np.quantile(values,[.025,.975])
                output.append(dict(prefix,mean=estimate,lo=lo,hi=hi,draws=len(values),status='COMPLETE'))
    with (out/'fad32.csv').open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=output[0]);w.writeheader();w.writerows(output)
    return output
