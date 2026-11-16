"""Locked OFAT interpretation and seed-noise assembly; Kaggle workers only."""
from itertools import combinations
import numpy as np
from a_chunk_stats import METRICS, scalar_value, interval, SEED
from a_importance_stats import seed_floor

TOLERANCES = dict(ssim=.002, pq=.02, kl_x1000=.02, fad=.002)


def seed_configs(matrix):
    base = matrix['reference']
    found = {}
    for c in matrix['configs']:
        if c['family'] != 'OFAT':
            continue
        changed = {k for k,v in c['params'].items() if v != base[k]}
        if changed <= {'seed'}:
            seed = c['params']['seed']
            assert seed not in found
            found[seed] = c['id']
    assert set(found) == set(range(5))
    return [found[i] for i in range(5)]


def set_seed_floor(points):
    values = np.asarray(points,dtype=np.float64)
    assert values.shape == (5,) and np.isfinite(values).all()
    diffs = [float(values[a]-values[b]) for a,b in combinations(range(5),2)]
    return dict(floor95=float(np.quantile(np.abs(diffs),.95)),
        paired_set_differences=diffs,variance_of_seed_estimates=float(np.var(values,ddof=1)),
        n_seeds=5,n_pairs=10,unit='set of the same 64 sources',
        definition='95th percentile of absolute differences between five set-level FAD estimates')


def assess_effect(contrast, floor):
    mean=contrast['mean'];lo,hi=contrast['ci95']
    assert np.isfinite([mean,lo,hi]).all() and lo<=hi
    if floor is None:
        return 'INCONCLUSIVE_SEED_FLOOR_PENDING'
    assert np.isfinite(floor) and floor>=0
    if abs(mean)<floor:
        return 'NOT_DETECTED_ABOVE_SEED_NOISE'
    if lo>0 or hi<0:
        return 'DETECTED_ABOVE_SEED_NOISE'
    return 'INCONCLUSIVE_CI_INCLUDES_ZERO'


def tolerance_verdict(contrast, tolerance):
    lo,hi=contrast['ci95']
    assert np.isfinite([lo,hi,tolerance]).all() and tolerance>=0 and lo<=hi
    if lo>tolerance or hi < -tolerance:
        return 'FALSIFIED'
    if lo>=-tolerance and hi<=tolerance:
        return 'WITHIN_TOLERANCE'
    return 'INCONCLUSIVE'


def ordered_group(complete,cid,source_ids):
    group=complete[cid]
    assert len(group)==len(source_ids) and len(set(source_ids))==len(source_ids)
    assert [r['source_id'] for r in group]==source_ids
    assert all(r['official_split']=='train' and r['config_id']==cid for r in group)
    return group


def noise_floors(complete,summaries,matrix,source_ids):
    ids=seed_configs(matrix)
    if not set(ids)<=set(complete):
        return dict(status='PENDING_SEEDS',required=ids,missing=sorted(set(ids)-set(complete)),outcomes={})
    groups=[ordered_group(complete,cid,source_ids) for cid in ids]
    result={}
    for metric in METRICS:
        result[metric]=seed_floor([[scalar_value(r['scores'],metric) for r in group] for group in groups])
    result['fad']=set_seed_floor([summaries[cid]['absolute']['output']['fad']['mean'] for cid in ids])
    return dict(status='COMPLETE_SEED_FLOORS',config_ids=ids,n_sources=len(source_ids),outcomes=result)


def rms_deficit(row):
    a,b=row['scores']['rms'],row['clean']['rms']
    if not np.isfinite([a,b]).all() or a<=0 or b<=0:
        return None
    return float(abs(20*np.log10(a/b)))


def amplitude_clip(cohort):
    return [r['source_id'] for r in cohort['rows'] if r['group']=='Amplitude' and 'clip' in r['specifics']]


def h7_analysis(complete,matrix,cohort):
    ids=seed_configs(matrix)
    gain_ids=[c['id'] for c in matrix['configs'] if c['family']=='OFAT' and c['factor']=='input_gain']
    required=ids+gain_ids
    eligible=amplitude_clip(cohort)
    result=dict(hypothesis='H-A7',verdict='INCONCLUSIVE',eligible_source_ids=eligible,
        n_eligible=len(eligible),missing_configs=sorted(set(required)-set(complete)),contrasts={})
    if result['missing_configs'] or len(eligible)<2:
        result['reason']='Missing configs or fewer than two metadata-eligible sources'
        return result
    mapping={cid:{r['source_id']:r for r in ordered_group(complete,cid,cohort['source_ids'])} for cid in required}
    valid=[sid for sid in eligible if all(rms_deficit(mapping[cid][sid]) is not None for cid in required)]
    result.update(valid_source_ids=valid,n_valid=len(valid),missing_rms_sources=sorted(set(eligible)-set(valid)))
    if len(valid)<2:
        result['reason']='Fewer than two positive finite RMS pairs'
        return result
    values={cid:np.array([rms_deficit(mapping[cid][sid]) for sid in valid]) for cid in required}
    floor=seed_floor([values[cid] for cid in ids])
    result['seed_floor']=floor
    draws=np.random.default_rng(SEED).integers(len(valid),size=(10000,len(valid)))
    for cid in gain_ids:
        contrast=interval(values[cid]-values[ids[0]],draws)
        contrast['effect_vs_seed']=assess_effect(contrast,floor['floor95'])
        contrast['supports_reduction']=contrast['mean'] < -floor['floor95'] and contrast['ci95'][1]<0
        result['contrasts'][cid]=contrast
    if len(valid)!=len(eligible):
        result['reason']='Incomplete positive-RMS coverage; observed subset descriptive only'
    elif any(v['supports_reduction'] for v in result['contrasts'].values()):
        result.update(verdict='SUPPORTED',reason='At least one locked gain reduces deficit beyond seed noise')
    else:
        result.update(verdict='NOT_CONFIRMED',reason='Neither locked gain satisfies the predicted reduction')
    result['ci_scope']='Descriptive source bootstrap95%; no method WIN or causal inference'
    return result


def precision_components(summaries,floors,matrix):
    rows={}
    for config in matrix['configs']:
        if config['family']!='OFAT' or config['factor']!='precision':
            continue
        cid=config['id'];summary=summaries.get(cid)
        if not summary or 'S_O00' not in summary['contrasts']:
            rows[cid]=dict(status='PENDING_REFERENCE_OR_CONFIG')
            continue
        components={}
        for metric,tolerance in TOLERANCES.items():
            components[metric]=dict(tolerance=tolerance,
                verdict=tolerance_verdict(summary['contrasts']['S_O00'][metric],tolerance))
        floor=floors['outcomes'].get('visqol',{}).get('floor95')
        components['visqol']=dict(tolerance=floor,verdict='INCONCLUSIVE' if floor is None else
            tolerance_verdict(summary['contrasts']['S_O00']['visqol'],floor))
        rows[cid]=dict(status='COMPLETE_QUALITY_COMPONENTS',components=components)
    falsified=any(c['verdict']=='FALSIFIED' for r in rows.values() for c in r.get('components',{}).values())
    return dict(hypothesis='H-A5',verdict='FALSIFIED' if falsified else 'INCONCLUSIVE',
        reason='Measured quality contrast exceeds locked tolerance' if falsified else
        'Cannot confirm without all precision contrasts and validated E1/E2/E5/E6/E9',
        precision_configs=rows)
