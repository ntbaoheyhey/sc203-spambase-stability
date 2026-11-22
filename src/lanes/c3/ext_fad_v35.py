"""Distribution-level EXT FAD at measured operating points with paired song/artist resampling."""
import numpy as np
from devfit32_fad_v34 import PairedFAD
from fad_k4_v34 import svd_distance


class WeightedFAD(PairedFAD):
    def __init__(self, candidate, clean, group_sizes):
        super().__init__(candidate, clean)
        self.group_sizes=np.asarray(group_sizes,dtype=np.float64)

    def weights(self, counts):
        src,wave,_=super().weights(counts)
        # Each resampled artist occurrence contributes an equal share to each of
        # its songs, then to each variant. The covariance correction counts the
        # original occurrences separately when one artist is sampled twice.
        denom=1-np.sum(counts/(self.group_sizes*self.sizes))/(counts.sum()**2)
        return src,wave,denom

    def independent(self, counts):
        src,wave,den=self.weights(counts)
        ix=np.flatnonzero(wave);chosen=np.flatnonzero(src)
        return svd_distance(np.concatenate(self.groups),self.clean,(ix,wave[ix],chosen,src[chosen],den))


def fad_table(spec,scores,arms,effects,groups):
    rows=[]
    for group in groups:
        types=effects if group=='pooled' else [group]
        by_sid={}
        for item in spec['rows']:
            if item['effect'] in types:
                by_sid.setdefault(item['source_id'],{})[item['effect']]=item['row_id']
        order=[]
        for sid,items in sorted(by_sid.items()):
            if not all(e in items and all('vector' in scores.get((items[e],arm,'clap'),{}) for arm in ['C',*arms]) for e in types):
                continue
            order.append((sid,[items[e] for e in types]))
        if len(order)<2:continue
        clean=np.array([scores[keys[0],'C','clap']['vector'] for _,keys in order],dtype=np.float64)
        if clean.shape!=(len(order),512):raise ValueError('Unexpected CLAP reference geometry')
        for i,(_,keys) in enumerate(order):
            if not all(np.array_equal(clean[i],scores[k,'C','clap']['vector']) for k in keys):
                raise ValueError('Reference CLAP varies within a song')
        data={a:[np.array([scores[k,a,'clap']['vector'] for k in keys],dtype=np.float64) for _,keys in order] for a in arms}
        song_mean={}
        for weighting in ('song','artist'):
            artist=[spec['catalog'][sid]['credited_artist'] for sid,_ in order]
            cluster=[sid for sid,_ in order] if weighting=='song' else artist
            names=sorted(set(cluster));groups_idx=[np.array([i for i,n in enumerate(cluster) if n==g]) for g in names]
            n=len(names)
            if n<2:continue
            group_sizes=np.array([cluster.count(g) for g in cluster])
            factors={a:WeightedFAD(data[a],clean,group_sizes) for a in arms}
            def song_counts(multiplicities):
                c=np.zeros(len(order))
                for members,m in zip(groups_idx,multiplicities):c[members]=m/len(members)
                return c
            base=song_counts(np.ones(n))
            rng=np.random.default_rng(20261120)
            draws=rng.integers(n,size=(10000,n))
            signatures,inverse=np.unique(np.array([np.bincount(d,minlength=n) for d in draws]),axis=0,return_inverse=True)
            counts=[song_counts(m) for m in signatures]
            values={};points={}
            for a,factor in factors.items():
                point=factor.point(base)
                k4=factor.independent(base)
                if abs(point-k4)>1e-7:raise ValueError('FAD point differs from independent SVD')
                vals=np.array([factor.point(c) for c in counts])[inverse]
                if not np.isfinite(vals).all():raise ValueError('Nonfinite resampled FAD')
                points[a]=point;values[a]=vals
            for a in arms:
                point=points[a];ci=np.quantile(values[a],[.025,.975])
                delta=point-points[arms[0]];lo,hi=np.quantile(values[a]-values[arms[0]],[.025,.975])
                if weighting=='song':song_mean[a]=point
                rows.append(dict(panel=group,weighting=weighting,arm=a,n_songs=len(order),n_artists=len(set(artist)),
                            n_variants=len(order)*len(types),fad_to_clean=point,ci95_low=ci[0],ci95_high=ci[1],
                            reference_arm=arms[0],fad_minus_hc1=delta,paired_delta_ci95_low=lo,paired_delta_ci95_high=hi,
                            artist_minus_song=point-song_mean[a],draws=10000,seed=20261120,
                            comparison='fixed measured blend node',point_verification='thin SVD'))
            print('EXT_FAD',group,weighting,len(order),len(arms),flush=True)
    return rows
