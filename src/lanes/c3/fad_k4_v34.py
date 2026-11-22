"""Independently reconstruct the paper FAD contrasts from original CLAP vectors using thin SVD."""
import csv
import hashlib
import inspect
import json
from itertools import chain
from pathlib import Path

import numpy as np
from scipy.linalg import svd, svdvals


STRENGTHS = (0,250,500,750,1000)
IAD = [f'IAD_SONIC_w{w:04d}' for w in STRENGTHS]
ARMS = ['S', *IAD]
DRAWS = 10000
SEED = 20261120


def mounted(root, ref, path):
    slug = ref.split('/')[1]
    match, = (p for p in root.rglob(path) if slug in p.parts)
    return match


def original_vectors(root, spec):
    members = spec['rows']
    vectors = {}
    def add(key,arm,value,sid):
        assert key in members and members[key]['source_id']==sid and (key,arm) not in vectors
        array = np.asarray(value,dtype=np.float64)
        assert array.shape==(512,) and np.isfinite(array).all()
        vectors[key,arm] = array
    scores = mounted(root,spec['batch'],'batch_v34/scores.jsonl')
    status = json.loads((scores.parent/'result.json').read_text())
    assert status['status']=='COMPLETE' and status['split_lock']==spec['lock']
    count = 0
    with scores.open() as f:
        for line in f:
            row = json.loads(line)
            assert row['component']=='clap' and row['plan_id']==status['plan_id']
            count += 1
            if row['arm'] in ['C',*ARMS]:
                add(row['row_id'],row['arm'],row['values']['clap'],row['source_id'])
    assert count==status['requested']==status['complete']
    ref = json.loads(mounted(root,spec['e2_reference'],'c3-v33-devfit-scores/result.json').read_text())
    clean = json.loads(mounted(root,spec['e2_clean'],'c3-v33-clean-clap/result.json').read_text())
    assert all(r['status']=='COMPLETE' and r['split_lock_sha256']==spec['lock'] for r in (ref,clean))
    clean_by_source = {r['source_id']:r for r in clean['rows']}
    for row in ref['rows']:
        if row['arm']!='S':
            continue
        key,sid = row['row_id'],row['source_id']
        anchor = clean_by_source[sid]
        assert anchor['score_support']==row['score_support']==[0,1320960]
        assert anchor['clap_recipe']==row['clap_recipe']
        assert anchor['clean_pin']['sha256']==row['audio_pins']['C']['sha256']
        add(key,'S',row['clap_embedding'],sid)
        add(key,'C',anchor['embedding'],sid)
    assert len(vectors)==len(members)*(len(ARMS)+1)
    return vectors


def sample_rows(draw, groups):
    """Count source copies only after calculating the ddof term on individual row occurrences."""
    n = len(draw)
    occurrences = np.concatenate([np.full(len(groups[i]),1/(n*len(groups[i]))) for i in draw])
    denominator = 1 - occurrences @ occurrences
    unique, multiplicity = np.unique(draw,return_counts=True)
    source_weights = multiplicity.astype(np.float64)/n
    idx = np.concatenate([groups[i] for i in unique])
    weights = np.concatenate([np.full(len(groups[i]),w/len(groups[i])) for i,w in zip(unique,source_weights)])
    return idx,weights,unique,source_weights,denominator


def svd_distance(candidate, clean, sample):
    idx,wx,chosen,wy,den = sample
    x,y = candidate[idx],clean[chosen]
    mx,my = wx@x,wy@y
    a = (x-mx)*np.sqrt(wx[:,None]/den)
    b = (y-my)*np.sqrt(wy[:,None]/den)
    # A.T @ A is the candidate covariance. In its right singular basis, B @ sqrt(Cx)
    # has the same nonzero singular values as (B @ V) * s. Use C1's two spectral cutoffs.
    _,s,vh = svd(a,full_matrices=False,check_finite=False)
    eps = 10*np.finfo(np.float64).eps*x.shape[1]
    keep = s*s >= eps*max(1.,float(s[0]**2))
    cross = svdvals((b@vh[keep].T)*s[keep],check_finite=False) if np.any(keep) else np.empty(0)
    if len(cross):
        cross = cross[cross*cross >= eps*max(1.,float(cross[0]**2))]
    means = mx-my
    value = means@means + np.einsum('ij,ij->',a,a) + np.einsum('ij,ij->',b,b) - 2*cross.sum()
    return max(0.,float(value))


def paired_fad_values(groups, vectors, arms, draws):
    """Rebuild each arm's FAD from raw features on the panel and the same paired source draws."""
    from threadpoolctl import threadpool_limits
    offsets = np.cumsum([0, *map(len, groups)])
    indices = [np.arange(lo, hi) for lo, hi in zip(offsets, offsets[1:])]
    clean = np.asarray([vectors[group[0], 'C'] for group in groups], dtype=np.float64)
    if any(not np.array_equal(vectors[key, 'C'], clean[i]) for i, group in enumerate(groups) for key in group):
        raise ValueError('Clean embedding varies across variants of one source')
    ordered = [key for group in groups for key in group]
    matrices = {arm: np.asarray([vectors[key, arm] for key in ordered], dtype=np.float64) for arm in arms}
    values = {arm: np.empty(len(draws)+1) for arm in matrices}
    with threadpool_limits(limits=1):
        for i, draw in enumerate(chain([np.arange(len(groups))], draws)):
            weights = sample_rows(draw, indices)
            for arm, matrix in matrices.items():
                values[arm][i] = svd_distance(matrix, clean, weights)
            if i and i % 2000 == 0:
                print('Paired FAD K4', len(groups), 'sources,', i, 'draws', flush=True)
    if not all(np.isfinite(series).all() for series in values.values()):
        raise ValueError('Nonfinite FAD from original embeddings')
    return values


def main(spec,out):
    from threadpoolctl import threadpool_limits
    out.mkdir(exist_ok=True)
    root=Path.cwd().parent/'input'
    vectors=original_vectors(root,spec)
    members=spec['rows']
    vocal={k for k,r in members.items() if r['vocal_label']=='vocal'}
    selected={'dark','xband','comp','volume'}
    focus=vocal|{k for k,r in members.items() if len(r['types'])==1 and r['types'][0] in selected and not r['hidden_clipping'][0]}
    scopes=[('DEV_FIT32',set(members),32,224),('FOCUS_union',focus,28,140),('vocal_panel',vocal,17,119)]
    saved={}
    # A resume can only read this independent K4, never an exploratory draw archive.
    identity=[inspect.getsource(f) for f in (original_vectors,sample_rows,svd_distance,main)]
    identity.extend([spec['batch'],spec['e2_reference'],spec['e2_clean'],spec['rows'],DRAWS,SEED,ARMS])
    recipe=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    if spec.get('resume'):
        prior=mounted(root,spec['resume'],'fad_k4/k4_draws.npz')
        with np.load(prior,allow_pickle=False) as archive:
            assert str(archive['recipe'])==recipe and str(archive['lock'])==spec['lock']
            saved={k:archive[k] for k in archive.files if k not in ('recipe','lock')}
    rows=[]
    with threadpool_limits(limits=1):
        for scope,keys,n,pairs in scopes:
            ids=sorted({members[k]['source_id'] for k in keys})
            keys_by_source=[sorted(k for k in keys if members[k]['source_id']==sid) for sid in ids]
            assert len(ids)==n and len(keys)==pairs
            ordered=[k for group in keys_by_source for k in group]
            offsets=np.cumsum([0,*map(len,keys_by_source)])
            groups=[np.arange(left,right) for left,right in zip(offsets[:-1],offsets[1:])]
            clean=np.asarray([vectors[group[0],'C'] for group in keys_by_source])
            assert all(np.array_equal(vectors[k,'C'],clean[i]) for i,g in enumerate(keys_by_source) for k in g)
            random=np.random.Generator(np.random.PCG64(SEED))
            draws=random.integers(n,size=(DRAWS,n))
            plans=[sample_rows(np.arange(n),groups),*(sample_rows(draw,groups) for draw in draws)]
            for arm in ARMS:
                key=scope+'_'+arm
                if key not in saved:
                    x=np.asarray([vectors[k,arm] for k in ordered])
                    saved[key]=np.asarray([svd_distance(x,clean,plan) for plan in plans])
                    tmp=out/'k4.tmp'
                    with tmp.open('wb') as stream:
                        np.savez_compressed(stream,recipe=recipe,lock=spec['lock'],**saved)
                    tmp.replace(out/'k4_draws.npz')
                assert saved[key].shape==(DRAWS+1,) and np.isfinite(saved[key]).all()
                print('K4 FAD',scope,arm,DRAWS,'draws',flush=True)
            for arm in IAD:
                for reference in ['S']+([IAD[0]] if arm!=IAD[0] else []):
                    delta=saved[scope+'_'+arm]-saved[scope+'_'+reference]
                    lo,hi=np.percentile(delta[1:],[2.5,97.5])
                    rows.append(dict(scope=scope,arm=arm,reference=reference,n_sources=n,n_pairs=pairs,
                                     coverage='FULL',mean=float(delta[0]),lo=float(lo),hi=float(hi),
                                     draws=DRAWS,seed=SEED,undefined_draws=0))
    # Compare published exploratory scalars only after all 27 independent estimates are fixed.
    with mounted(root,spec['exploration'],'devfit32/fad32.csv').open() as f:
        published={(r['scope'],r['arm'],r['reference']):r for r in csv.DictReader(f)}
    for row in rows:
        row['status']='INDEPENDENT_ESTIMATE'
        row['max_abs_difference']=None
        if row['reference']=='S':
            ref=published[row['scope'],row['arm'],'S']
            error=max(abs(float(ref[k])-row[k]) for k in ('mean','lo','hi'))
            coverage=ref['status']=='COMPLETE' and int(ref['n_sources'])==row['n_sources'] and int(ref['n_pairs'])==row['n_pairs']
            row.update(max_abs_difference=error,status='MATCH' if coverage and error<=1e-8 else 'REVIEW')
    with (out/'fad_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
