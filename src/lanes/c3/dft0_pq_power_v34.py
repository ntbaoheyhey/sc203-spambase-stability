"""Marginal PQ noninferiority scenarios for FIT and represented GATE label profiles."""
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import nct, t

from devfit32_tables_v34 import draws
from e0_focus_v34 import TYPES, n_required, paired_matrix, population, write

FLAGS = [*TYPES,'vocal']
MARGIN, ALPHA = .05,.0125


def profile_moments(groups, gate_counts, singleton_scale):
    represented = {key:values for key,values in groups.items() if gate_counts[key]>0}
    covered = sum(gate_counts[key] for key in represented)
    weights = {key:gate_counts[key]/covered for key in represented}
    means = {key:np.mean(x) for key,x in represented.items()}
    variances = {key:np.var(x,ddof=1) for key,x in represented.items() if len(x)>1}
    df = sum(len(represented[key])-1 for key in variances)
    if not df:
        raise ValueError('No repeated FIT profile to estimate pooled within-profile variance')
    pooled = sum((len(represented[key])-1)*v for key,v in variances.items())/df
    mean = sum(weights[key]*v for key,v in means.items())
    between = sum(weights[key]*(v-mean)**2 for key,v in means.items())
    within = sum(w*variances.get(key,singleton_scale**2*pooled) for key,w in weights.items())
    return dict(mean=mean,sd=np.sqrt(within+between),covered=covered,
                singleton_target=sum(gate_counts[k] for k in represented if len(represented[k])==1),
                within_variance=within,between_variance=between,pooled_sd=np.sqrt(pooled),pooled_df=df,
                weight_effective_sources=1/sum(w**2/len(represented[k]) for k,w in weights.items()))


def power_rows(arm,population_name,stats,totals,multiplier=None):
    result=[]
    for alternative,delta in [('ZERO',0.),('MINUS_0_025',-.025),('FIT_PROFILE_CENTERS',stats['mean'])]:
        distance=delta+MARGIN
        sd=stats['sd']
        required=n_required(sd,distance,ALPHA)
        status=('ESTIMATED' if required is not None else 'UNDEFINED_ZERO_SD' if sd==0
                else 'AT_OR_BELOW_NI_NULL' if distance<=0 else 'ABOVE_SEARCH_LIMIT')
        for n in totals:
            value=nct.sf(t.ppf(1-ALPHA,n-1),n-1,np.sqrt(n)*distance/sd) if sd>0 else None
            if value is not None and not np.isfinite(value):
                raise ValueError('Undefined marginal PQ planning probability')
            result.append(dict(arm=arm,reference='DFT0_SONIC',dft0_w=1,population=population_name,
                               n_fit=28,**stats,singleton_sd_multiplier=multiplier,
                               model='IID_NORMAL_MATCHED_MOMENTS',alternative=alternative,true_delta=delta,
                               ni_lower=-MARGIN,one_sided_alpha=ALPHA,n_planned=n,power=value,
                               n_for_80pct=required,n80_status=status,
                               within_represented_roster=(required<=stats['covered'] if required is not None
                                                          and stats['covered'] is not None else None),
                               full_gate_power_status='NOT_IDENTIFIED'))
    return result


def summarize(spec,scores,out):
    members=spec['rows']
    _,_,focus=population(members)
    assert spec['focus_pin']=='0096927e2665a03bf21786d93b3a0c1c21c72ce6' and len(focus)==140
    source_keys=defaultdict(list)
    for key in sorted(focus):
        source_keys[members[key]['source_id']].append(key)
    profile={}
    for sid,keys in source_keys.items():
        singles={members[k]['types'][0] for k in keys if len(members[k]['types'])==1 and not members[k]['hidden_clipping'][0]}
        vocal={members[k]['vocal_label']=='vocal' for k in keys}
        assert len(vocal)==1
        profile[sid]=tuple(int(label in singles) for label in TYPES)+(int(vocal.pop()),)
    gate={tuple(int(r[k]) for k in FLAGS):int(r['dev_gate_sources']) for r in spec['label_counts']}
    fit=Counter(profile.values())
    for row in spec['label_counts']:
        assert fit[tuple(int(row[k]) for k in FLAGS)]==int(row['dev_fit_sources'])
    assert len(gate)==len(spec['label_counts']) and sum(gate.values())==256 and sum(fit.values())==28
    cells,planning=[],[]
    for w in (0,250,500,750,1000):
        arm=f'IAD_SONIC_w{w:04d}'
        values,ids=paired_matrix(members,scores,focus,[arm,'DFT0_SONIC'],['pq'],return_sources=True)
        if set(ids)!=set(source_keys):
            raise ValueError('Incomplete paired FOCUS PQ for '+arm)
        diff=values[:,0,0]-values[:,1,0]
        groups=defaultdict(list)
        for sid,x in zip(ids,diff):
            groups[profile[sid]].append(x)
        for key,count in sorted(gate.items()):
            data=np.asarray(groups.get(key,[]))
            ci=np.quantile(data[draws(len(data))].mean(axis=1),[.025,.975]) if len(data)>1 else (None,None)
            cells.append(dict(arm=arm,**dict(zip(FLAGS,key)),n_fit=len(data),n_gate=count,
                              mean_delta=data.mean() if len(data) else None,lo=ci[0],hi=ci[1],
                              within_sd=data.std(ddof=1) if len(data)>1 else None,
                              draws=10000 if len(data)>1 else 0,seed=20261120))
        uniform=dict(mean=diff.mean(),sd=diff.std(ddof=1),covered=None,singleton_target=None,
                     within_variance=None,between_variance=None,pooled_sd=None,pooled_df=None,
                     weight_effective_sources=len(diff))
        planning.extend(power_rows(arm,'DEV_FIT_FOCUS',uniform,(128,256)))
        for scale in (0,1,2):
            stats=profile_moments(groups,gate,scale)
            assert stats['covered']==231 and stats['singleton_target']==123
            planning.extend(power_rows(arm,'GATE_REPRESENTED_PROFILES',stats,(128,231),scale))
    out.mkdir(exist_ok=True)
    write(out/'dft0_pq_profiles.csv',cells)
    write(out/'dft0_pq_power.csv',planning)
