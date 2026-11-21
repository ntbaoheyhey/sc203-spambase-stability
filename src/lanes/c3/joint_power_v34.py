"""Plan the complete G1 AND rule on observed practical E3, blended and DFT0 outputs."""
import csv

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


def joint_inputs(members, values, vectors, arm, control):
    groups = focus_groups(members)
    focus = [key for group in groups for key in group]
    operating_arms = [arm, control] + FROZEN_BLENDS
    required = []
    for k in sorted(focus):
        required.extend((k, a, m) for a in operating_arms for m in METRICS)
        required.extend((k, a, m) for a in (arm,'S') for m in ('visqol','kl'))
        labels = members[k]['types']
        if len(labels)==1 and labels[0] in TYPE_ENDPOINTS and not members[k]['hidden_clipping'][0]:
            required.extend((k,a,TYPE_ENDPOINTS[labels[0]]) for a in (arm,'S'))
    missing = sum(values.get((k,a),{}).get(m) is None for k,a,m in required)
    missing_vectors = sum((k,a) not in vectors for k in focus for a in (arm,'S','C'))
    if missing or missing_vectors:
        return None, dict(missing_scalar_cells=missing, missing_embedding_cells=missing_vectors)
    curve = np.array([[[np.mean([values[k,a][m] for k in group]) for m in METRICS]
                       for a in operating_arms] for group in groups])
    quality, type_diff = source_guards(members,values,groups,arm,[('visqol',arm,'S'),('kl','S',arm)])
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


def planning_effects(location, true_pq, observed_guards, margins, *, plugin):
    """Distances from the one-sided nulls. Positive means favorable for every test."""
    neutral = np.zeros_like(observed_guards)
    kl_only = neutral.copy()
    kl_only[1] = observed_guards[1]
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
                    assumed_dft_mel=fidelity[2],assumed_dft_mmsnr=fidelity[3],
                    assumed_visqol_minus_s=effects[0],assumed_raw_kl_minus_s=-effects[1],
                    assumed_fad_minus_s=-effects[-1])
        params.update({f'assumed_{kind}_error_minus_s':-effect for kind,effect in zip(TYPE_ENDPOINTS,effects[2:-1])})
        yield params,np.r_[fidelity,PQ_MARGIN+true_pq,margins+effects]


def mc_interval(successes, total):
    """Wilson interval for Monte Carlo variation conditional on the null simulation."""
    rate = successes / total
    z = 1.959963984540054
    den = 1 + z*z/total
    radius = z * np.sqrt(rate*(1-rate)/total + z*z/(4*total**2)) / den
    center = (rate + z*z/(2*total)) / den
    return max(0.,center-radius), min(1.,center+radius)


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
    if frozen:
        margin = frozen['type_margins']
        practical = [frozen['arm']]
        if frozen['arm'] not in operating_grid(spec):
            raise ValueError('Frozen arm does not belong to the declared E0 family')
    else:
        with (out/'focus_type_margins.csv').open() as stream:
            margin={r['type']:float(r['ni_margin']) for r in csv.DictReader(stream)}
        if 'e0_candidate_family' in spec:
            practical = operating_grid(spec)
        else:
            practical = sorted({a for _,a in values if a.startswith('IAD_SONIC_w')}) or ['IAD_SONIC_PENDING']
    assert set(margin)==set(TYPE_ENDPOINTS)
    guard_margins=np.array([.02,KL_MARGIN,*[margin[k] for k in TYPE_ENDPOINTS],.02])
    results=[]
    def save_results():
        for row in results:
            row.update(grid_points=len(FROZEN_BLENDS),dft0_arm='DFT0_SONIC',dft0_w=1,
                       resampling_population='DEV_FIT_FOCUS_union',source_weights='uniform',
                       full_gate_power_status='NOT_IDENTIFIED_FROM_EMPIRICAL_FIT')
            if frozen:
                row.update(weight=frozen['weight'], checkpoint_sha256=frozen['checkpoint_sha256'],
                           freeze_commit=frozen['freeze_commit'], focus_pin=spec['focus_pin'], split_lock=spec['lock'])
        path=out/'joint_power.csv'
        tmp=path.with_suffix('.tmp')
        with tmp.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in results for k in r)))
            writer.writeheader()
            writer.writerows(results)
        tmp.replace(path)
    baseline_fad = {}
    with threadpool_limits(limits=1):
        for arm in practical:
            model, missing=joint_inputs(members,values,vectors,arm,'DFT0_SONIC')
            if model is None:
                status = ('NEED_COMMON_CANDIDATE_DFT0_BLEND_AND_GUARDS' if 'e0_candidate_family' in spec
                          else 'NEED_COMMON_E3_DFT0_BLEND_AND_GUARDS')
                results.append(dict(arm=arm,status=status,**missing))
                continue
            curve,quality,type_diff,fad=model
            n=len(curve); original=curve.mean(axis=0)
            empirical_pq=original[0,0]-original[1,0]
            at_base=np.ones((1,n),dtype=int)
            base_guards=guards(at_base,quality,type_diff)[0]
            base_fad=fad['S'].point(at_base[0])-fad[arm].point(at_base[0])
            observed_guards=np.r_[base_guards,base_fad]
            for total in (64,90,128,192,256):
                counts=trial_counts(n,total)
                scalar=[np.einsum('dn,nak->dak',c/total,curve,optimize=True) for c in counts]
                extra=[guards(c,quality,type_diff)-base_guards for c in counts]
                if total not in baseline_fad:
                    baseline_fad[total]=[np.array([fad['S'].point(row) for row in c]) for c in counts]
                fad_diff=[baseline_fad[total][i]-np.array([fad[arm].point(row) for row in c])-base_fad
                          for i,c in enumerate(counts)]
                for true_pq,plugin in [(0.,False),(-.025,False),(empirical_pq,True)]:
                    # Move the IAD quality coordinate for the assumed IAD-minus-DFT0
                    # difference, then genuinely reconstruct the new PQ crossings.
                    shift=true_pq-empirical_pq
                    base=original.copy();base[0,0]+=shift
                    location=endpoints(base[None,:,:])[0]
                    if not np.isfinite(location).all():
                        results.append(dict(arm=arm,total=total,assumed_pq_vs_dft=true_pq,
                            fidelity_scenario='FIT_PLUGIN' if plugin else 'ASSUMED',
                            status='ASSUMED_PQ_OUTSIDE_FOCUS_BLEND_SUPPORT'));continue
                    deviations=[]
                    for i,means in enumerate(scalar):
                        shifted=means.copy();shifted[:,0,0]+=shift
                        deviations.append(np.column_stack((endpoints(shifted)-location,extra[i],fad_diff[i])))
                    null_dev,test_dev=deviations;valid=np.isfinite(test_dev).all(axis=1)
                    for params,distance in planning_effects(location,true_pq,observed_guards,guard_margins,plugin=plugin):
                        p=p_values(null_dev,test_dev,distance)
                        order=np.sort(p[:,:4],axis=1)
                        sup=(order<=ALPHA/np.arange(4,0,-1)).all(axis=1)
                        full=valid & sup & (p[:,4:]<=ALPHA).all(axis=1)
                        rate=float(full.mean()); mc=float(np.sqrt(rate*(1-rate)/DRAWS))
                        lo,hi=mc_interval(int(full.sum()),DRAWS)
                        results.append(dict(arm=arm,status='EMPIRICAL_FULL_RULE_SCENARIO',
                            n_fit=n,total=total,**params,assumed_pq_vs_dft=true_pq,draws=DRAWS,seed=SEED,
                            undefined_draws=int((~valid).sum()),joint_power=rate,mcse=mc,
                            mc_lo=lo,mc_hi=hi))
                save_results()
                print('G1 joint power',arm,total,flush=True)
    save_results()
