"""Recompute the reported E0 design bound from the frozen arm's original variant scores."""
import math
from collections import defaultdict

import numpy as np
from scipy.stats import binomtest
from threadpoolctl import threadpool_limits

from e0_focus_v34 import write
from frozen_operating_k4_v35 import check_fields
from iad_s_k4_v34 import match_one
from scalar_k4_v34 import DRAWS, METRICS, SEED, locked_focus


SIZES = (64,90,128,192,256)


def source_observations(members, raw, arm, grid, limits):
    _,focus = locked_focus(members)
    by_source = defaultdict(list)
    for key in sorted(focus):
        by_source[members[key]['source_id']].append(key)
    groups = [by_source[s] for s in sorted(by_source)]
    assert len(groups)==28 and len(focus)==140 and len(grid)==16
    systems = [arm,'DFT0_SONIC',*grid]
    coordinates = np.array([[[math.fsum(raw[k,a][m] for k in g)/len(g) for m in METRICS]
                             for a in systems] for g in groups])
    assert np.isfinite(coordinates).all()
    guard_metrics = ['kl',*[m for m,rule in limits.items() if 'label' in rule]]
    assert len(guard_metrics)==5 and {limits[m]['label'] for m in guard_metrics[1:]}=={'dark','xband','comp','volume'}
    changes = np.full((len(groups),len(guard_metrics)),np.nan)
    for j,metric in enumerate(guard_metrics):
        rule = limits[metric]
        assert rule['reference']=='S' and rule['direction']=='upper'
        label = rule.get('label')
        for i,group in enumerate(groups):
            keys = [k for k in group if label is None or (members[k]['types']==[label] and not members[k]['hidden_clipping'][0])]
            if keys:
                difference = math.fsum(raw[k,'S'][metric]-raw[k,arm][metric] for k in keys)/len(keys)
                assert math.isfinite(difference)
                changes[i,j] = difference
    assert limits['pq']['reference']=='DFT0_SONIC' and limits['pq']['direction']=='lower'
    margins = [-limits['pq']['margin'],*[limits[m]['margin'] for m in guard_metrics]]
    return coordinates,changes,np.array(margins)


def design_statistics(counts, coordinates, changes, shift):
    weights = counts / counts.sum(axis=1,keepdims=True)
    means = (weights @ coordinates.reshape(len(coordinates),-1)).reshape(-1,coordinates.shape[1],len(METRICS))
    target = means[:,0].copy()
    target[:,0] += shift
    matched = np.array([match_one(point,curve) for point,curve in zip(target,means[:,2:])])
    n_contributors = counts @ np.isfinite(changes).astype(int)
    totals = counts @ np.nan_to_num(changes)
    guards = np.divide(totals,n_contributors,out=np.full(totals.shape,np.nan),where=n_contributors>0)
    return np.column_stack((matched,target[:,1:]-means[:,1,1:],target[:,0]-means[:,1,0],guards))


def tail_rejections(null, trial, effect, inverse_alpha):
    """Invert the plus-one upper-tail test; tied or missing null values count against rejection."""
    population = len(null)+1
    required_smaller = population - population//inverse_alpha
    finite_null = np.sort(null[np.isfinite(null)])
    if len(finite_null)<required_smaller:
        return np.zeros(len(trial),dtype=bool)
    return np.isfinite(trial) & (trial+effect > finite_null[required_smaller-1])


def design_passes(null, trial, margins):
    effects = (.03,.5,.03,.5)
    four = np.isfinite(trial[:,:4]).all(axis=1)
    # Holm needs at least one p <= alpha/4, two <= alpha/3, three <= alpha/2, and all four <= alpha.
    for required in (1,2,3,4):
        votes = [tail_rejections(null[:,j],trial[:,j],effect,80*(5-required)) for j,effect in enumerate(effects)]
        four &= np.count_nonzero(votes,axis=0)>=required
    ten = four.copy()
    for j,margin in enumerate(margins,start=4):
        ten &= tail_rejections(null[:,j],trial[:,j],margin,80)
    return four,ten


def quality_design_inputs(members, raw, vectors, arm):
    """Build source ViSQOL differences and a thin-SVD FAD calculation from raw FOCUS records."""
    from fad_k4_v34 import sample_rows, svd_distance

    _,focus=locked_focus(members)
    by_source=defaultdict(list)
    for key in sorted(focus):
        by_source[members[key]['source_id']].append(key)
    groups=[by_source[sid] for sid in sorted(by_source)]
    visqol=np.array([math.fsum(raw[k,arm]['visqol']-raw[k,'S']['visqol'] for k in g)/len(g) for g in groups])
    clean=np.array([vectors[g[0],'C'] for g in groups],dtype=float)
    assert all(np.array_equal(vectors[k,'C'],clean[i]) for i,g in enumerate(groups) for k in g)
    candidate,reference=[np.array([vectors[k,a] for g in groups for k in g],dtype=float) for a in (arm,'S')]
    assert all(np.isfinite(x).all() for x in (visqol,clean,candidate,reference))
    offsets=np.cumsum([0,*map(len,groups)])
    indices=[np.arange(lo,hi) for lo,hi in zip(offsets,offsets[1:])]
    def fad_gain(counts):
        draw=np.repeat(np.arange(len(groups)),counts)
        weights=sample_rows(draw,indices)
        return svd_distance(reference,clean,weights)-svd_distance(candidate,clean,weights)
    return visqol,fad_gain


def full_design_passes(ten, calibration, trials, visqol, fad_gain):
    n=calibration[0].sum()
    passed=ten & tail_rejections(calibration@visqol/n,trials@visqol/n,.02,80)
    # A failed scalar condition already excludes a trial from the intersection.
    if passed.any():
        null=np.asarray([fad_gain(counts) for counts in calibration])
        test=np.asarray([fad_gain(counts) for counts in trials[passed]])
        passed[passed]=tail_rejections(null,test,.02,80)
    return passed


def verify_design_power(spec, plan, members, raw, grid, out, *, vectors=None):
    release = spec['frozen_power_k4']
    coordinates,changes,margins = source_observations(members,raw,plan['arm'],grid,plan['limits'])
    n = len(coordinates)
    shift = math.fsum(coordinates[:,1,0]-coordinates[:,0,0])/n
    if not np.isfinite(design_statistics(np.ones((1,n),dtype=int),coordinates,changes,shift)).all():
        raise ValueError('The design point lacks a mean PQ crossing or a complete FOCUS guard')
    rows=[]
    full=vectors is not None
    if full:
        visqol,fad_gain=quality_design_inputs(members,raw,vectors,plan['arm'])
    out.mkdir(exist_ok=True)
    with threadpool_limits(limits=1):
        for size in SIZES:
            if full and str(size) not in release['rows']:
                continue
            rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEED,size])))
            distributions=[]
            banks=[]
            for _ in range(2):
                counts=rng.multinomial(size,np.full(n,1/n),size=DRAWS)
                distributions.append(design_statistics(counts,coordinates,changes,shift))
                if full:
                    banks.append(counts)
            null,trial=distributions
            # Centering subtracts the same fitted endpoint from null and trial; it cancels in the rank comparison.
            four,ten=design_passes(null,trial,margins)
            four_count,ten_count=int(four.sum()),int(ten.sum())
            four_ci=binomtest(four_count,DRAWS).proportion_ci(.95,method='wilson')
            ten_ci=binomtest(ten_count,DRAWS).proportion_ci(.95,method='wilson')
            row=dict(arm=plan['arm'],total=size,n_fit=n,n_pairs=140,seed=SEED,draws=DRAWS,grid_points=len(grid),
                     dft0_arm='DFT0_SONIC',dft0_w=1,assumed_pq_vs_dft=0.,assumed_mel=.03,assumed_mmsnr=.5,
                     fidelity_scenario='ASSUMED_LARGE',guard_scenario='ZERO',excluded_tests='visqol,fad_clap',
                     unsupported_fidelity_draws=int((~np.isfinite(trial[:,:4]).all(axis=1)).sum()),
                     undefined_draws=int((~np.isfinite(trial).all(axis=1)).sum()),
                     four_fidelity_passes=four_count,ten_test_passes=ten_count,power_four_fidelity=four_count/DRAWS,
                     ten_test_upper_bound=ten_count/DRAWS,four_fidelity_mc_lo=four_ci.low,four_fidelity_mc_hi=four_ci.high,
                     mc_lo=ten_ci.low,mc_hi=ten_ci.high,weight=plan['weight'],checkpoint_sha256=plan['checkpoint'],
                     freeze_commit=plan['freeze_commit'],split_lock=spec['lock'])
            reported=release['rows'][str(size)]
            exact=('arm','total','n_fit','n_pairs','seed','draws','grid_points','dft0_arm','dft0_w','fidelity_scenario',
                   'guard_scenario','unsupported_fidelity_draws','undefined_draws','four_fidelity_passes',
                   'ten_test_passes','freeze_commit','checkpoint_sha256','split_lock')
            numeric=('weight','assumed_pq_vs_dft','assumed_mel','assumed_mmsnr','power_four_fidelity','ten_test_upper_bound',
                     'four_fidelity_mc_lo','four_fidelity_mc_hi','mc_lo','mc_hi')
            if full:
                del row['excluded_tests']
                passed=full_design_passes(ten,banks[0],banks[1],visqol,fad_gain)
                successes=int(passed.sum())
                ci=binomtest(successes,DRAWS).proportion_ci(.95,method='wilson')
                row.update(full_rule_passes=successes,joint_power=successes/DRAWS,mc_lo=ci.low,mc_hi=ci.high,
                           full_power_ref=release['ref'],reported_full_passes=reported['full_rule_passes'])
                exact+=('full_rule_passes',)
                numeric+=('joint_power',)
            else:
                row['power_release_commit']=release['commit']
                exact+=('excluded_tests',)
            check_fields(row,reported,exact,numeric)
            row['reported_four_passes']=reported['four_fidelity_passes']
            row['reported_ten_passes']=reported['ten_test_passes']
            rows.append(row)
            filename='frozen_full_design_k4.csv' if full else 'frozen_design_power_k4.csv'
            tmp=out/(filename+'.tmp')
            write(tmp,rows)
            tmp.replace(out/filename)
