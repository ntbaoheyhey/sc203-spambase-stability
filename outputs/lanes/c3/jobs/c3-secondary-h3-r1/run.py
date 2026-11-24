"""Clean-room numerical primitives from prereg prose; execute only on Kaggle.
No SC203/C1 imports. First version precedes any C1 analysis implementation read.
"""
import hashlib
import math
import numpy as np

B = 10000
NI = {"PQ": ("lower", -0.05), "ViSQOL": ("lower", -0.02),
      "Mel-SSIM": ("lower", -0.005), "KL": ("upper", 0.05),
      "FAD": ("upper", 0.02)}
MC_SEEDS = tuple(range(20263200, 20263220))


def source_plan(n, seed, draws=B):
    if n < 2 or draws < 2:
        raise ValueError("Need at least two sources and draws")
    return np.random.default_rng(seed).integers(0, n, size=(draws, n))


def paired_values(candidate, baseline, ids):
    a = np.asarray(candidate, dtype=np.float64)
    b = np.asarray(baseline, dtype=np.float64)
    if a.shape != b.shape or a.ndim != 1 or len(a) != len(ids):
        raise ValueError("One scalar per paired source required")
    if len(set(map(str, ids))) != len(ids):
        raise ValueError("Duplicate source IDs")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Missing/nonfinite source; never available-case")
    return a, b, a-b


def mean_interval(delta, plan, alpha=0.05):
    delta = np.asarray(delta, dtype=np.float64)
    if delta.ndim != 1 or not np.isfinite(delta).all():
        raise ValueError("Invalid source vector")
    means = delta[plan].mean(axis=1)
    lo, hi = np.quantile(means, [alpha/2, 1-alpha/2], method="linear")
    return {"n": len(delta), "mean": float(delta.mean()),
            "lower": float(lo), "upper": float(hi), "draws": len(plan)}


def paired_summary(candidate, baseline, ids, seed, mc=False):
    a, b, d = paired_values(candidate, baseline, ids)
    plan = source_plan(len(ids), seed)
    result = mean_interval(d, plan)
    result.update(seed=seed, candidate_mean=float(a.mean()),
                  baseline_mean=float(b.mean()),
                  source_order_sha256=hashlib.sha256(
                      ("\n".join(map(str, ids))+"\n").encode()).hexdigest(),
                  plan_sha256=hashlib.sha256(plan.astype("<i8").tobytes()).hexdigest())
    if mc:
        intervals = [mean_interval(d, source_plan(len(ids), s)) for s in MC_SEEDS]
        sd = np.std([[r["lower"], r["upper"]] for r in intervals], axis=0, ddof=1)
        result["mc"] = {"seeds": list(MC_SEEDS), "runs": len(MC_SEEDS),
                        "endpoint_sd": sd.tolist(),
                        "independent_difference_se": (math.sqrt(2)*sd).tolist(),
                        "three_se_tolerance": (3*math.sqrt(2)*sd).tolist()}
    return result


def target_or_and_five_ni(target, whole, runtime_complete):
    required_target = ("PQ", "ViSQOL")
    if any(k not in target for k in required_target) or any(k not in whole for k in NI):
        return {"status": "INCOMPLETE", "reason": "Missing required endpoint"}
    if not runtime_complete:
        return {"status": "INCOMPLETE", "reason": "Missing runtime"}
    superiority = any(target[k]["lower"] > 0 for k in required_target)
    gates = {k: (whole[k][side] >= margin if side == "lower"
                 else whole[k][side] <= margin) for k, (side, margin) in NI.items()}
    return {"status": "WIN" if superiority and all(gates.values()) else "NULL",
            "tail_superiority": superiority, "whole_ni": gates}


def bootstrap_t_p(delta, plan):
    d = np.asarray(delta, dtype=np.float64)
    if d.ndim != 1 or len(d) < 2 or not np.isfinite(d).all():
        return {"status": "INCOMPLETE", "p": 1.0}
    sd = float(d.std(ddof=1))
    if sd == 0 or not math.isfinite(sd):
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    z = d[plan]
    s = z.std(axis=1, ddof=1)
    if np.any(s == 0) or not np.isfinite(s).all():
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    observed = float(d.mean()/(sd/math.sqrt(len(d))))
    pivots = (z.mean(axis=1)-d.mean())/(s/math.sqrt(len(d)))
    if not np.isfinite(pivots).all():
        return {"status": "DEGENERATE_NO_TEST", "p": 1.0}
    exceed = int(np.count_nonzero(pivots >= observed))
    return {"status": "COMPLETE", "T": observed, "exceedances": exceed,
            "draws": len(plan), "p": (1+exceed)/(1+len(plan))}


def holm_six(rows):
    """rows in fixed K1+, K2, K3, K5, K7a, K7b order."""
    if [r["claim"] for r in rows] != ["K1+", "K2", "K3", "K5", "K7a", "K7b"]:
        raise ValueError("Wrong prespecified six-claim family/order")
    raw = [min(1.0, 2*min(r["p_PQ"], r["p_ViSQOL"])) for r in rows]
    order = sorted(range(6), key=lambda i: (raw[i], i))
    adjusted = [None]*6
    last = 0.0
    for rank, i in enumerate(order):
        last = max(last, min(1.0, (6-rank)*raw[i]))
        adjusted[i] = last
    return [dict(r, p_claim=raw[i], p_Holm=adjusted[i],
                 target_holm=("TARGET_SUPERIORITY_SURVIVES_HOLM"
                              if adjusted[i] <= 0.05 else "NOT_REJECTED"))
            for i, r in enumerate(rows)]


def h4_contrasts(z1, z0, r1, r0):
    z1, z0, r1, r0 = [np.asarray(x, dtype=np.float64) for x in (z1,z0,r1,r0)]
    if len({x.shape for x in (z1,z0,r1,r0)}) != 1:
        raise ValueError("Factorial source pairing mismatch")
    return {"P": ((r1-z1)+(r0-z0))/2,
            "C": ((z0-z1)+(r0-r1))/2,
            "I": (r0-z0)-(r1-z1)}


def influence(delta, ids):
    """Post-hoc diagnostics only; never a replacement prereg verdict."""
    d = np.asarray(delta, dtype=np.float64)
    n = len(d)
    if n < 3 or not np.isfinite(d).all():
        raise ValueError("Invalid influence vector")
    mean = float(d.mean())
    return {"post_hoc": True, "n": n, "mean": mean,
            "source_sd": float(d.std(ddof=1)),
            "paired_dz": float(mean/d.std(ddof=1)) if d.std(ddof=1) else None,
            "leave_one_out": [{"source_id": str(s), "mean": float((d.sum()-x)/(n-1)),
                               "change": float((mean-x)/(n-1))}
                              for s,x in zip(ids,d)]}


def matches_point(a, b):
    return abs(a-b) <= 1e-9*max(abs(a),abs(b))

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

import base64,gzip
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|h+j1O7lI*|mbu_Sy$c#(w+uH8D%{hDaT%Oj(WDp5Suq6R4NzKL9=HHKdH3(Ey7eELEiJGp0W+b4{-RLgQ@brj`%YVQ6@bT9-e|z;$uYRttzI*k<+w0f=`Qg<+{l|a5dVBuE#amoI|Mkt~^@sQP<;7orxp@8Y;?1jn`tMgCu77?1`r`Y`H+=9bX|+@}JVso#OT%~Bi+Sgzkn|?_PK#Hu;aY84vmCyYru?noinl&It~y?a*IJZ};CEfRoAbL&)8U#H_2zAO6|-80*UOTkhgU8UnXmrz-K!55eAj%qh;)3+>+6pnKE6Ny<@-19&;NptAO&CFy?T9pg{vPve&9#^^uh5h9>o9rd~rT}_+S2u|GvW0{O+!NfAjOZ%MTweuYS6@HNWAHUtYbre0}lZ`wu^#D?aEyy~-bpRPoG~?ML;nJP(!gloI-*XlVR!@#crbf6aO{x9sQb&5u7+Y4X~Ce1m)N>(%8)ywU+J{QU0X9B<RkN_XiYn%eQKY!|;Tc<Zk(yWu_mUd~K<muyWUw7CqwmNUn_wbE1Fy@)w38$aO3^N+vcbG-VOfBPT*>yLl<zkhi3_wQc)`SQbmUBCUuzE65qi}o7EKP*ysAMExvm9z4lorU9X>+lFwwTEuWyNkEq<1@ee$G$0X)@ybw9<ChNJ=ac5Zi=3X*Ho+!5I_&_!}7ZCuKede_#%O|fNwx;4V)GoHc}^d<o9}(5?K}GhMUqYhF{}GE#DE`l8@(?Z%=_|evc2S%^aT^%x~Ipck11Z!Ed8V$<!<!5#5ZprGRy`w5Ba;X2SeVnPYetYVF>mfJa)#SF_1IveIBfUbwcR^=jYos$iD`aVIa5ecEZW4nH!u*o&Lt;|A_VF`e8etQ*0;hDBDfa>Qe}Pes5#9apR?-c-vxRU+btr69tt-MB84T5C+qxEI*ZEMZvEaRaU9U~i?Brl2l^t!9<#_Y%`ze!hNtaVpFNo!HW{M0SIoX_LjIpr76#M8yjJ&dr?yF(qy)mJ^f{?qxl7W-1P2>X3bvU(%=Sjkgq1nkj@ijqAqZDm1v^)w>3@xNLx##Ic;Lf|gneoslUsVb$Q3aknaNREXT%D3BSha*KmHFvz7-r6z-B><t2_x`AU_p9pCvB#1@a8!Va*3sbFw!*QT2EF*Y;tqWEX7S=thiR^U#_VTBzgL`@^o*HgVNrzKy9s>6`bgC_vJ+(aRtw1sabU2pfpugjksY=e8$Doez1p%J*$Wv?ZdC5k@L%j692~Q0kDb_|9|JP#4Q?rCrfB?0Cd^#B3NqcG_XsxgqII&*i$WyD>>RTi<QLoyz<*6B@GPs#*0jy$kPYuGdb04dvTB`#)W8DPxk-^u`dfFUw<EU9}-fzBq?x%r*9CxQz`f2TxpH`^J_2AycCfu}!4O?MfiOt@9?xlgBRk6q-1Dn;2eu@x?fU3AjTJ`jOH0xLzjnR!f_R*q8t)*9N-=B04d^7=bK|e~PT-=I})_UndDFar9be=hBt$>y)sM=~(Kai3@Mam$q;Q?1w--MIK9c%c?j3XzlK|5N9p9|l=-8yOT*>3a@B(`tFOH<8)UCu<Ytd6|2;QnvP11tQ6TQ99KKF3&PXQ1SSy|hxSaf@$)O-zrxG>3H3P8|&?U}Gl@+8cMLScmiL_XUs!FYV36>&p+9*H`zPvHkhtJw7kr-T(Z5fBYlf+g~oPu6W}vuHO7|eR=iq=JpLV_x;s1e)r?W`^)S1mmmN3iS<6d|MlX|ybnL!E#t$_|9ShHAL%OcTQ2tV_di`8-Wp$M*w*h}Y2cjkOAYJ84lj0i=<s5E*vuh4osY#2Hv2TV^8WfShhyX0gJJyg?pXNp<HftlweR0t{KNz2H`njZFR}Js{rUR!`CDB0>HYPuzu@Qp^YP;S#WkOL^~<jxzyEak!>7yV@89uJ-(Uau<Ezn~{_*_n2YmSV7e8T%@l>0E0DKZy5q|oJ`*88`)v!9><LwuIca7JD|2!DmhhKmB<(j|2db|Jt7gzW!cMl$48$a#!IgIqp`N#2N$JfS>{qg<zyNeHZKfgWy>H81o?|ym9i}?8`+>h_yoqv4&^UbIE`|aC0+`*sg_jhOVgfq^dIzz-EOcj<mg0`MXu?ngi!&}bi{a|;rMk<6FyM?-d9I+|DhMRja`}=pRLv(Pt?nN~4$;vIP_#`bqhwG=O%)z~V@)5e9o-v2`_8DIT<FxAOz{lWp^%2H;#(f>Et22=4(F=rThx=b!zXRDB5P+*vGqSc-qI^)Xw=jSDac;Md0{Ay!`xsbnFFXsb4W1)JKVx`84DW1ra1}b7q{CO6;R}!3I$Ve@VnWq-i!YV32h13Iel}kLzK1<&r{$BO<r$zmE1x1O&p_Tu`5&E>uXe3WQZ8W9>WskIoRtl>xkSr`B_TZJjyj>`D!qGWMx@pCLAqI5)>fjagGd>EpYU=z*j2jBK=vVZC?ZS4v-1w*fVCzw{44}E+}DTlhIkpb^>9GPtcgC^ZegR<o80j7+=f$JYP4!#XRNd_FEbU&!Swi-ny!GDH!GG;mX~+6ya8I?u3CNxR=zDX8o_(GMtJohc>nP4N6`N8{_>}vKkjkmF|c_CJgt--%<r5StHA}b=yTt;Mp3K<V4CS=<l6#4Gx)dG3r}p*RtD!b2|3TShI(%-)nTR6c+ag&$!y$*ClF&L^j_ftgL%_N7AuT_;6GgoXxU3$8N^$m<2+*qiIyf62tf-?=vZO5<x}j!>kM3M%@&@_wZ+@95x7m8E2{>IYwC;J?>ZE++{4E58Do_v;#w+@YfO0Y9(B&gf<1VFkAtyiu(5ZY@UctJXjlVovMw~gDH%ua_mQzYii}I=D?A6j+5}ojTEU{pZgVp3Wr2+Gi&9zUtSxj(#(24~f*seOdDn&TH{jxBT;-8m9M6TRFo&=9GDLp8&bb&ew=64TQZYnRv&>eTPpLSnHPIoVspmI`_G%Z#6vn-9N2FJ(Qz~ZdlPyT&s-WG*|Jsy_aV-jq8cE8&E<87@j5P=_tF<JVz&9deX)RjF5g9u;818PcD0gJA0$@9gnY3bA`nmw#kS<oQ*jWYsY?W+NF7B0y>qjIUU|+?XU}pMQ57!P47fOtKYmt{lbhBbOL`C7Rm>mTtyw<kBz;Ii^+#xv+PB0z1v3Eo3Syu(;X4P;7Wdbt5)l~Y7fUR2O0s(g)I@%PMm@+WW1K_;&5O20BfVU)uEBDP(5@Z{*z(i+uxhxQ{3S3w#gLgaPUtr82BVJN!9{V@9O{YeP9<C8l86$di{r#SO{3TMUu`>s}8|J>ak6{%{gNB-;3R`S!y3oA#v2O#5D;}^q$zYX1tP|D^M~e++3J&Fo&2-NV@Prb}3DS5ws&JK{j59~}3uAUI8ti;iLvx)tZ$}!d!*h|sc6+@|LyHaOSe%AEe9c2p>ZK1^i>(IW9LFgvSZ7@z380kS*Mac{b1OE$(0hKxCJ1_?85XC_&wDue6#01%Dlg*P8&HmfPhH9+0%^(~AwG|3ltvn66A`hhqjZZ3&zNa(60NoZc336Q8)9fMbFd|+O2mwzvs5W2_3$;{ftjV6RZC;h$v9}0!R{3<Y>!%X75MJz`2^W{7th-u=k2QJZ_UlOvk&gjJzV;1=J`M4lU{!O_07c*xUb({{<24&$H3aqkd22sR`9RM5fMG5BC{lnuptc@T;5Guj+0lrhKV?fKH0*pt`E_z){J0#)vi{Vm#Sq_T+rB;SaWu2@6P0$R;uBjNfx@W{eA;8H&brrZG9+jg_QlQVt0fdA~#nn6IBI#s&^@iq#Od#)nN5_2)mixqRSSQ%xQM$H8%NNfemj^E}u3j?^1aKoV-z;e5#auwd>^5qU1fayhO<|^rr4s)VxlP{_t0nLjvZM+(K)x(T%IN@ySqC{L@-tsb6Ma9mZQ?WaWe!3t`u&I%i}~?73m&*}-m<>>%@qCf3}1%*jN)X|le$+sj+<E|O1+k#~)J@`Su$h5XI=_--uj=&0au?X&Ry>))=<-(9}`aE$KtyFHjZGuSR1S6YgR`Y`=uRB(Ws4d-><yo4=JVBYNX7gM(<8~B|Z-_u%OA*9>wKvaO64MW9by74NYw>)Yxh3#3v;F6_juj4{oqbV!rbp~fr+6rObP!A%({+PkTb#mzhST?aKocT3;%`@bNllTO@HCc^4GGk82tdi=WbH`&=0PrST!<{rU?{awy#Jt_!aHq=4dn@Hr<K;cByvWOBQunBqwdW*K1qRNd^G+uoSQN~Q6t$iskOj6XoOV@tM(7JY9bX*fE%7q&<XqUU;;g$K@iIG~^eXpMl(5@WI{O7?N*^0BE)?UzaOo_>mzT$Pm&+$c%ez|M04r};EWZFL*CtJ8spyAmgx4Pf@9*wONGHm_+nZ)ALEQw-X*aK}d1*GCFavytBcsU)Lg%0%I6Sp#Gr9AJ!19q`>Kb@OkG6V%H%r>hTXhB`8Vz}TcvJ%H+mEbThFR;{oU>;~CxZAvI6fQfFRa{-)nmRL4hP2Cp}m%h@LLEl4Xw**bg*y>PWKMyMC;K!3vBX36<T<(R%LZ?Z&GJ(h{AW-y*UQotO(x-f$#C_(<bmen!QNilEKcgU8n8X<*aw{h~oxHC7Lyud}(b|;*HD91;Y#V79nfLdqeD98OxL~W=!T}i*9C(JwxX<&BCPOTp8mL3W@c=`BUoELvwYMy-V(sX6#*YZ;G(DtG2%(Un>^y9ARENYPquKQGe0+vGDF}juLI+B)2o+#Hry(ayrM=TH(MO_+4S+CX{f&*oK{lRw>$62<cXNxx-wCvt)S7Y@jpViCc#UoJXh3QLr3<w6RV?N6v8r?Am&_0&}-DqP(RUDQV<lgFw<UN!Lr@GmL&*o*fvjtoH`_VnO-{-b(!y&ZbFTY7}1qz?<x2chbbX>*Wpb@@6~Ooh&Wy&7V(=miM^x5-oGYBbhd9?c>pNU}bO2%Bx5DdZnrqo*xp*5i7fOXFq`8G&5PD*=}jlwlo%kd#!acX&bcM8cej8<&#3#b?;t_CLR?!YAwoP3&oj~=~An%0N!0IpBO3cQu*{bdAmya+f%X@hXXZDkiWS`blXGd{_l%FU%da}c!K2RPkUH-YOV#h)3TN>Oq!aSE39%DP&#R+BV81jH7^-CX}Hokf*W`iYi7sum|q&tZ4$Dd!6oHvQ0Hq-@P$ocYqdNAI2xN`HPZ3OUKI~*wQEW9kapaC|D^%mPQRp3EigiD-9&g=H!5fm+;Yc4TV!MBNM;x+nb)+9N53ir8Mf@~wRrJtFOBXd6ERMgjdyi?+GM=h-gT$R#d{j_NpbNWJzi)QI}GRyka4Yz(^|(#Qay^6(7DM9;~Fdn7RDxG#K&-Rv((03v4(ZCGKe=s$K}ulwib~VHf?wXe(o&CAHLe0jvMx7HomIvDib>H8C?f94nSRB7~EYMpAsAI!uZt5c)Qa01-O`f-ZNr)CUCe$Z1poEAph|1$IxD1zuTk6^P!%p(JjPk)iUXY)SaUp^{9qZiubPG@jRb&Vb{t;_1ZYWwXYA*t<G(&f!A)Wd$>uR<VN+(p=JJjm_p-{P)_sBp}_a{qz7-mXY0Vf_6C|?8^+r?$79AC58VW46rC7uLKm6#c1U=ewS|ok!T*>BDXhXCH@YfbWEk!%6;jMz8r-iZkL#Bba_N*Qch-9Nd4lWj>lZL`0-UtWX+u~rG9=PGv<SAvb38ee8KT%GjEpA;4{bRcrOC<=T?Zovp<6QEm}0!Z$WO(%nzz6{3gPS4>Wq?OsN0&2x4G$2=A580A!KZ|L!t!qF&KGe2tOwu*Jt4438c3do(EGbq;5b-xZh4Ra>6#*9`cBZmGzT=RqABq378n$Zeq!GlZ+QI+db|0w3P84HeM9Q0rjhRedavr3}HB}Hn-T;L&K`{RF*!EQ=nY21H)kPTCo3>A-pMB%wC_W8P;Q32$IcIXVJyrL{?+dp;B9kae%^E_~Tkl;ONws*jlf4HGEoX_-Yr!3nuGQ3mb}228AANv{sL4xVu6(XAieJ$wY-m3(IW|rHo}$*9Gym)Nn|4j<&9)&3L#D+vLrc9uqPHP!Px9;}&B=_6`{(6-p`;`s)bXOw&2IhigY!<c|aQuRq|f?IGjo0Uq3(RQAj^1;6T~BMCci53^{dhX5riRsyIu!M%5N0aCF`vxUCFg_ZEt0lL}J5A3VWv14Yi!O$3D7qyh5kg<wzem(Yn7^aN-cp9!W3AjDXqO#RtyrJ&-4*d)3?7Y3!#;6)lW$n&#_k6Ear1`KKidl@Bg!RUb`c2vJb)k0aTZ6lfj0%$C5+n2agXYQyJc*K}@JI%mZD4P$Q%bHByYmzG>=ho5MS#IaNflsZ&@oKE6duU04bN}N$H7d_MLu4_cY%*f=PNu5z<4E2d4uldQT&XLy~^BT0}RcRoFvAoV>%XNi5JwBLxTC*5dH>iyo~FkFui^Hvw)focgG=tDo_cZ@-Zw_?1qky%(qIzcG{a*kz`!?j*p#{xy&gq-WK9eUmxB*;rO%^@*X-~;$x653=dNHD96nSc}klLWNfNEIVLRJ%UB>sQII?AJ(*V_YlC=0`Z%~fMkXtxBWL;;TnnaNtpBLP=`0MC#|SnuUY;zNk=!Y)UYw10b^MR6j<0rcyd;h(ky4<A%Al1dWbC!ihy5MqQ-}vNR!jgcA$XxG)r?~<Vr39-OC2ZsOE>G>VRfdC9ScbBQ^zoM!)~fjz&*!w448(zIJ2;Fd^pghyZIE{!?mMq@&$1J86Wua<F9WnjysXOz1+JX&&mWmVX!@etwd^@ocfexqs5rJw53xznM#tg$5jHof!7IpZ#=@Vl>)ojQt7Czw=ROsH`_#44Z(}FBd8U23b9q#a&vTsD`LR`o)F#2VC71I-il<lGi;y$sew|pg-t^kH|;omISm>6KS)?W)0{6cN`CXG@Pn!i!=ijaG`|eS8?4pa1WE5zd)wgXjn?j+Hbr0UI{G9jdXG6TARSuDp}jee?<O(l!h?o+$k{s!5_q=6**|r3YA?#=lAO3%y{NAf=j~8*g!LZc!VHZ%P0Xl1H0zw(aB8~Obe2_*&Wo@%EJT`>rV&d`>t6)gT|A#8Gw<4Y6U4k(>HH0OSqq<`vrZ<%H6mM|(8=W8<zM%p^YlysmckkIu)W&NWK7AC>^@)T<v~DRN-cDea>%^8%|@?**Xm6<OsKYqwIRCINJfe&EVjWEXLMZ8IQfaw298P&fT2ZmX|;|WUFl$N_|9N)GZrSS4dm@4XQ;N!tlFZ+P)a>QwL>_W%W@PWTV;X<O&D5i-0z~ou7N4XJTb}YrLo;)H@H(~<Xs-0J|S;*F7+w$@t(STVtl;Ek(Zh|GR-)J##{TenWGy#RPXcLWoKR;n_qPNdfdByI0FO?d#WqE-jyM|B{nu-(;IBIwP`~s?<N3mjwu^*4r2#`2YC~-1;$o*U}(eG)E5SIm&K<=!@DXzaTeaNB>r|JEVV>r&L$=f*NCZqHWB@I_aOWJ;{5IJ_P!TOWhB}I{%Xw%c>5$FT`bIw8vI!=aC+HwmsJKba&=P0fvSL$9X_tD8r{vtEm+cJ3Gkfm=os&;Qq|h5ti&4pSuYC1^`<%MC6<62l;Azm;2qah<GmfiE=+iY0SaC+WLg+zj$O6(#ezR`b|iy!v$IJrqxe*Wda&}|Ox63UaQ=EiTG$fg3tPw~H_TCa*zohT71i)(p32;vGeWqPN=%sB3kB6|W42^{k;7!W6sr^F?#Uq)sRb`te9Z{2gSdxIs7rS3Q^c1#$~_Tra`&MDq{ECS2^qi-s>@~pXRGj^N&};(`($!;7EUV{bK^(vtH%2|iF?tce=~JYAilluOjb?y?y%3s?twY&vS8Uotu98O%{iVvIevsKGIX4z0lSA#XYntVy1X#hdpP=pHTNExUZQQcaQtD{E><Q9R~#-M8gsZ?i{NA;56bkB63g11oj@zs&WkJVJxqO|Y_Cy=z6zQeVpGn>o=r#TKFM7gdu-zs+7SJ`C2fwL!Y;tGL+<TsLVB0nrzg3ucE!C&-DK`kIXI{kpGHfBk&h$E4be@l1w<XTJ7(_6_=z?Pc1&6`-dj`LE)Go<#X45mjJ+YN<OpQvm;`pR>y4EVBi0t!d(YwMqTx5kARB8-XCM#Pj?OIhUL0SzEql+($Rx9GwE47Bg~;WMtU1iaIWIw&(>0lz0P0Q_jzWEb3hGL6-D=-DA12kqilfYD+*eUHYn}=0tcsOUSvxG<CM8KChk3mK&tqW};5v}rj<~jlJs3`MYr}c}7+Yz{&d;pc=9kYgZii0&?6D8|H9lJANC=M2faK-?jg^4B$()eWXX!mPWFsWK*%XnJ=IA|MeUco#N2-^AW)2=+POZS0CkdMBFhh$YjxKO>LBc#sOwaKQS8WW7cC85tXueLQw?xuvijA~dYWS3-YqpAA`Dp*G)?mI;BbtmiU`fkv26$U!iFH7`%jZ+1=3PB+gqb(2p1&P2XGzf+vWIJrY4rWCf4e$=clr9mF|gO~_VDv;R%B}huxcw<D>Wv^3Z^B2&wK!Ak**SzBYRbCWU*>29j58mLvrUjaoy^~ZELjOrm$AfZJ(y|&`#%FM!i=r{V+hV>u9z{X&i!7Ste!hrD5jlM0z`ux7ny42x=)1STRYaR%Y5ot;>Bzy)#+BJYm$?a}?UJQpK1tU#s;RD}i`}>Uj$sz02o~Q1nLS^GP%G)vlsXk)ij{^AbaQad2w0d9zXR5>kBT1AAt3*mqR5?&Cx|GxO-JGUKu>b?RRO${V6*&M@O%**xa-oE#)5c|*@Rr{|U+bk4Xlmp00>!xHh%iqlfONW>}--u3e-vhyyVH$cwYmCoOuo3*Ip&(6BG4A&mh>-(M@_a82Q+QZNDUQ4V;>NG;HI;mXf8Srg&UaBH3le1xgA<!6=s_>veqhu-vS4L?o1a+(Dg2kdnD!c8}m=1|eXOpa%(~EcF6;Ot|bnm0m!d5ybMFZ}H-+S!zt^nlioC!)RV%iL<%2j2IYjj8@>HUV8XBl<aSXpt%VX@l#IHRuOiTtHw<Aw3}H2}QPE_f%+%)4YhePZ5huExpo@}A{<dc3^HnU{E(!^S|c@J+S(#DZa&MKWgn?^-02<-9VBu2~%sGnhF+)gIE+>-sR>5HGWnPE}#hA<LvOLu8R?(iYDETW5v+(3>G(v11d?##VTx8Cbbnyga(QSUx#Y-nH_{bMkhj^4F*2KM~%y=RaJ$9r~PnxOn%&a5pdh`pd=ZkG%UM^zljl<CWm)RSl03==UxJJbN+kyfn1$;2DF$7ZV$<)uynB!*^Ix{H?GZdF#XDKJ_4%24;!icem3lCDU}ccDL;Aa_jGoIzF|2`4evH1>ZFv&YAV!z53z$`s0U>@6Uhv{>}UIzYwBwpylf;T>bFz!(n0Ed~$w&{ulmd*c|X*Lh;|Pu<$sH=+kZa{^sX*m$>IwKi%A$-|*M5b}wIFeE9yu&*$)YaPRZSB2{?olkG?Kusjcy^OO?$qX5MC;o{8?Fyk=m(cH41w>LljP^HOh|B?IHuUD5?r8jWB;*vPO8eqqVz3hfJ$nWw0KMmIM@mIW^SO4;F|KorC@elv^53l}yx4bs;aqmoKBOmxbw}LG`>mUS9!+d?{LfsrYwzoR;@H*Us-;>h4crca{$-bA;47Y{*0%Kj$JNOfN<diL*cOgyEu(f0~*2u^B7Aam2e;O)>zvu0N#!0*>&2sp1J8g=nXIh7lnL+8X`0e8NoD(u$MaFqDT_F3gt5^B%a1dSC`j$cv%c#ex(#miH1ainBsyKUlXf`>$Kb4(?VQGvm!yFGc2oek;8q27`VZtM<-b+UZm3kU{BnMX#3#G6KmhD)lgv7b_o^0{xWw5u_v4rpujLHql^wjC7@>NRr8#=P7vGr0o<sBXvdk**Z-S7LE<DNFlp~0!A(?Cy~lZK_jBN@;(y9cI5WAXKPC2=;Wx6qz!0NZb939bgVK~pADIh=z$RbFaml{;1G4X<BJZA#l%G~lXcu*C+O8`jL>1}V6x(BSAJ;<o8MwDk9plYKf450?%EkTDN3g@Z_$do@~D6~-q~qk+7|r5<itb>)Mzvy)}*y`D5lwKG_h+Cl!%qOf{K*4LP?*bl$v6qLi#)3esV-vg&%Q8v-7@KlY?p#tnoN~6o!mWNwZ*wnal&YCyyy`0s?c3suQ*lE1TL$~T5ovHLJ;ch5iNU)eBV!~7vCWp(o4QBXX^NL@`cfnf(Rn<7Mx#1q(e}_)XpQ8rqMLUQHl2fN^36$Tl?SX*srZaG#3hV1S9X#zVu-|!{zB@OFp?1^qtk2xJ)<WRc4(?nz&^M=UHG#Bpk{Tq%23QI2rG|xj4JHlS%w;il{I1ZV^h^Tc`*5S!7T;L7M{fpi<kY=7EDSH~su$sX?$jw~sbcYX&*God6FbXSc)V8NFK2GUrvo(y)=FYiXWNsR67R-=I-JAM2E{ozb#Q)Tm~5uWz0XeHtAmv07@*tqq={3<KARo4gjq;fO9$bgP)t})eQ@p6YuyAdv9}JpEipJEY_&9AOR8*><+at}Zh8H5tMF5DzNtWE$^Aise{^E1XFd3;-l3L)^L&rPafR86!^l7=fWr9hC(kah@nNymP#B`geV!fp>CMIK%MX{=SNEN8{rTcOJ~Q9p|NMV{{3G7qUoNk%c=Il<-u!ZXdG+z;77jf3{na&o_v6L;%j@@-AOH4=_6}#WpDg?)d**H}AAU{54&VKFesiA76@UKzr^~~e<16uVj|!vs<K)Qtu&3P~W!lY)@nJJZ_JlqcKiTZ#;L7`JF5Lf^)qUNb%Z}>44%a?A%=!O(ym)_ceRL@Q;nU?!mj#VZ#SarrdI^sC<fhnQ{*!4Jj7ve+PtW6(HG5S<yiu~<74vClzG`y94Le~RmGZqjq+7|SnSo5-v`FXNzgimw&SY+lb5d2GO`@vIvl@mJHTD;r42#6J1|{ln`-Y^N6#{*_Sv5z{Dq|JR6hego)M;S>BZB%V1AS)4RpAi?E31XQLhtODV{DR%EJK6?zWNFPUPrE@a3b3RI}g_%G~D44Pvd8Dse^2J1Z8u6W=c^U@pFyZYwreiH<}Ge@6kED8>Wl*lk0=^oAUEe#Jt4MeF<egBN)3GPm<#+JPXWVXzkcnd%|QTW`o5HJ}lnWoS+kLl-*m|Q6CP-n4saHCG@!Q1iZEN0sRg5c^O`L6t=g|e<pB;#6M&H3UfDN#?j3y<6cWuLf~kgC3@wtMk{xDt>OT_GA1Tm0WSmb)h?e;Og`@wLW|rSEvz*KHh^?CXdR}jN78CIT~oEvc^o+zw9ev9HjyiAm(kaU@}{J-gnF0CW{_>N=Xw;VW6q%&zUIymD-b}-obKx`X(R2NVC!a;<4N%tdwGD@BAxXf>8ziX&iYht4tOsr3~44yeCFCYsw_%px<kqEcucf&SM0iN2v)8S*0o4yeH1w_N@sm4Jwxn<CEX+);usTp#-4gi&y@+t1~zWOR#szvuF%Y!#SCAm_E;UxFQ}aLkp%6}h^_JnJR`6cYsj<`jI+SJeww5{$5^1uD$n@vh@qSBU37!_WrgKNJV4eXh;IvlMi3va5n_D^;y?WRaV^;U%b$M!xQCr*z<N<wS+5lvsFg|Bis@?De&?=G<@h%%E>KskjslX*Pqo^H(QyrnVr77CRyK#iy@9!5JFTG9iS0H8#z(wdQs56W0@5nX_YPvkW$eJkJ2nmoYF`<~8xqYC22BNS6~IxaEj}%n9*}cXhwQJ$P_lR*fr>2~A`DE7-P63kFs5HmC)XZd%EZM>od~Gm=jp)v;m<sgjM?-a$hlQm*HkF;;0S{4*aONa%DMOTF2r0}3s5Z+|AY01uM5*}O2tD&afynDINp-gwleXB%8)DgTo^+k<4+9T6X3_>oQ+v2HFJhI`Hcriq}*_^5gWq=!bZ#*s}^u}*M;(PlJTPH-j8m11hBUko(<UmfWaJ7Xx={AXU$>P@O|gVdSY?Gr)3J9$%v7a)rAfo$C8ke-yGOIq<mV^cn>HqB0Pv5?5jL8aG!87LnEd~5-O}`NYb5EA2D$Sb8{osij8=o_5F(iyd_x-+0;Z@2d-^uv}Q$;#aoB3m@BD*&4i`Qg?-S+^0<~pMrLfwULa0!wX5S(Q^!}kI9`Uhad2uCro0ucGeTzdb3c+$!G1=}$zcZgn3CbwrdTvA7Pz&m!gzDi*jq+p^_6JPoCPb=OF5FpVNk@)A)2f8u{18&fNQBVcdhjp*V|@MBU}&H9y6(8Pg?$M*;2tY3b1iyG5K@^iMBAG&q!wJy;S2_FHE<O2KZ$)p3{f2d!X00PGC2ymDxp286YI3#^?k{*gt6kacvGU#Y5c2>fAfy1?YG-Xq?60tA%(&YPkSX3kTH(E6T^9RyG3E`F>lN0x5-VY%R=azAG^Sv|V@xD_WNFrd|ZwuP2uUAM^{E89w7AllA83>85-5J5OV0@F@>pjZIK=I$V|R>rnusfUXHF#1pe%ON_`FpbA@CsfwDe65UmBGn?-$+Hq~uwB-eEemdBG))i(9giN7`YkP>Fv1w;^c3Mi2%oy=A<d$M5@8LaFR*CX+((|$r|5k>cB71w`+3dJj0l7*vmI&z)OY>xR&e9H-CtVcVua;5%6n<o*G1huQf8~p@^d4V6P4T?PnHTF0hQW(MuN9{EAU9X~w9s9{JaZinIA?uH2rI*R;#Xpo5N}C4J8rFYW7<T?$4O__`7y=0uvO1kI`fra&}p36x(Z}><$PMo`Dz!=%fdN(dazR%2ON8USU9uImPRH%gpKE`V*51)nupLNzFQ;8TNKU>@5dHgq6c&{pbR37huBy*8;>Q}->|Vi<{aSLVFh>i9xi=09sQs2K`%f4`sU(zIP%-eU-ppmTuZUNZS7syoqIaI0tT72#*CV!!zP0>XYe-Q){flW4(Asrsn8W_$D_?(9@Onh=0cl=0_OS8*f&~`%m9x)+5w^B+q+86##Ed#G{-2;>DTMScQbm~&z!!GK>3D9mkAqlTlFe4!3=`V4jr8`bc~m~-L@rox~X=EGgc6-0N8a@_hH*wq~qcGgLXPR;)%FY33+H`8TC{vv!6+d%?a57CI?G3Va0YG5pr*xrpn^4zCu{PDIHr~rsG!PadeDb@3~;+zDxI2J5(#X#XU&KL;GEBwm@2KWVZ(Iso(>2GJ9BC9l+m!kC$Q9cq}7ZeMZ}5t}>h-Wf-IAl#>}rjDFWGcgD>EN2jpnQ-`@0chuZDYk);Zr27}K;XS&1dOCTJEH9t>HRs&S!4{i7$jYEzZBSWN*=E7VGPwxcTjpd$cU>R6TT;n|RhK#R*RCm#SIK68w@)Q<RcE>^E3{u8)LkK;h(f;F1@dAXIhi!!#<3JK-f$PF7{;o-8+Kf)<1x9Q;?$^&As6=2u(jd4F@4O8Hg+b;U@sc`t@^li=39WzN3EC-0=Z=C%KVJullt2swxg4R!?n+1{I7qzI)8Wh`ol5A*YEa7@?0UaU_b^0heqs^`aa;t*@d&D^cu>CgOQ!nFY+!cy@+RX_Ukv3h5Eji2X(WNWMe4VhIG{!D*8sdZ(%>kI_oMXLw;O|E&)v?dUsGSoOsV28A}7k8!Lo)LkSpc#3{@)&mo&}46HJ&0nv3+>Nf{Cwbx<VUk=jQM*w#>Y`o^qQ8#4`2!F*yjMBfj;xD^Q8;bGg*#R#9%o9x)JPTDN%&C~x=hmU)s?K{QRCYOWYrQiOc3hzg^Y6*h1lV+o)b$~|4u<xAPiJ25^4TnmCnHTQp6thYhzrk2T6#MoX&_l7*?f%6Jx6WRqY8(A3P+x0(G?>7teF@~M*N#;dIIk4g=e#4Ftrv=HHPi=oH8|(a<#bwj5nW<Sy&Go#yaYGBCJ2DbeuZVUF*xBy9bz0Pd@Jf=EY3N&f%n->e|JuPLB}^=a$YrU*Y?N-Ew9p?6i$cx3jIQXUH&rc!j3BCG`wO_Eckk)fO>V&-hK=i04^pHZ(F6mRI&@1rv|FqqNH2>$Nw_@<Ne~t2Ihzxkozd=cRK#RZxX;>>><T>d@VOBAu0)jz`j2DmzYr%tMA&8e{1!O;z!0&tj_sb}h<T?-N)0dF7l>PF3f0!$=n1&bDEq*fZw#%XU_E7+=a6rA5XB?b1QqHNrS#a&<tzpm3H)V0*7{&L?ZErr1e2;VWjH@s;Nd?8my;%}4@7Ob9zqm(p?sva`zxQ*)B~?Fi$_;+0vZ`r#Te_QzoSyL<B03H9&xRvOE#Z(Kmwti2U%tv)>@<iv}jM^UVFc7PS*{N?c>VX#F*VaZvzw6N7<yxIH>*dqR{cecuaX->CksW9Prp;4>WV7o(?NoK#^>1(`3W2-AB4lu;Edek?R*3mPwb%7O|P1AI8s8NCJI(*G|ymZYzoD{b3VFL8+IU+o0ZS3-o-5O$jb!dOZPIc{z!`4IRl5rO^{ygh;)xLzuLD_&vd^#&Zs#vquj+vaTMp-%-X(N}aMq^<i{$XBTHCsE%>mc&MxmlbpH-&vki9Zo`KQks=mS~;*%IXAm7Lu|z&JmRdt0AD<y|T^hn8`B&?~kpbQ&*4rv$nHq&%oppoNq5Y6VT*xurBAsRS}z#xr3(XnYAGC?wrgH9gj_Wl<or`EILQ8!`<pxSAg>#**<wGz6ZJ&^W{UU1ia;t-XHF77oyH=Yj#_)p~>(kv^i<g*{7CMITm`3t_<uAg}ceSJe3%%u=%7Gyu;FayI+Ajv=>_i8;}|eDQiOGHg;?&rMj#R?p=YOrUJj(1^A+gvonin1omQU{b2?lI_}g4tA~R<X7JXBkyr`;x=UL*+FKIdHyrL!3=E!DZA#)Qu-<-5-sY`Cs)M;<$s_W10~1tb`9&^G?#2d>l|M(C*N!^2?0MK<lwvS6ZvdvE)9z?+oKvJ1pS8gguTm5Cizil&4jwgq@0>JAwJjWaw?a@iE3iSV%pzgyB)92!q}DhBN$Q-XOJS?w)(q~L-_@hyBAhBn@EQ`e*S<oSw=}-HF&jQua5z_6Kn=HDeK`$VgqmC79WzgJoG4^~I4j$7v5UB`0N-^~FV<Y1-aTA@&}xTAJh8-Bd2|t3*+*xRNzyoyz1Dd&1l}*lZ<HQ|?RRuc&mt^wV@7umuj>Q$o6>WW<@wzV{64OL(IuY=Xb^Pm%?nFqI=tGc9XHVMQ6@>@3{oGMTZs6`f(s`S0_x(ug-NUr=x;#K%kb8G>;UifjNroV;OPXb|9jRpC2446o-Z!OKPbtPtt&evbjCOp8xRLesF;lZLSk!=SD&7M-UHN&^z7J%nQxD8`V?j6W=gd<I$y-*TevVHSbH(zXW<MMSbQ)8c%ek*#bMr(ezpz(Yf)th#1vR7%Au1t)I9Il19i*<Kw5I`X=4TL(ge0Fg|&0-<?-G1^U3Jvt6e@X@^j%>Bx5LJ7M(m0G^~6+&H;}ax~MhF&XF8rey(f>?+x!qJywVF*3@(9M)9mbtj!`<HENT4N@a>T)<bQT#Tb1O;Rr@Xpq)Dh&K^ZLv^b0CCIH`DBf#w;fdBW!pD*73a6F;%@~1uYe59N~%a$C?P_$2~+e&oopGTP<)XmMb98MK<R6HT<JX7iP4h{cxZIEuaN1lW+ADRP5;lWPaqrzk2mUEEVTezoZ4o|$}<pLJKuI$QVVfL3;8^~LlzXC$WhR5Wp?o(X_ZzxK|_I~)9!>hm%{*SP0NaUzOl?CU<m`2YgEqlH+ylYX-(wB(24c9*-o8_rZ10><*vJ)xu3CbiKSrX{UQA-F>*kl!+2?-~EPq~@>V3^DS)OBUJeoJb`+FqvSaOw9P>Q86wgyb{AjJpgn<+xZj?3ng=0iqDo^U=^HGX}>Obl#)ph@CrD#t<hd5NpwGWjKF*cD@JQWeYyS_Vxvy4crce%c1TmHFRRb?D^2mJ}GBE?w`k=Kj45`IB9Fd(FuLUt-O=`<prek9&<i5<-A9nmnUNZT^m|(*`yaSD_Y{Hzl-oBP(0akJYk<BT?KEq8>l?M=xkTKGK9C32MsVAbW(9_xwDFL-0jxwzF;$4BGwtgf??dzV$8^`)WU9j-LV4Vh0$G2sJSeQW-XtOH9r~Nq$GlS!(Nxuo`|4jcDs~g(cJ5B4#bhbGto>hxH~Vq>bhWEiDuSEvGTHJelp4&2u(!T(O<hwi8%peiMeKGp;<MSn`4U|b-V;M_u!t)!FDRSE|6bPFzX|^c~LOymrU7FDCMHntWQhN`cNh+%eizGmOSo*p9>P!QOF9c&55M}uL*)#j|;_FpB6DaOE_F3!upxflz;g5V}P%(-|eC1c@&aWC%4T^NBy?iQ17c<XSwT?#2h%PLsV)s!@UCI4EC*sox^h12IzM6GRsetlUT5;j(cv^GxqW65%Z3SfR9_la59YljOL93Wp!-fECp{%<q0ng@`ieMWF1-=w$j-idIBqle>ZP)!}XzQ6Wf$xZ;eqkuqWs_!`Z4U78<F2V^F`IQr6!xl4ZzTIVR&ebZZ}%2=@7jt_}}*5~@(VX{_wTpP9rR$;XYI!F>*EGalj=&cTZ|GS*6;7dFqiBiMxN%3%GLd<-**MLu>neN=Qgg|F~zDB~|T$R>9V%&9X<#s_J~lpLW@aIjo9U>Y;BwBaI?vSOjy_hnIjPD0k-g6*>TF2$Dd0``p1I+Ij;RfTtBQ(DGm+ZgFsjAVeHhvucx#i`zXRP3ujwhohg0QL(=<vp}~T1t5jEH5i62wNe%>})n;<szC#@r!^KX2Y|@+Q?ya<t;74UDh_x4STSz4B~Cc<nF<7lmjnMWpYNh(v~YsD(BgC)&fF1d9<;v67~`=EJo;1TrUjnYUHxrBbV#v<#K(pT&7C{4y}EX#5|~FZl$rHmaS&(qTa-Os+PSc%vc%hS{JBm5zF;aVdZ79T%T;gl0_QF1NTXfoXXh^j=#M?%OK{!j!j2*+>4ZT3ob1iPlsM4esQ%@v22fH=4G+`Wb<|SE*;ibS*<M-a;_Zy>z`(2=@B^xmPJ$e#8qXYm04Q?Y1N^zK-)(MXR;Z~6yd|Qqa5|eA^g`LaNqX8^3jQ|rCKjCIH>KRwl_nccugJ!co~%oHTuX>Ih2&~3tJtOTMj7)Gm(eMDYKS0b99|~8rW^wF$0_H-AOLnLI;*fhYo|Yo~wg*ODdUZ=t;)RsgPQ*R^x#JyLp3rr@f!S<M<6nxGZJBeRDj&;+z%uhhI2o1@|f^5k~x+M<W`B#wAZXjMpeE<ZHna&Ic{j)U0qYu!nNM`-p)9EKU!$2mY09b(nrr29CB|*r$@qX{?7x?b!Ee&j+!eF;TUFL9uWot3L=aYYM=@SfQPr*+(Qikh9AWkUFj$d1-*3b+pQ&)!vV+JOb3i1%F0VA%&b%M4^h|qQt|N%Nc0hjdq?TebfcCI)`Y{-DNkb7qQ$uYJ4g(c#jt^SMZ5M8vCw?<inN<>H)HBYyt?etByre5MYpUW8>bnp}VDND20R7dn6Q7Df%$+7ARcS`Z4o3M@|hEVi>p77Ot5u4d-e!aJfeV=OZ+*K3xNcSL~uz52EKm4GaUsqdKRzhm0j~V3%dBfWm;=$^c!90M7fgl0QNKKl!X3&=iiSWGw$P`nOA`*d01Jjzhw&)e4d1!3_0?wHfS7>fiDROz+pfPX#s2jnl+Rw@LoQ5(zhD&21)GTSpbsc)o~(hEuq=9!sW9)$CJH57&;;#}`2TXMD`dkH5aTIBr(*_Hyr}eAG!w)Hn~!qH5Cz_tj>>8d(YK1ztup?4`4SE3h#q(_>bO=yvCnI7=^w5-iIHm2h((@|k*Kqg9^Be}b4KExppK#SgJkh_}?sf*pid_Ynd`{4lB<l`#xh=ahv}8LbO*C_>r2u`Z2&d>K@~;t-N#$E+{Y#cUHWt<&mpG_PRzJ5Maf<9s)lDBNlvgq6*AyEd$V<OJ>!tR{`1D;!z~z_w0Y*TBcwdyhriEqwy>^4yW9!py{p!g)|;9ezvujQMsR0q_V2j~pG+`A}$GD*nw(#=1_JpLO8KqW%6>TAo6Cd*Ruz?Y#v%IAYf=;{LD=1Hi^<L7dDw)>OiBO};abJck#&7`S_+_{3E59xz^>6vW0s#{Rg>3w~H7b9|dxR-Ofo+8Veet`!L7<P26>C&XJ4$(-@Tf;;6L?fw~&T$H0ahtoYDrLFl8#E78{Ny4Jnf$A=jPemkO?Hc*M({_&D)PYk=<ipmRWM!#V@t&-XDA{1V+M%Vu1EsGL<t<8NuUa@k#ELYx&uC<h?&@q&1N}4#CBuddu%=hM8eZ<W6G?SfopmA^t`Xe&gia*yF8{j6kms{g6;{V1x*SYw+<^q}DtiLWiU2Bm=q4w$6&@3eQpA}TmklC2wM6Z)Hb}RdP|*tkF4k<i=jvH@fL3K*27pZ(|5WxomR?2;gcRNpco`lN1hX~uwSl}Lh0M7FY%kF(r}0fjEJkHAOpkK-n)g)Yn+TvDEVrA~;IYUfj2)Ii&i>-8yprZ_)|Z>R4c8xT?lwH+Y1C|$`pNmalPLt=wAyemKLHhwuik^TJ23dsc!>&EDoSryB}~C+wlY+|X%U{5<sv+6SoaM%p1DJ<#B+fRY9=T1u%E3`OHQeo(<EjM{9u&<Ddk{jKC6w0xdfafsS05QUDZ|w^4I6(d!Su5-XmadU*NgS7f@s+4>wjM_@r%L43!++mb)P<dzYI7$O@g+WX#UaH%WW}e!hUh+9S%RrkVGU@?w-Kgi$6={>X?4#=R(R|4|z-ZOw^u?`*7VW5ta9H@!nst7}^s!W+`dW<&ZKc-JFCrh1v3ILoKW)w6b+Y6V>EDc&KyYWE2vtAh+Wd+@r}7e;qAdb!@Cm+R;Ca(%L17H7*_`lm(vkz%$y7R+qaE1XY1^q?8(<ur+GQC!4gU7)T-E<dhk#j;#}D#lu%s)SQ8kEQ@+I{O;T8oX7`1)>P!fj%_X9m-^CEC9Mvo%KO0Gu@Ze%k_~xEA%;`#irQ;GKn*NCRLYUXP9UP_Ryt%LK<oTA;xgB$7tgPH)EFu@D+l3sluR^h|Jkk#o-$9_0MLY|Lz`?-(Q@+{oUTZVmT5yOf&Vaz1Po_7Qp+Jrk$vkVXD`slY<1RYQt#}nR?Z@Znu?1LO-(z+8K;^7-?zAeiaT9)+VDGJ}+QruzG~B2kWYl-cnbK&cb)*KDvZY4tG^sWkcQNUYs!M$~Bf@h3)OzsIwoz=QuAdY=hye!ul&#`!TKI@eMEP(rG@}P}_9Uaq^UBg0&0}d1AR=D;CKKn3@k~&>2|USZm+`ZCyw8xDFyu0InPjrdrpG@3$oFI-IU8khYa}k7d_M@gGxQ{JFqpnHaX*@Xmt=wFeV7tT7r5kp+>R(Q-oEF|=8*78T2L&0s%kCE$`Z-w*P#IUhlc3&5m5AI2TBX|Pk{F`#~?!HK|uVq#^}QEz+p$Hpb7aiCWG_)O^=L%heOPf}d(!Rh5Wo7j(8TSB})(@+7wSN55zp5yeZ=9NbdSODy^Tz$<rZ>d#=vJ<)r;3=Z<Ta-1EHcXPwW$bb!tg)H11%p;gTS#nwL8MostKqCJ>gr(T#lyOKc*s+m0|s1QxV>CM5A!v&mawOoR`$^t=TY`%!I`~Yhs1yt!@CYyJxnTnMBsW!RzDSMP_|TvE$@`ZpDFn@h-zlM18gr4Up^*n78Ireaxg(#G1f1ssuzuUiMW?k^%s~k&^6W;;Z=K+2O&=IbQE?k%gG1}!*1<XS<sXcOI|XhSuHb!higY?5_^M<FWrrs!S#V6t^wkoj%U=)S>|PSP+T}sR~oC3I9*jnsXN?(VYRSmiwIvSup2HR9L5yzNGo$Zg+|XBYmA@;W+OOD!ba&kVehSe=NU82`k=0riCk+%dP_sFu~ML$6}zezZ<9>C2K5z;WG!ami7?TY_(u;o%%hxI!Y=BOjYAZ2B`ANznI+ZZODhY(q;)dSV)%Jlm~{9%Poit7aGgps6^TAchX=;ihv6C1=8?%c2nq){dX`cAlGWn9c<^Wn3M_1$@UDWbVHL~y0@~{5vVES8cAR00EoG?6?^33-&%xLRcXtlA)iwk@pu>x6AN3+E%oAV(QLLQsSSQ-gI>ltsntv;4PZ7So@N5ucX$2e|o*Ba1nIy-v`cRtLa>8C=_ip37T?M3`quj28UnK&Enaw+14C*~#eVY1uk616}?X|*^VTHn;)-qXX5h-)oRj^+N1DbeR9m}rHgDdRKjeTRy)(P{Lv^9s4w5-@pU8kF{JNtITfuGwPVV)gUR`~ZOQGHC%P-4}E&3cvwC%g#4yRJSlU46C7>U(6hv5hk}=438!*o>^5qdAXye7D}5^AzxLbaa^93L~A#G3uQ&Qrarv-k`3omf{xdE$TB_%^BNswl2YArp}tE1fTb@oQ4JmPje<pcrJ{&DJePw_;BqpUB3VIZ&&B<E?<8*#`pT&9<Dx~iPE@I*teZ69UeMl!uE?bkX@*<>g2e%RcGt(Va%&rTPLEMO{<Q|<jDdfEYl*VC5S1^iW+lt%blx4<xIQp0uNahT%}bYyrp#N;NHnTb!?aQ5TxwK;tXC4^Ur0J&eI{AS(zvVJ9HhGenr)6&!C#yOf@fUvi9Un7S`EBsz4xvNFTOTP%e``wX<E?sP8C9Sn*rxs#Ni|N?6w+m-RlmtdEe(_GI5EN@v}$G-rt8LE~*OUovm9ZCZ?)R1Q87`+&fRnPj_4l%G{4+q0--ovUPhMgwLhywp@RV?UMtpaC-*x|a@YYw2w~V~%};OV<D=LvZIyLAytrPfQ-~Vdmv-N*3&-<j&Yb`wYSWkXqVm8=VF6$f#?2G*ve4SS7$)%815ZY4B7ap(@KkAEse5FWK0jCEF-W(K@)7G36m#tqavEFM;Z6<gpG-(~rrR!>d21ke}Z9jCs!v?{p|Ndr&#m0P;i4N<s~nF&leh!hE+J`a!fc;<^qt4!N%jntYCpzX0RPZXI-NOf%(SK5oFa3)EKXsMk067%x#O1XOSttP$at)W*xUdj#w~^0<FV2_ak+Wx4jy3g!W1vkqB0%9)=7gWs_-j6aRNzq@KbZor}r1D`cu8LmC1zxO@4>_1%ov`3DQdh$D4FEGmyUeCjoC>)$2+zNt|=I#tNu;m)Fa@hB<EHzDfaWpqPMNn#Eb~A7*4~7^E1u=7=JN()7iMg`NPOpU_46Ktin(LOvqiA4@gR#}np_l&yP58Tdi2=9jb{BUF@Nwnfl*(z&X)6Hq>q%l~Uzsl>V2BW#R09q_PdC)z&pefb1EgAAIWze|3NF;a0@#u*4fPJtFitUotHZgH)z=5;Iv7}p+mgM?6yPN-{8WJH@UWjK+vn5p;$aeI5TZzGS}!@Cn%;&^D$1coQFDC=KPLq*+U##8;R&d>7oN*(S+Lg`a%ceOGZT7K63D@3@n7?i-8#&;P(QIoTVIBV_Ym<3>EJy)yj<j0K&HaR>rw5&SRyFcb?Bv#j3tVWC|IL;DZ!8hP;To3cvCXCaY~p+Rf*4xemuzFfN_c*I`WT%u=W^o9)WGXJfgb}{)gAWSGx>emcdLJ@5<I;5IgNb4#v{5s=d=%u`RbT2|M=a+F1<Lb#(x5P6cC6&BB&}8rmPDg0X#aICh(f;F@j>5~u(DPx$Bm13goyy&?$%00'))
assert hashlib.sha256(payload_bytes).hexdigest()=='23d8762a12b47a754ff405149b2ee52f0a7ecbdb040dae871e90ccc0b2f2403d'
run_secondary(json.loads(payload_bytes))
