"""H2-Q/H3/H4/H7 checks from prereg, after independent_stats.py; Kaggle only."""
import json
import platform
from pathlib import Path


def compare_vector(values,expected,seed,adjusted=False):
    values=np.asarray(values,dtype=np.float64)
    assert values.ndim==1 and np.isfinite(values).all()
    assert len(values)==expected['n']==expected['expected_n'] and not expected['missing_ids']
    plan=source_plan(len(values),seed)
    got=mean_interval(values,plan)
    point=bool(matches_point(got['mean'],expected['mean']))
    intervals={'ci95':[got['lower'],got['upper']]}
    if adjusted:
        ci=mean_interval(values,plan,alpha=0.05/6)
        intervals['ci_adjusted']=[ci['lower'],ci['upper']]
    checks={}
    for key,ci in intervals.items():
        target=expected[key]
        if ci==target:checks[key]=dict(status='MATCH_INDEPENDENT',recomputed=ci,expected=target)
        else:
            alpha=0.05 if key=='ci95' else 0.05/6
            reps=[mean_interval(values,source_plan(len(values),s),alpha=alpha) for s in MC_SEEDS]
            sd=np.std([[x['lower'],x['upper']] for x in reps],axis=0,ddof=1)
            bound=3*math.sqrt(2)*sd;delta=np.abs(np.asarray(ci)-target)
            checks[key]=dict(status='MATCH_WITHIN_MC' if bool(np.all(delta<=bound)) else 'MISMATCH',
                recomputed=ci,expected=target,endpoint_mc_sd=sd.tolist(),
                three_mc_se_tolerance=bound.tolist(),absolute_difference=delta.tolist())
    status='MISMATCH' if not point or any(x['status']=='MISMATCH' for x in checks.values()) else (
        'MATCH_WITHIN_MC' if any(x['status']=='MATCH_WITHIN_MC' for x in checks.values()) else 'MATCH_INDEPENDENT')
    return dict(status=status,point_match=point,recomputed=got,expected_mean=expected['mean'],
                intervals=checks,indices_sha256=hashlib.sha256(plan.astype('<i8').tobytes()).hexdigest())


def scalar_index(rows,ids,arms):
    index={}
    for r in rows:
        key=(r['source_id'],r['arm'],r['aligned'],r['region'])
        assert key not in index and r['source_id'] in ids and r['arm'] in arms
        index[key]=r
    assert len(index)==len(ids)*len(arms)*2*3
    return index


def columns(index,ids,arms,mode,region,metric):
    result={}
    for arm in arms:
        records=[index[(sid,arm,mode=='aligned',region)] for sid in ids]
        result[arm]=np.asarray([r[metric] for r in records],dtype=np.float64)
    for sid in ids:
        support=[index[(sid,a,mode=='aligned',region)]['support'] for a in arms]
        for key in ['reference_start','reference_stop','frames']:
            assert len({x[key] for x in support})==1
    return result


def interval_sign(ci):
    return 'positive' if ci[0]>0 else 'negative' if ci[1]<0 else 'uncertain'


def run_secondary(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    assert np.__version__=='2.1.3'
    study=payload['study'];comparisons=[];decisions={};extra={}
    for block in payload['blocks']:
        expected=block['expected'];ids=expected['source_ids'];seed=20261119
        assert len(ids)==len(set(ids)) and expected['seed']==seed and expected['bootstrap_draws']==10000
        label=block['label'];n=64 if study=='h7' else 16;assert len(ids)==n
        if study=='h7':
            records={r['source_id']:r for r in block['rows']};assert len(records)==64 and set(records)==set(ids)
            distances={};channel_checks=[]
            for region in ['whole','tail']:
                distances[region]={}
                for arm in ['S_off','S_on','P5']:
                    values=[]
                    for sid in ids:
                        score=records[sid]['scores'][region][arm];assert score['error'] is None
                        ch=np.asarray(score['channel_distances'],dtype=np.float64);assert ch.shape==(2,)
                        value=float(np.sqrt(np.mean(ch**2)));values.append(value)
                        channel_checks.append(dict(source_id=sid,region=region,arm=arm,match=bool(matches_point(value,score['distance']))))
                    distances[region][arm]=np.array(values)
                    comparisons.append(dict(block=label,region=region,contrast=arm,kind='per_arm',
                        **compare_vector(values,expected['per_arm'][region][arm],seed)))
            independent={}
            for name,(a,b) in {'S_on_minus_S_off':('S_on','S_off'),'P5_minus_S_off':('P5','S_off'),'S_on_minus_P5':('S_on','P5')}.items():
                for region in ['whole','tail']:
                    check=compare_vector(distances[region][b]-distances[region][a],expected['contrasts'][name][region],seed)
                    comparisons.append(dict(block=label,region=region,contrast=name,kind='improvement',**check))
                    independent[(name,region)]=check
            concordance=[]
            for original in block['concordance']:
                name=original['contrast'];region=original['region'];metric=original['other_metric']
                other=next(x for x in block['primary_verified'] if x['mode']=='raw' and x['contrast']==name and x['region']==region and x['metric']==metric)
                assert other['status'] in ['MATCH_INDEPENDENT','MATCH_WITHIN_MC']
                z=independent[(name,region)];sign=interval_sign(z['intervals']['ci95']['recomputed'])
                other_sign=interval_sign([other['recomputed']['lower'],other['recomputed']['upper']])
                same=sign==other_sign
                result='CONCORDANT_SIGN' if same and sign!='uncertain' else 'UNRESOLVED' if 'uncertain' in [sign,other_sign] else 'DISCORDANT_SIGN'
                concordance.append(dict(contrast=name,region=region,metric=metric,result=result,
                    expected=original['comparison'],match=result==original['comparison'],sign=sign,other_sign=other_sign))
            extra.update(channel_rms_checks=channel_checks,concordance=concordance)
            continue
        arms=['Z1','Z0','R1','R0'] if study=='h4' else ['S_off','S_on']
        index=scalar_index(block['rows'],ids,arms);checks={}
        for mode in ['raw','aligned']:
            for region in ['head','tail','whole']:
                for metric in ['pq','visqol','mel_ssim','kl']:
                    vals=columns(index,ids,arms,mode,region,metric)
                    deltas=h4_contrasts(**{k.lower():v for k,v in vals.items()}) if study=='h4' else {'S_on_minus_S_off':vals['S_on']-vals['S_off']}
                    for name,values in deltas.items():
                        if study=='h4':target=expected['contrasts'][mode][name][region][metric]
                        elif study=='h3':target=expected['contrasts'][label][mode][region][metric]
                        else:target=expected['contrasts'][label][mode][region][metric]
                        check=compare_vector(values,target,seed,adjusted='ci_adjusted' in target)
                        checks[(name,mode,region,metric)]=check
                        comparisons.append(dict(block=label,mode=mode,region=region,metric=metric,contrast=name,**check))
        if study=='h4':
            for name in ['P','C','I']:
                signs=[interval_sign(checks[(name,mode,'tail',metric)]['intervals']['ci_adjusted']['recomputed']) for mode in ['raw','aligned'] for metric in ['pq','visqol']]
                verdict='RESOLVED_POSITIVE' if set(signs)=={'positive'} else 'RESOLVED_NEGATIVE' if set(signs)=={'negative'} else 'UNRESOLVED'
                decisions[name]=dict(independent=verdict,expected=expected['decisions'][name]['verdict'],match=verdict==expected['decisions'][name]['verdict'])
            overall='MECHANISM_SENSITIVITY_DETECTED' if any(v['independent']!='UNRESOLVED' for v in decisions.values()) else 'NO_RESOLVED_MECHANISM'
            extra.update(independent_verdict=overall,verdict_match=overall==expected['verdict'])
        else:
            decisions[label]={}
            for mode in ['raw','aligned']:
                wins=[m for m in ['pq','visqol'] if checks[('S_on_minus_S_off',mode,'tail',m)]['recomputed']['lower']>0]
                ni={m:bool(checks[('S_on_minus_S_off',mode,'whole',m)]['recomputed']['upper']<=0.05 if m=='kl' else
                          checks[('S_on_minus_S_off',mode,'whole',m)]['recomputed']['lower']>={'pq':-0.05,'visqol':-0.02,'mel_ssim':-0.005}[m]) for m in ['pq','visqol','mel_ssim','kl']}
                target=expected['decisions'][label][mode]
                decisions[label][mode]=dict(tail_superiority_endpoints=wins,four_scalar_ni=ni,
                    scalar_gate_match=wins==target['winning_endpoints'] and all(ni[k]==target['whole_noninferiority'][k] for k in ni),
                    null_implied_by_scalar_rules=not wins or not all(ni.values()),full_five_gate_verified=False)
    out=dict(status='COMPLETE_C3_SECONDARY_SCALAR_CHECK',study=study,comparisons=comparisons,decisions=decisions,**extra,
        compute_location='Kaggle',numpy=np.__version__,python=platform.python_version(),
        independent_fad=False,runtime_recomputed=False,structural_alias_verified=False,waveform_metrics_recomputed=False,
        c1_analysis_imported=False,c1_verdict_changed=False,
        limitation='Scalar/decision logic scope only. FAD/runtime/structural/waveform verification not implied; numerical FINDING requires third calculation.')
    dest=Path('c3-secondary');dest.mkdir(exist_ok=True)
    (dest/'result.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=out['status'],study=study,comparisons=len(comparisons))),flush=True)
