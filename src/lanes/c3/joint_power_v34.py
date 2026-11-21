"""Plan the complete G1 AND rule on observed practical E3, blended and DFT0 outputs."""
import csv
from math import isclose

import numpy as np

from devfit32_fad_v34 import PairedFAD
from e0_focus_v34 import FROZEN_BLENDS, operating_grid, population, write
from matched_power_v34 import METRICS, cube, endpoints, matched_fidelity

TYPE_ENDPOINTS = {
    'dark': 'attr.dark.abs_error_after',
    'xband': 'attr.xband.cosine_abs_error_after',
    'comp': 'attr.comp.abs_error_after',
    'volume': 'attr.volume.abs_error_after',
}
DRAWS = 10000
SEED = 20261120
ALPHA = .0125
PQ_MARGIN = .05
KL_MARGIN = .0002743315


def trial_counts(n_sources, n_planned):
    rng = np.random.default_rng(np.random.SeedSequence([SEED, n_planned]))
    p = np.full(n_sources, 1/n_sources)
    return [rng.multinomial(n_planned, p, size=DRAWS) for _ in range(2)]


def scenario_key(row):
    pq = 'FIT_PLUGIN' if row['fidelity_scenario']=='FIT_PLUGIN' else float(row['assumed_pq_vs_dft'])
    return row['arm'], int(row['total']), row['fidelity_scenario'], row['guard_scenario'], pq


def compare_scalar_bound(row, published):
    if published is None:
        return dict(scalar_bound_check='MISSING_PUBLISHED_SCENARIO')
    counts = ('seed','draws','n_fit','unsupported_fidelity_draws','four_fidelity_passes','ten_test_passes')
    same_counts = all(int(row[k])==int(published[k]) for k in counts)
    same_effects = all(row.get(k) is not None and isclose(float(row[k]),float(v),rel_tol=1e-10,abs_tol=1e-12)
                       for k,v in published.items() if k.startswith('assumed_') and v not in ('',None))
    four, ten = int(published['four_fidelity_passes']), int(published['ten_test_passes'])
    nested = 0 <= row['full_rule_passes'] <= ten <= four <= int(published['draws'])
    return dict(published_four_fidelity_passes=four, published_ten_test_passes=ten,
                scalar_bound_check='MATCH' if same_counts and same_effects and nested else 'REVIEW')


def focus_groups(members):
    _, _, focus = population(members)
    by_source = {}
    for key in sorted(focus):
        by_source.setdefault(members[key]['source_id'], []).append(key)
    return [by_source[sid] for sid in sorted(by_source)]


def source_guards(members, values, groups, arm, contrasts):
    quality = np.array([[np.mean([values[k,left][metric] - values[k,right][metric] for k in group])
                         for metric,left,right in contrasts] for group in groups])
    type_diff = np.full((len(groups),len(TYPE_ENDPOINTS)),np.nan)
    for j,(label,metric) in enumerate(TYPE_ENDPOINTS.items()):
        for i,group in enumerate(groups):
            subset = [k for k in group if members[k]['types']==[label] and not members[k]['hidden_clipping'][0]]
            if subset:
                type_diff[i,j] = np.mean([values[k,'S'][metric]-values[k,arm][metric] for k in subset])
    return quality, type_diff


def joint_inputs(members, values, vectors, arm, control, *, scalar_only=False):
    groups = focus_groups(members)
    focus = [key for group in groups for key in group]
    operating_arms = [arm, control] + FROZEN_BLENDS
    quality_contrasts = [('kl','S',arm)] if scalar_only else [('visqol',arm,'S'),('kl','S',arm)]
    required = []
    for k in sorted(focus):
        required.extend((k, a, m) for a in operating_arms for m in METRICS)
        required.extend((k, a, m) for m,left,right in quality_contrasts for a in (left,right))
        labels = members[k]['types']
        if len(labels)==1 and labels[0] in TYPE_ENDPOINTS and not members[k]['hidden_clipping'][0]:
            required.extend((k,a,TYPE_ENDPOINTS[labels[0]]) for a in (arm,'S'))
    missing = sum(values.get((k,a),{}).get(m) is None for k,a,m in required)
    missing_vectors = 0 if scalar_only else sum((k,a) not in vectors for k in focus for a in (arm,'S','C'))
    if missing or missing_vectors:
        return None, dict(missing_scalar_cells=missing, missing_embedding_cells=missing_vectors)
    curve = np.array([[[np.mean([values[k,a][m] for k in group]) for m in METRICS]
                       for a in operating_arms] for group in groups])
    quality, type_diff = source_guards(members,values,groups,arm,quality_contrasts)
    if scalar_only:
        return (curve, quality, type_diff, None), {}
    clean = []
    for group in groups:
        ref = vectors[group[0],'C']
        assert all(np.array_equal(ref,vectors[k,'C']) for k in group)
        clean.append(ref)
    fad = {a:PairedFAD([[vectors[k,a] for k in group] for group in groups],clean) for a in (arm,'S')}
    return (curve, quality, type_diff, fad), {}


def guards(counts, quality, type_diff):
    weights = counts / counts.sum(axis=1,keepdims=True)
    denom = counts @ np.isfinite(type_diff).astype(float)
    typed = np.divide(counts @ np.nan_to_num(type_diff),denom,
                      out=np.full(denom.shape,np.nan),where=denom>0)
    return np.column_stack((weights @ quality, typed))


def p_values(null_dev, simulated_dev, true_distance):
    """One-sided empirical planning tests; unsupported null draws count against passing."""
    p = np.empty_like(simulated_dev)
    for j,effect in enumerate(true_distance):
        finite = np.sort(null_dev[np.isfinite(null_dev[:,j]),j])
        ranks = np.searchsorted(finite, simulated_dev[:,j]+effect, side='left')
        p[:,j] = (len(null_dev)+1-ranks)/(len(null_dev)+1)
    return p


def planning_effects(location, true_pq, observed_guards, margins, *, plugin,
                     guard_names=('visqol','kl',*TYPE_ENDPOINTS,'fad')):
    """Distances from the one-sided nulls. Positive means favorable for every test."""
    neutral = np.zeros_like(observed_guards)
    kl_only = neutral.copy()
    kl_index = guard_names.index('kl')
    kl_only[kl_index] = observed_guards[kl_index]
    if plugin:
        conditions = [('FIT_PLUGIN','FIT_ALL',location[:4],observed_guards)]
    else:
        conditions = [(label,guard_label,[mel,snr,mel,snr],effects)
                      for label,mel,snr in [('ASSUMED_LARGE',.03,.5),('ASSUMED_SMALL',.015,.25)]
                      for guard_label,effects in [('ZERO',neutral),('FIT_KL',kl_only),('FIT_ALL',observed_guards)]]
    for label,guard_label,fidelity,effects in conditions:
        params=dict(fidelity_scenario=label,guard_scenario=guard_label,assumed_mel=fidelity[0],
                    assumed_mmsnr=fidelity[1],assumed_other_guard_deltas=0 if guard_label=='ZERO' else None,
                    assumed_matched_mel=fidelity[0],assumed_matched_mmsnr=fidelity[1],
                    assumed_dft_mel=fidelity[2],assumed_dft_mmsnr=fidelity[3])
        names = dict(visqol='visqol', kl='raw_kl', fad='fad', **{k:k+'_error' for k in TYPE_ENDPOINTS})
        for metric, effect in zip(guard_names,effects,strict=True):
            params['assumed_'+names[metric]+'_minus_s'] = effect if metric=='visqol' else -effect
        yield params,np.r_[fidelity,PQ_MARGIN+true_pq,margins+effects]


def mc_interval(successes, total):
    """Wilson interval for Monte Carlo variation conditional on the null simulation."""
    rate = successes / total
    z = 1.959963984540054
    den = 1 + z*z/total
    radius = z * np.sqrt(rate*(1-rate)/total + z*z/(4*total**2)) / den
    center = (rate + z*z/(2*total)) / den
    return max(0.,center-radius), min(1.,center+radius)


def trial_covariances(deviations, endpoint_names, metadata):
    """Use identical defined trial draws for every pair in a design covariance matrix."""
    valid=np.isfinite(deviations).all(axis=1)
    n=int(valid.sum())
    row=dict(metadata,trial_draws=len(valid),common_draws=n)
    if n<2:
        return [dict(row,status='INSUFFICIENT_COMMON_DRAWS')]
    cov=np.cov(deviations[valid],rowvar=False,ddof=1)
    sd=np.sqrt(np.diag(cov))
    result=[]
    for i,left in enumerate(endpoint_names):
        for j in range(i,len(endpoint_names)):
            denominator=sd[i]*sd[j]
            result.append(dict(row,status='CONDITIONAL_ON_COMMON_SUPPORT',endpoint_1=left,endpoint_2=endpoint_names[j],
                               covariance=cov[i,j],sd_1=sd[i],sd_2=sd[j],
                               correlation=float(np.clip(cov[i,j]/denominator,-1.,1.)) if denominator else None))
    return result


def matched_null_result(null, trial, point):
    """Calibrate the two matched tests with arbitrarily strong direct DFT0 contrasts."""
    null_ok = np.isfinite(null).all(axis=1)
    trial_ok = np.isfinite(trial).all(axis=1)
    for values, valid in ((null, null_ok), (trial, trial_ok)):
        if not np.array_equal(valid, np.isfinite(values).any(axis=1)):
            raise ValueError('The two matched endpoints must share PQ crossing support')
    n_null, n_trial = len(null), len(trial)
    missing = int((~null_ok).sum())
    floor = (1 + missing) / (1 + n_null)
    row = dict(null_draws=n_null, trial_draws=n_trial, null_missing=missing,
               trial_missing=int((~trial_ok).sum()), minimum_matched_p=floor,
               holm_impossible_from_support=floor > ALPHA/2)
    if not np.isfinite(point).all():
        return dict(row, status='ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT')

    # Center each matched gap at its known empirical functional null. A trial
    # without a crossing cannot reject either null. All draws stay in the rate.
    p = p_values(null-point, trial-point, (0., 0.))
    first = trial_ok & (np.min(p, axis=1) <= ALPHA/2)
    both = first & (np.max(p, axis=1) <= ALPHA)
    rejected = int(first.sum())
    lo, hi = mc_interval(rejected, n_trial)
    return dict(row, status='EMPIRICAL_FIT_NULL_CALIBRATION',
                mel_null_reject_at_alpha=int((trial_ok & (p[:,0] <= ALPHA)).sum()),
                mmsnr_null_reject_at_alpha=int((trial_ok & (p[:,1] <= ALPHA)).sum()),
                holm_any_null_reject=rejected, holm_both_null_reject=int(both.sum()),
                holm_any_rate=rejected/n_trial, mc_lo=lo, mc_hi=hi)


def calibrate_matched_null(spec, out):
    """Replay the planning model's PQ shift, null draws, and independent trial draws."""
    if spec['grid_points'] != 16:
        raise ValueError('Calibration requires the frozen blend grid')
    groups = focus_groups(spec['rows'])
    n_fit, n_pairs = len(groups), sum(map(len, groups))
    assert (n_fit, n_pairs) == (28, 140)
    rows = []
    for arm in operating_grid(spec):
        curve = cube(spec, arm, 'DFT0_SONIC')
        if curve.shape != (n_fit, 2+len(FROZEN_BLENDS), len(METRICS)) or not np.isfinite(curve).all():
            raise ValueError('Incomplete FOCUS scalar grid for '+arm)
        original = curve.mean(axis=0, keepdims=True)
        observed_pq = original[0,0,0] - original[0,1,0]
        for total in (64, 90, 128, 192, 256):
            means = [np.einsum('dn,nak->dak', counts/total, curve, optimize=True)
                     for counts in trial_counts(n_fit, total)]
            for scenario, delta in [('ZERO', 0.), ('MINUS_0_025', -.025), ('FIT_PLUGIN', observed_pq)]:
                shift = delta - observed_pq
                def gaps(sample):
                    target = sample[:,0].copy()
                    target[:,0] += shift
                    return matched_fidelity(target, sample[:,2:])
                null, trial = (gaps(sample) for sample in means)
                result = matched_null_result(null, trial, gaps(original)[0])
                rows.append(dict(arm=arm, total=total, pq_scenario=scenario, assumed_pq_vs_dft=delta,
                                 target_pq=original[0,0,0]+shift, min_grid_pq=original[0,2:,0].min(),
                                 max_grid_pq=original[0,2:,0].max(), grid_points=len(FROZEN_BLENDS),
                                 n_fit=n_fit, n_pairs=n_pairs, dft0_w=1, resampling_population='DEV_FIT_FOCUS_union',
                                 source_weights='uniform', seed=SEED, alpha=ALPHA, **result))
    out.mkdir(exist_ok=True)
    write(out/'matched_null_calibration.csv', rows)


def scalar_guard_power(spec, values, out):
    """Bound full-rule power by the available NI tests on identical source draws."""
    members = spec['rows']
    groups = focus_groups(members)
    n = len(groups)
    n_pairs = sum(map(len, groups))
    assert n == 28 and n_pairs == 140
    labels = list(TYPE_ENDPOINTS)
    with (out/'focus_type_margins.csv').open() as stream:
        type_margins = {r['type']:float(r['ni_margin']) for r in csv.DictReader(stream)}
    rows = []
    for arm in operating_grid(spec):
        contrasts = [('pq',arm,'DFT0_SONIC'),('kl','S',arm)]
        margin_values = [PQ_MARGIN,KL_MARGIN]
        vi_pairs = sum(all(values.get((k,a),{}).get('visqol') is not None for a in (arm,'S'))
                       for group in groups for k in group)
        if vi_pairs == n_pairs:
            contrasts.append(('visqol',arm,'S'))
            margin_values.append(.02)
        names = [m for m,_,_ in contrasts] + labels
        six_tests = [name != 'visqol' for name in names]
        margins = np.array(margin_values + [type_margins[k] for k in labels])
        quality, types = source_guards(members, values, groups, arm, contrasts)
        observed = guards(np.ones((1,n)),quality,types)[0]
        if not np.isfinite(observed).all():
            raise ValueError('Incomplete practical PQ, KL or type-specific FOCUS contrast for '+arm)
        for total in (128,256):
            null, trial = [guards(counts,quality,types) - observed for counts in trial_counts(n,total)]
            # Exactly the guard alternatives in the full-rule planning model.
            for pq_name, true_pq in [('ZERO',0.),('MINUS_0_025',-.025),('FIT_PLUGIN',observed[0])]:
                for name in (['FIT_ALL'] if pq_name=='FIT_PLUGIN' else ['ZERO','FIT_KL','FIT_ALL']):
                    effect = np.zeros_like(observed)
                    if name == 'FIT_ALL':
                        effect[:] = observed
                    elif name == 'FIT_KL':
                        effect[1] = observed[1]
                    effect[0] = true_pq
                    passed = (p_values(null,trial,margins+effect) <= ALPHA) & np.isfinite(trial)
                    pair = passed[:,:2].all(axis=1)
                    all_six = passed[:,six_tests].all(axis=1)
                    all_available = passed.all(axis=1)
                    lo,hi = mc_interval(int(all_available.sum()), DRAWS)
                    row = dict(arm=arm,reference_pq='DFT0_SONIC',dft0_w=1,reference_errors='S',
                               population='DEV_FIT_FOCUS_union',source_weights='uniform',n_fit=n,n_pairs=n_pairs,
                               n_planned=total,alpha=ALPHA,draws=DRAWS,seed=SEED,pq_scenario=pq_name,
                               error_scenario=name,true_pq_minus_dft=true_pq,true_raw_kl_minus_s=-effect[1],
                               n_tests=len(names),n_visqol_pairs=vi_pairs,
                               power_pq_kl=float(pair.mean()),power_six=float(all_six.mean()),
                               pass_all_available=int(all_available.sum()),power_upper_bound=float(all_available.mean()),
                               mc_lo=lo,mc_hi=hi,
                               undefined_draws=int((~np.isfinite(trial).all(axis=1)).sum()))
                    for j,label in enumerate(names):
                        row['power_'+label] = float(passed[:,j].mean())
                    if 'visqol' in names:
                        row['true_visqol_minus_s'] = effect[names.index('visqol')]
                    for label in labels:
                        row['true_'+label+'_error_minus_s'] = -effect[names.index(label)]
                    rows.append(row)
    out.mkdir(exist_ok=True)
    write(out/'e0_scalar_guard_power.csv',rows)


def summarize(spec, vectors, out):
    from threadpoolctl import threadpool_limits
    members=spec['rows']; values={(k,a):v for k,a,v in spec['data']}
    frozen = spec.get('frozen_power')
    scalar_only = bool(spec.get('scalar_power_only'))
    published = spec.get('published_scalar_power')
    bounds = {}
    if published:
        bounds = {scenario_key(row): row for row in published['rows']}
        if len(bounds) != len(published['rows']):
            raise ValueError('Duplicate scenario in the published scalar power table')
    if scalar_only and not frozen:
        raise ValueError('The partial E0 must use the frozen operating point')
    coverage = {}
    if frozen:
        margin = frozen['type_margins']
        practical = [frozen['arm']]
        if frozen['arm'] not in operating_grid(spec):
            raise ValueError('Frozen arm does not belong to the declared E0 family')
        from e0_focus_v34 import practical_covariances
        singles,_,focus = population(members)
        assert len(focus)==140 and len({members[k]['source_id'] for k in focus})==28
        coverage['n_pairs'] = len(focus)
        for label in TYPE_ENDPOINTS:
            keys = [k for k in singles & focus if members[k]['types']==[label]]
            coverage['n_sources_'+label] = len({members[k]['source_id'] for k in keys})
            coverage['n_pairs_'+label] = len(keys)
        source_cov=practical_covariances(members,values,focus,practical,include_sd_ci=True)
        write(out/'frozen_focus_covariance.csv',source_cov or [dict(status='INSUFFICIENT_PAIRED_SOURCES',arm=frozen['arm'])])
    else:
        with (out/'focus_type_margins.csv').open() as stream:
            margin={r['type']:float(r['ni_margin']) for r in csv.DictReader(stream)}
        if 'e0_candidate_family' in spec:
            practical = operating_grid(spec)
        else:
            practical = sorted({a for _,a in values if a.startswith('IAD_SONIC_w')}) or ['IAD_SONIC_PENDING']
    assert set(margin)==set(TYPE_ENDPOINTS)
    names = ('kl',*TYPE_ENDPOINTS) if scalar_only else ('visqol','kl',*TYPE_ENDPOINTS,'fad')
    all_margins = dict(margin, visqol=.02, kl=KL_MARGIN, fad=.02)
    guard_margins=np.array([all_margins[k] for k in names])
    # The matched and fixed fidelity tests occupy columns 0–3. Column 4 is paired PQ.
    six_ni = [4, *[5+names.index(k) for k in ('kl',*TYPE_ENDPOINTS)]]
    guard_endpoints = dict(visqol='visqol_minus_s', kl='s_minus_raw_kl', fad='s_minus_fad',
                           **{k:'s_minus_'+k+'_error' for k in TYPE_ENDPOINTS})
    endpoint_names = ['mel_ssim_minus_blend','mmsnr_minus_blend','mel_ssim_minus_dft0','mmsnr_minus_dft0','pq_minus_dft0',
                      *[guard_endpoints[k] for k in names]]
    covariances=[]
    results=[]
    def save_results():
        for row in results:
            row.update(grid_points=len(FROZEN_BLENDS),dft0_arm='DFT0_SONIC',dft0_w=1,
                       resampling_population='DEV_FIT_FOCUS_union',source_weights='uniform',
                       full_gate_power_status='NOT_IDENTIFIED_FROM_EMPIRICAL_FIT')
            if frozen:
                row.update(weight=frozen['weight'], checkpoint_sha256=frozen['checkpoint_sha256'],
                           freeze_commit=frozen['freeze_commit'], focus_pin=spec['focus_pin'], split_lock=spec['lock'],**coverage)
            if scalar_only:
                row.update(excluded_tests='visqol,fad_clap',full_gate_power_status='PARTIAL_RULE_UPPER_BOUND')
        path=out/('frozen_scalar_power.csv' if scalar_only else 'joint_power.csv')
        tmp=path.with_suffix('.tmp')
        with tmp.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in results for k in r)))
            writer.writeheader()
            writer.writerows(results)
        tmp.replace(path)
    baseline_fad = {}
    with threadpool_limits(limits=1):
        for arm in practical:
            model, missing=joint_inputs(members,values,vectors,arm,'DFT0_SONIC',scalar_only=scalar_only)
            if model is None:
                status = ('NEED_COMMON_CANDIDATE_DFT0_BLEND_AND_GUARDS' if 'e0_candidate_family' in spec
                          else 'NEED_COMMON_E3_DFT0_BLEND_AND_GUARDS')
                results.append(dict(arm=arm,status=status,**missing))
                if frozen:
                    covariances.append(dict(arm=arm,status=status,**missing))
                continue
            curve,quality,type_diff,fad=model
            n=len(curve); original=curve.mean(axis=0)
            empirical_pq=original[0,0]-original[1,0]
            at_base=np.ones((1,n),dtype=int)
            base_guards=guards(at_base,quality,type_diff)[0]
            observed_guards=base_guards
            if fad is not None:
                base_fad=fad['S'].point(at_base[0])-fad[arm].point(at_base[0])
                observed_guards=np.r_[base_guards,base_fad]
            for total in (64,90,128,192,256):
                counts=trial_counts(n,total)
                scalar=[np.einsum('dn,nak->dak',c/total,curve,optimize=True) for c in counts]
                extra=[guards(c,quality,type_diff)-base_guards for c in counts]
                if fad is not None:
                    if total not in baseline_fad:
                        baseline_fad[total]=[np.array([fad['S'].point(row) for row in c]) for c in counts]
                    for i,c in enumerate(counts):
                        fad_diff=baseline_fad[total][i]-np.array([fad[arm].point(row) for row in c])-base_fad
                        extra[i]=np.column_stack((extra[i],fad_diff))
                for true_pq,plugin in [(0.,False),(-.025,False),(empirical_pq,True)]:
                    # Move the IAD quality coordinate for the assumed IAD-minus-DFT0
                    # difference, then genuinely reconstruct the new PQ crossings.
                    shift=true_pq-empirical_pq
                    base=original.copy();base[0,0]+=shift
                    location=endpoints(base[None,:,:])[0]
                    cov_block=dict(arm=arm,n_fit=n,total=total,seed=SEED,assumed_pq_vs_dft=true_pq,
                                   pq_scenario='FIT_PLUGIN' if plugin else ('ZERO' if true_pq==0 else 'MINUS_0_025'))
                    if not np.isfinite(location).all():
                        if frozen:
                            covariances.append(dict(cov_block,status='MEAN_PQ_OUTSIDE_SUPPORT'))
                        results.append(dict(arm=arm,total=total,assumed_pq_vs_dft=true_pq,
                            fidelity_scenario='FIT_PLUGIN' if plugin else 'ASSUMED',
                            status='PARTIAL_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT' if scalar_only else 'ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT'));continue
                    deviations=[]
                    for i,means in enumerate(scalar):
                        shifted=means.copy();shifted[:,0,0]+=shift
                        deviations.append(np.column_stack((endpoints(shifted)-location,extra[i])))
                    null_dev,test_dev=deviations;valid=np.isfinite(test_dev).all(axis=1)
                    if frozen:
                        covariances.extend(trial_covariances(test_dev,endpoint_names,cov_block))
                    fidelity_valid = np.isfinite(test_dev[:,:4]).all(axis=1)
                    scalar_ni_valid = np.isfinite(test_dev[:,six_ni]).all(axis=1)
                    for params,distance in planning_effects(location,true_pq,observed_guards,guard_margins,plugin=plugin,guard_names=names):
                        p=p_values(null_dev,test_dev,distance)
                        order=np.sort(p[:,:4],axis=1)
                        sup=fidelity_valid & (order<=ALPHA/np.arange(4,0,-1)).all(axis=1)
                        ten=sup & scalar_ni_valid & (p[:,six_ni]<=ALPHA).all(axis=1)
                        passed=valid & sup & (p[:,4:]<=ALPHA).all(axis=1)
                        rate=float(passed.mean()); mc=float(np.sqrt(rate*(1-rate)/DRAWS))
                        lo,hi=mc_interval(int(passed.sum()),DRAWS)
                        row=dict(arm=arm,status='EMPIRICAL_TEN_TEST_UPPER_BOUND' if scalar_only else 'EMPIRICAL_FULL_RULE_SCENARIO',
                            n_fit=n,total=total,**params,assumed_pq_vs_dft=true_pq,draws=DRAWS,seed=SEED,
                            undefined_draws=int((~valid).sum()),mcse=mc,mc_lo=lo,mc_hi=hi)
                        if frozen:
                            four_lo,four_hi=mc_interval(int(sup.sum()),DRAWS)
                            row.update(unsupported_fidelity_draws=int((~fidelity_valid).sum()),
                                       four_fidelity_passes=int(sup.sum()),power_four_fidelity=float(sup.mean()),
                                       four_fidelity_mc_lo=four_lo,four_fidelity_mc_hi=four_hi,
                                       ten_test_passes=int(ten.sum()),ten_test_upper_bound=float(ten.mean()))
                        if scalar_only:
                            assert np.array_equal(ten,passed)
                        else:
                            row['joint_power']=rate
                            if frozen:
                                row['full_rule_passes']=int(passed.sum())
                                if published:
                                    row['scalar_bound_commit']=published['commit']
                                    row.update(compare_scalar_bound(row,bounds.get(scenario_key(row))))
                        results.append(row)
                save_results()
                print('G1 joint power',arm,total,flush=True)
    save_results()
    if frozen:
        write(out/'frozen_trial_covariance.csv',covariances)
