# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Paired source-bootstrap aggregate contrasts; no file IO or method selection."""
import numpy as np
from b1_selected_contract import METHODS, COMPARATORS
from target_guard import target_guard


def source_draws(samples):
    if any(r.get('sample_id') is None or r.get('source_id') is None for r in samples):
        raise ValueError('Missing sample or source identity')
    ids=[str(r['sample_id']) for r in samples]
    sources=[str(r['source_id']) for r in samples]
    if not ids or len(ids)!=len(set(ids)) or any(not s for s in ids+sources):
        raise ValueError('Unique sample IDs and nonempty source IDs required')
    units=sorted(set(sources))
    members=[np.flatnonzero(np.array(sources)==s) for s in units]
    if len(units)<2:return units, members, None
    draws=np.random.default_rng(20261108).integers(0,len(units),size=(1000,len(units)))
    return units,members,draws


def interval_record(values, point, n_sources):
    complete=len(values)==1000 and all(v is not None and np.isfinite(v) for v in values)
    if complete:
        lo,hi=np.quantile(values,[.025,.975])
    else:lo=hi=None
    return dict(point=point,ci_low=None if lo is None else float(lo),
        ci_high=None if hi is None else float(hi),bootstrap_resamples=1000,
        complete_resamples=int(sum(bool(v is not None and np.isfinite(v)) for v in values)),
        n_sources=n_sources,seed=20261108,
        status='DESCRIPTIVE_PERCENTILE_INTERVAL' if complete else 'UNRESOLVED_BOOTSTRAP',
        inferential_p=None,simultaneous_interval=False)


def fad_contrasts(samples, embeddings, clean, frechet):
    """Every embedding row follows samples; caller verifies hashes/recipe/gates."""
    units,members,draws=source_draws(samples)
    expected=set(METHODS+COMPARATORS)
    if set(embeddings)!=expected:raise ValueError('Exact registered FAD branch set required')
    clean=np.asarray(clean,dtype=np.float64)
    if clean.ndim!=2 or len(clean)!=len(samples) or clean.shape[1]<2 or not np.isfinite(clean).all():
        raise ValueError('Invalid matched reference embeddings')
    arrays={b:np.asarray(a,dtype=np.float64) for b,a in embeddings.items()}
    if any(a.shape!=clean.shape or not np.isfinite(a).all() for a in arrays.values()):
        raise ValueError('All FAD branches require complete, matching finite embeddings')
    points={b:float(frechet(a,clean)) if len(samples)>=2 else None for b,a in arrays.items()}
    if any(v is not None and not np.isfinite(v) for v in points.values()):
        raise ValueError('Nonfinite point FAD')
    differences={(m,b):[] for m in METHODS for b in COMPARATORS}
    if draws is not None:
        for draw in draws:
            ix=np.concatenate([members[i] for i in draw])
            values={b:float(frechet(a[ix],clean[ix])) for b,a in arrays.items()}
            if not all(np.isfinite(v) for v in values.values()):raise ValueError('Nonfinite bootstrap FAD')
            for m,b in differences:differences[m,b].append(values[m]-values[b])
    results=[]
    for (m,b),values in differences.items():
        point=None if points[m] is None else points[m]-points[b]
        results.append(dict(method=m,comparator=b,metric='fad_clap',
            delta_method_minus_comparator=True,higher_is_better=False,
            **interval_record(values,point,len(units))))
    return dict(contrasts=results,source_ids=units,source_draws=draws,
        point_fad=points,bootstrap_differences=differences,
        limitation='Paired finite-cohort bootstrap; duplicate-source rank bias can remain in differences. No population-bias correction or inferential p-value is claimed.')


def guard_contrasts(samples, errors, *, include_clip, frozen_denominators=None):
    units,members,draws=source_draws(samples)
    expected=set(METHODS+COMPARATORS)
    if set(errors)!=expected:raise ValueError('Exact registered guard branch set required')
    scope='same_cohort_descriptive' if frozen_denominators is None else 'frozen_official_val'
    def evaluate(rows,tables):
        return {branch:target_guard(rows,tables['input'],tables['sonicmaster'],table,
            include_clip=include_clip,frozen_denominators=frozen_denominators,
            denominator_scope=scope) for branch,table in tables.items()}
    points=evaluate(samples,errors)
    present={a for row in samples for a in row['attributes'] if a!='clip' or include_clip}
    differences={(m,b):[] for m in METHODS for b in COMPARATORS}
    incomplete=0
    if draws is not None:
        for draw in draws:
            rows=[];tables={b:{} for b in errors}
            for occurrence,unit in enumerate(draw):
                for index in members[unit]:
                    old=samples[index];sid=str(old['sample_id']);new_id=str(occurrence)+':'+sid
                    rows.append(dict(old,sample_id=new_id))
                    for b,table in errors.items():tables[b][new_id]=table[sid]
            covered={a for row in rows for a in row['attributes'] if a!='clip' or include_clip}
            if covered!=present:
                incomplete+=1
                for values in differences.values():values.append(None)
                continue
            guards=evaluate(rows,tables)
            for m,b in differences:
                a,c=[guards[k]['average_normalized_deterioration'] for k in [m,b]]
                differences[m,b].append(None if a is None or c is None else a-c)
    results=[]
    for (m,b),values in differences.items():
        a,c=[points[k]['average_normalized_deterioration'] for k in [m,b]]
        point=None if a is None or c is None else a-c
        results.append(dict(method=m,comparator=b,metric='target_guard',
            higher_is_better=False,**interval_record(values,point,len(units))))
    return dict(contrasts=results,point_guards=points,source_ids=units,source_draws=draws,
        bootstrap_differences=differences,draws_missing_original_attribute_support=incomplete,
        original_attributes=sorted(present),
        limitation='No interval is emitted if any draw loses original attribute support or normalization. Original-cohort eligibility/guard PASS is reported separately; bootstrap status is not a method verdict.')
