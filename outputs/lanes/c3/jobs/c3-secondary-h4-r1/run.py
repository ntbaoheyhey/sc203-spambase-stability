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
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|hYjYgek>y`;@T(=n&3C51P0ToA9Wk%<?Cu9|Oei1{lCi^whNL{>b<BU?lhq*ERoyL7AsOhcD##{@2D;I>=jOR5^XB6(&)&WN{>7i4{pQ&p_1PECzJB@U`M<q;_M89xmuD|;zrK5k$G^FK{{GF|``efJ^4))aclZ4L-HT_x`OC9+Z@z!~{O+s!7ya$eNM#5czK5K-s9!8=m{&g(l&*w-@o*uV9usBBarhT0_g4vzxYqQ2;&`2YOk-q3|Es9ny#JMHJUzyPU0tVFF%y|yFGms|UU@`hKKs`%p1r&4cirDkM1^1U&71e{-oL&5?yDDXZ~p_o0u6k8@$C7V*Ld{Z`*-~-;w$~vKldMhyt|!#?eG4*|9p)n_^0*w>f!TO_wU}_zy9`NQSf8Ge|`TRYj{|zXP^Hz?q9#Se}4Dwt9O6AW&Fy&d6wS{67oz<{f0d(Z-ePJX#{^m92{TYz4$uuw^@a{W!>tFZ@v~%dhXx6z|VelcZ;_<Zu+;pFT)$`f8+oE+7Enn`{Mt6|8Bze=<#>&Z{L59xAp9A|LGt8`R{-GKYsh{zrJ|(r~7yR{^sT8m*Lgj%dhZzzS{gk{M**|0@mRD?fuJ@(8DkgD83K>Q&z3AkE`<~zAPzTA)Y+cN}`uVJxvA|Ucba5?PUG>nPx+UtI{(D<GuD%4fI})-;0gYtyWGtSOIdI7S8a~NM>t0aQr#m;9yY+oz@oLZiNL8tShmRoLyVILBgBDuh8G6H9Zx-t5IRinQ?G(>FTKrD~ipTq-88FraIre!^?uid;8(#wZ51h<g!Yvj}^9ioZr2pG$ANTgt5R_l71}8@f61ACU|qTR*L-cu(nd1*p~t&mIK>!wzQ*Hg>+D2RYnzk@ul7<{^{7uhOgm4x%+ZlSl+>rs*r%gh>|?M_>yiMe1RtuxTQtnho_(C;Q#pJo0oTMAz?~v#KdZIuLxJp7MnN+He!+CXF+E3#1tTGb%0~Wp6+>`DN;bz1*UFR(L9h$VwuUBF&xilSvw7npoqYR3|M?(t>=4LsXZ1Cma>EgVw1HSD^|`%3O+#5=Qpx}N&0_@)yzH_4;%x3#w6k4a1yrix~aHs6uuw%08v0E3~IxjFEQgSI6x@D-g6rVLZuS;dGHM@v4VDKjXB%{BE;~6amK|YB|t!+ajf}hRN*A9mW}zwVBZA7#J8GI%$L`jcD=lJ8+>P<zM3}y)5eY;iI=y2&`%dPZy?arTchEP*5K*6bdxf$;Dn_HR{+r;AYv@=-|ims?lJEk^X@Tk!()a#<<_VWYB-L#_!AX_IYFdwz*6u-3L0P{)OOA!9G;#~iw%WhJAcv<PPtLsuAvS1*f~8Hr{u)#X^?X`@77E_2k*dS1k@K!`*uW#7Gk0%t<@`>;Zz6Bg#$7Yei@t+Ed0pxf*5Kc`#(sv_Q~;c4r0QhgCC*+-<i^U1J1J)bX99Hcn1NuZNA79)**Q9*hI%9<YAr6df6epph?DsZOq=9te*s7Ep~V+RCHl~L;i`tx7M}NCEqZ9?SiAG?Kg`r<yzp4!JKtqha0t*>tEQ77aWur?cdQzI`2BujTH8{VS_8a*+)(<?l&dI1LDsaN_g0IJZDk75_gctI>;lRTsygOcwSf%$Y!Wn(DJm>hd|DV(P7Vym8Dz=QJ7laM>+N?wmcoY4*2QR+87>Bueq(7i|M9=3o?as91fiFsb>dYm!wy+gO1pp2QtR$fQ%&$-gD3eq8Ql$;&ST{sO1A0w^OG$NToe;Fi>uQj9VNSXw&=HXI-3lL*XNXQL{{N<UNov4T9HQ_>{0tNqk|Ez2L@;eivBnkcTHjq~L&sj41`m<g4|c^#+IBD8o^Pb=1s>2aZG=_kqON=1>7GDyB`&H-uAB6gmTJEt8b<bBqiM$Ir|TQDEmD2pK;TGB2>kcw14)9~|%tF7)qq7kYQ0cNcnhp*M2rER)t1pKd2eOBVroyj()#!fP&t&oF5UoK^6<L9-+K&<Z+#+TooMPRP-UQ1MHCxGRB5gzKE}sqq4<_n-wQofH%qoZ9Ntti{bU76M=E>yUy_%Y!0tPn=oVm(h4mUATK59aENvm&OTsaPInHtn+js4G((VjCPP!5V+Wly|H*yE`t;V(S^;3J%?2aNaHWy`gJx179Vc`KSB8N{V0U5jJ`yQc3)DVDDYHH=s-2-K(EU#-v9q}2~ic0P3=}t(5PDY9efkQQ~U=jVh@6@R|t<lg~4y=Tc-1?>o?e|ftMF69ie0o4!FUogE$0~j*aZPq1$JMIHoWSFl=GX7du%3ub?UIF~iX~_|Qu1j7LEN*wa-P_A$%=Zeu&=S|W!em%duXXFv;roGoen0Zmc(0Px=09afWL|6^KWYgYjqG72ng4@*3}-M04mh_U>7VT}o7-M%+i2Fpo@rxtaXLONLse-7RPAv1OC-LTh~TUW@56W#A)q;}d63+oqO%1v_!77*uG2Q`0yk~=7kSMJoS1mTN+Q8zd&!4z&fAXlm`J9%s1<c?8zx>TP?c1X|pw8D0SlRvSP4i<sO+_akTq6>Rl5^vk0-{NIf#+RdAaB&=sy_E5V+(cF98TAR<(EiXxG}id`<^8v>4+-n5O5;A5IfO>o6tt=Aypn}x&gyI|sAcYC7tym$#z7)$E9q+WErG4Sc2B&+<~)&T9nzqdaZH(F@(&;CBR}5Toi3o>U~%Q3oJ);o-@9gt<r@xyI#3+klAWnGkE6v6^r^M&8w3<+VEQuM5QIX<h7Ftm8`n#5v@zvsO5q2K<paIYjrM&9H~@}Gr(@>2ITrh{695lsJ4!jx;Bn-@ZlJ<khvT$sW}JxfY%IZVAfMqaM~5}Br26ok>y9oQs1o{pOnFW4BXW__ZhgP5EtdK=#}BuY+E>Qp(-S+T?<{dbRwz_M-vB|wu^%$pIr@eOCtg!DuRo(5(kUNq=HWRk;tJL|YBXKv;4nXAv^$h3jp=^Ku+ZnD3XIds;Cl%Vym;6{Mtfn0gFf0J!!F)JMtd7KynZt*u)!lelhKY>!4YQg#14LfcYcU=wqNxHoL|gnAMJs_*@H`<^l%djB_TCkeE_vweM&o435yqm|8lu|JEtA48NLapO<$|=A*sC!D_jens&f2rPW$v;J9vh_+@_><Xf1eP@He2%u>RW#D~u_zwEd$#+Tmr*liI<Uq|jn96fVM{!~)6{UUIZj>)5TIU+MOw@$_bxuA!-kXFBW360{GBf;b^veNwx&>raP3Z03nS0G&o~rg(}91Rnw~Sm93UnZgWuVIMne1SjK^`^)u^Z9NGy^WMk>Gm<S(G1w75zuo<*4rm$Qt-d^mVpRs89*Q#XC}bN$b19bEE=6oQE2WwiqKxpIhkW)V>ud<T8`jGq^flzOcVY<6Ic`t(a5+9tXwOb1sl*S&cOJ?K>c$N_FAay4vGL`UcD!)n7{p16@AeNV?ZAjlffh81JMSs&`+fX=AHUzn@AvW3oi2{{Y_-riPY@Kxi_^thEbw=6Hi259iVx++0uh!2z8O5?92auW$U0P<oqg4@#)owFE<PNc>W25PzW&=E{CMFHKJy4!rnC2|8Xf8rB_7h*p}0CHSZYj}5ErskA)?2WGTa#skR1<c+S)45^>CM8wvlXhIJS<B)};eyve}v77xdNdu+)#)?Ae#VHAQs!hqBor_u799k5Ad`_<@3TXQGgGr?Ur49NVc=b58Twv7@mJA|MLQ`k2q|rO;ec>2lZ)<g@qHGi2GoPd;R>AM)AV@rKQzk~fsi-nAB3M}?Es{>7(d)|<W<1CO=@R=m*1Yljig#GQJB?>D)e&hCAKsWP;SJzPGdvlIBaYjCRzj8;v>d6OJdeo|lN;`wKi+2N3Z4nmoxrYQQ5%#Kx}e&+>`FzP~O5e@HTHtCL7I2IquUPi({H@G`vN)UG5LNa?dmFc~OZwC*YCbM_?M<02l(d_Xdo87qceX^6T`O+#6c+P6g@o@6GzWzftdq<eC#@*6j#dHiJz#2)jt#sAeNiI9+U=)bDvrR(fA(y>N2O$x#+zB}lm+s&|-;UpHDnB&SgN4`)b$vNj7)PKCqCJ;=_nmj&dH0=n-}%AUlJ<hTK0Cmgi{>(xU6EPvuQNMSZ@T8_in(U+%<c|$p@Z5;?F;9w+~V+u);$Whc~U0$!`;`PItekA`jDv(NxaY!Nmvi&hn)2Xw~nCS`qH@Xn_HF9g+%tQpS1_)?xAjR%43IcneM7_4EjbA*|ob9U_Ian*l8mB=(tZAJOm;;<gs@Va(jG6R`!E=><o>@)QR#+J|(heS8)`yI3z}ru0508%BP#Rp_G1-$gbKYnb^mjSH&MQ*_C?F_x6;Ei#d}%wO}+K9l1M7WREJigWfgxv7tP6h+b(odCF%WbdqG<Y5!fdLBeo@56KhoLz3|qLmPKC<b{0<?0`h~3+$ej4>h#yL_#X3S>Km>Y@jj6s16uRW!*-s%P3nXrP0(2O^6>ZHsN=4Bg_xsPnS!j0^o(wj!HYw53voLf$%sw<N?lL&#mOKLmhxvancJm>}eYN)Gs^3Lb?_lK4Cv<)qT{ah}#clu~Ree)F}m<xi41x_wBk4KsWI2R-VO<{RCrG)2>Y+SrW2$<{)gm1COwI|Cq+!;k6-(MfOW4p5JsKxM)iH=n{j6EOr<KJZKY*5ilVC!8CTP@{7CY_wVlCyngpFll@P3Z?Po3nE&%1fB)Nm`KQ1CU%&l3{8Df4Zr{DZul4MAuixLj{nPEscfY!S{ru(kFYbQzfA8MD`Qlf1uU~xk=Kl5jU%j}0cl+(zySrC+_~gyoUrnj<(<krlUcbA4fB&cZ_kVu&;p+SGe%$XK^T#z6fBaGZ_)lMb_*q~5!*Bogzx~ZW{_bD?q2JQmH~(>HivO|cJ-+)>%lrHHcdurTef8q*TfrAzym@td-*5L%Z=O#L^uK-k=KJsP`M==Z-@WOlzW(m}_g{T@_}zzxZ{LEpp8dX?*ng~G_y)i2T`$46_tO$g0TtLEOaq_2zkU1d-TP<L7J7?cX7s<_;6+twvY>b0fA`&+{>oqQ65rtGyv8r`>6?!qJAT^pTUg$U+xN%cd;Hk(_kQ#C_SN0HPoKZM{r0POx39i?*$?9LZ?PC(y}Et>{ErX6&3}D-TZiTQqkaW=@1MWA?UleU(;6ghvQu!W6KF<sjn2o@v+W4NUZC=i=ziSTl!s4KRZ1tB9$4z2Y;iny3uf1@rlk0<FRlyK$q&AWYPK->2yKfND9Inj_QO+_0DpY)3Bn(qv4r{KGd|)hIeq?1;oM9p9cIMYUfo6Q6V5d_CTC%WvwFuo!@DanNIs8n#?c2AoQ3lN8$s&Ya6ZWFk3fI;bZNbx1@TWp_j7>#_`ok_!4P@f#CT+f`ekOp5YMBV+#Nn_VaeT73BFKwXG`yv(;pFbob=sO8Xo^>ne)^LzkmDvPS0zj=LM)cJFk<S7clSSyaIBjT|BRlooN@(7wDO&<MC-!oI!JX1_UtFB|Uc*W_S)Jkw`h_=gcna>xf9V^{{ILdTRttQxle^(oQ0p6LfT=emQ)c@H2Oy$s#kR%FH8v?wpPeU=hGCerkYs@w`HM-o^7a*m>jXd4=TshduJVLU#Vc9(le*&rIdv6<BaHo6$4FIPue$^qj`ZLqfXQ7u(EyN4I9Pq8`#Der-T+ji0s4)4LXEP<LRM9lfd&MGG75PTk(40=h$y9-q8Ds5E*=B-puos6I8cyKG(|G4HZ@8@#-6*}N`V-lNTH<mElue36*hxjW$mtB;ylFI8Xq*a<Py0QC}?_F$XYWuSINd*F4thm%|z&RZj9qpn#sscvJm;N>3O6zAg^AYmRZgK*A@&*K@{&FH-8d1&TS1H7x|6|(cLnm0kt8yC%w&&}So7dprH@L1!^KZNgZ|N9BHU%$Qo_K)xP4Ce)~H7YH-?69d|<_v`gepoCJbr!MU>Y4WgUeOVvJ<zDc@l}~RGhP#-+hygv;qHlJn%Z+lbH>WvU0iT1FRZpLv%GQaW0sCtIlA>M4S30Y>vUCCyCq7_8$h5vwFc~}(RO%bxfUg4AI1nQB2`mmtpMYm+-o%pXW%_TjZs^;os(9Ni0)>!@>(hRNp-T-Pi5qO#xW!J=f5Z;hjdzV_Xqe)Muw~=1EjtnWPvGn+lLHj>?=a}G5Gi_uAc+x#|M5%KF-n2=Q{bAe-a;amvVxYyTieZj!C<NlE6#qgpNnXc8@HtjgR-J@?}C!C>}LckC^$l-c1B-i7^NnmP~kp>D20U&d7b$SKxPo$hszsHz$$1Ra|4+trq8$JT;ophp2^~P_lL_B^K9i#50%3*eOg<$DIKgPl@g>kyl2^yF{Kbvb$SP$di=MWMmpeF}(Xl&Ka5TN}cf99j>nl;>~GfSDHp<<RYu)10g>Y{K=V^Mf6-9G4h<pET}urfUdK<wLY>)-t(2$#>jiF@()llJ5PP|K&3Q~TDSt|JfY;Cqgg$*JEkh_Pn7K4Gt#;brSw#zYr=SYab)!h3mD$WIVXGe&7B`U>{KL^m6Hn&<eViuQuZio)}T(Ai>E|)7s)H5<Xt2mF)~LAM~~+%wa;W^_I7TAz`hGc2Dh_!7f-Hhvf0gvWX|p@s69rKe-a`0coW!Yw+@~sTTqRFdo&IED}QYJ-6P3sW8^)Oe36n>jJtJ>mx?Z~_5|kXOG@tf$=!`;M7QjmQL^?3=6=V(U#<${&57jfeza;e&5)Vh?PU))JE3A5+1ClgW%EltN*N#mFg4B%=BEU8*TySj;$0ih0?69UtGgLo&}R~Hno+kT6XrP)`!t5y@nXq-MG)@+<R2qqWpJ*MC{EX01Sz@(u*1$Wj7~ree1p;))Wc&9DjkFR`ps8+r{$jmERD|dZ$5_aL$m9i9<bJ3`xn5%9J@foK-G9NN7p?x3@-w2$Gdeuv0fptTUN+@q0Z5R;kqc==fo_5)3ugG1j-P{#T{+bSt(GDf~gK%cqW~>`+0h#x22P5Br$g?4YOIzbyX7hIUiydOP=m_ML2!ClDfw$9D&?^5eHSI0J*vbp5CZ#UOi3krF<J<=?xe2t(m0vIP*$bdJi{Wq-oB+=j(9eqPEXK#em;WDstIEsk(?yW`V4LQw;(r&#4ilTp`q(BkF<u(nCeTt&1q7$#j)>{w5IA9n*&3V4>suWhE);JBl*A{Fwm=j}P*$rq{{SyPDn#O>bRJual+s+~$?i^q%5;k*B8`U4uKDod!3HdYDw^vRl6O$mL|w>^W3pR+xa_Lam$bJ6`ZirP$L$y)mMuzM#i3JWWEFXK~<kHY+{wbex1eToRl-%zfB#8auXM$2^p{?-J`O?0J{d>*VQOPH%;#w=Jhv%hG#vdZjeIN2f3IbjpZsif=M6WpGW0i+jS;-J7iYnSlZ{WOj>)R~ZSwyIxKG3ZdQ{QG56RN4qb^@<!SqAhl#@6Ur{rXAYdZv+Kj2?rSQn)%}yM0o`3kuals69laHP-nx!{JbLcgCtfpb4-frlEAGF+Z+id!`xkd7&^~{8|J|M^y==ryQE-intcrN%9d(a=(q(f&kI^acFlLZ*+3b#C6kO#TJ<*d>uME>I^D-P&^>%f$TY=6_;Az&Uob(6n)*R&&SvZ7eComJXMOv_GIeg$NgLz|hgaIn$gu?P=!9JuF==DS9-O`M;dswAPM33d26^W{k?B1aX-0k!__>uA5?ue7sGV?B&w?NFB7R#&T<vrfKK4RWO%@^HW*k8qHV`QJXyPV-be>v5&+cpzR2QqAE9tW*z^gK`Qrjp$W_{w137&SY9FhDDk=`p8fBQo;~O`LlUZ}wn>j#<omT?w8B6Q=C0qT{In-Zk^;sCn1STVUpGYvwf)^Pcm(K4#w2oi9?ecsHNxxl!<N=iv+oXnJ!07sLaE&aiqNF$-sKkMfK(yl1YYD}#A!@eEg(DKOM-#60I_oWiuM-tPv3P5=)^T4b|9yx1Dk&}G8kQcrEayI5WwCGTQ+3yi$+0P~s%d5<iwkCFGt^2PYY2sP!ZVh>+XvWTBdq6*3kCl!evNpwWX#DU)fX6s`VeBdjCd20a-ka7UQI_c_cFziT`hl#Cm!p-VrgOaf`SmyzZp*m`icekV`#&_4st7GO}D{q0AHy&7ibY3Qwbe-e-@Ys(6{C9tTef#SE`MXnm-@Murn3v4#=@Bf7m32EFldd--ty`fisab}>e>Hf-Mq>_Y4?co-)Px?e#%n`$yW|`<0;YwvN%vmo#T*oOV7VOesp1sW6Ej?b<G6un!m9D^qAY;8$F<?SC3=PhGnWlBY?wnS*e7HQz>b~}dH6WVg{0Amay{D02hZAvLU?s8P(p|WRNIrA@@AFun)!Lx&YPg;4U6aXvhyBtUL!s4LFWrNbE#Q(!ZFS<k8LzPpUgQ@qn`1Z=7Mc78?_y*CORaiSc&qr!MrVgHrSg^NpS+2o?QfXjwBcBC4Sa`sp5duEE;ia$lUnCz<YohS3NbtyLet9JMZFo3*@|M?YvHI-cy>_NX~mw^F?-U@3$v#SM=1@89Pf?mW;)<k$SOrZ%{FjuvxBEj|T0AMw%1^3%)j>H%8Dsu`0pB<^$F@4{m5r7h8@|m|7i?Sl{1=&}{r`ltlEHcF%KjxE~qWT{N$dmv_;;4O-r|Y+e^D?~&#;(()c@zJN1HyQQVvsZnFz0~DSxjb%$C4Zs5Tcp7M>Rmav_(I^+^7)ej!?CzoFPrNJ>9O<lyf6RHALpqV}@Ufuh?66egxVC;zvvb#y$WodauwUY-0p3OP3fXxV&6^<SZENNy;AZR><wXPT!()xFe-6ICzR-rdVgB_GPF&xvkcRJCSZ40V+Vei#)kU6T*&T&AgE^9!a?FOTgS@$Icd!uqX(`HeA-rYYKFsg5&Y0?}!dd;14xQ4gW@e4YBC{;09p)q2#tA@?qu>h@@YgFh>y5FvN}sX{)+Mevi;G5NEn8caih&PGSUK#t^$}NQbkM`F70TqgaNexY-U@r~qI-Mfy=?`)X71i&*lQ>6J)V6Db1#nQss)Cp><jiLx8-bDt$?>ogSwSF&06$R2huc1x_>GAb%VY!`sVBy7dW}RVqWJWU5iA^9KFH;oWoO!RQdSQQAYRGDlL4EQK(%P(7X0tIeqWidwcA?ZSB2g^4{~U*UsL1?)BwVF#HJWX|i|+IcM+g>9d?1+*i?~r@+E>9;!#6Q;ft8;(~=czURu#dTWI;+{I7L;63+hHZQ9Hz)6Ix+{u%pTx84&pl}j|P|rc55@3F1#=UFrm9zJ*y|+i+8!vKPF?a8A@3oWn9{0X<YuSDNg}vLG#{51j@fb{<m)DkEb)MAMU@_!)%$Bh__XH=R9vqO@jr!KAZ9<!Jjk_V!g1$XRmYttf+xM3>So@+<2hE5a&lL4(`YqGbUsLZ%-kYNFU4w6s#W!9u`6MLHl4A*XKh|*5-sAcgYhXT#sD?<-e~(zAtFg!|a`V2X;@%Hk({T(cY`9yOdj|d{xi(O@%+)YqSSckuV3_eNPcXXL-B0c+qZHOoS<yV3vpzvEYrIqeYD*8hHlVk~&ru}gT`&jB<JmRz)FTQ=o~36WrqEeJiSyWwo8)$>Pv1yGiG_33lUwpeRrRXbc^A^#Am>eM=XG-P9=Tp2Iq$*hOEwIg;iPsqC=#2&94aHhxXWfx**8sip4kwcHK!*X&J3H@zKYaq!+B%u96eesi#fP-URDEo4KVZrJIj)uDLVS4J?0pMJmcqLY!t(bx>7tn#JhH0A3g8dc@ylsZRxyDa^5qpSIEwLlJ&*jUy*HRTGF*GIS*~%U8(VM{(!?a2dLOJJ&&zdRi;T%t{j0qVAlrp)(CpA3ISn|am_85EVU{gM&F(k$V6BumlO94ierK<1@I;VuRRq?JvGF;dR`wt@9KFQ^t^HTyiRuBW6vw3=RNj(v2|{WSXR$S6`9jB6&_pCGx!-cI!N$0*KzH!GM-U`dz!A1jkq?Px5m$clT;X3^iewJXC4-wC)sqIIH!T5_5_1t3m%|>6awbW3-#2<?xJ~pth|fnO_1`&HS^<fG7p%w%{!PsJl4SK4*~o8yFcB%{rUvfukXLz)0-EN=HRASg1x}n7M&9#M=mc9m<@LAV&<NGcl60ti3T3dfejKpcJrzr-7X>fO;0Sv8CfdBbXI#5PA-#S&aVL7iVfe4ui;%EqdcL`BBY_jr#D1T3i8(G4rIgX;e$=)^+jD;lJ+5a?qtMmnW%S+!o}xC>^M9_O1y%{>CCQ2g?F>Xf~#faT_vxdls7&LW__Hzhm==G%6mZhA}d!ZR@o~xT^6(q=+l?9Y*yveW~w6PGg_9>-Q*7!N?uom^5$lAl^Ef?tuo>{FN0cpH1Xj>Pk6Zx-NI9K)a<%Xfx2{DQqo4oX$<mF@!iGp+IV>v%NwBOtxrx|9V_n%%&Vj2J$?BiFS}Oqgp1{T^l9Kh;$`-fdS3x+g>hFI<S{RI9YZGeA-r72mbogFw?@o_12ljJ6Bc+z%u^Y@UnJ%v)g*?U79aPK9cq-`lWhfCCE1>qn0L9nHeTN4@&;&m<8pb0th`5;S4YcxbonALd%|>Mm@soJc)8OV>x7p<%Zxu|0HLPsV_s&iz)Obpwcu5uyftE;s^SCqnGdrCGXp)YB_l@>cU@6-rS+`L-iEU%n_`c^z@HS?T_&%Mk9V280Xp8eOnyW*CXJC1^91z6V+|`G!}|KoS4(7n``=Gdee>qko~OL59HD9_#k@qU^b@3d1J|W`TKgPQIIPZrCk^)?<#|y78|MfZD^<}|LAqT&2FP$fJ-uMKpi`NF%-ZI+s4obRZL#5$wi;vB%Er58e%Vm$m#!7MDv-Ct$AERJ;vv{th76m*8lwjRk3&k_0^MZkiDTK7BVgV-HeoU9t3y2BEzU$O9u?ldo=E1Oz{>nNtbDjE{pAc+tHVlAMLjxh&dLg9rFP27;N!yiJSaKltnA9FeZ${l>-?G^-C22sto&CL$^280<<BK$`z1{mmJ52Q^wIihLCUaAJwLPrq^xRIoN$BEY);BhRU-?|6I<D1gS$tPS0|PCNb*He?urlm2@B@q@{uNGVI0PKLduyEV$c9O723~8xlFnZ4qj39szBbFR2ICX8ze7>&287K!g5?<WoTtD>#m>5bEym&)>&~OUKCHu%DYltgHqn($r~f(Z7XFPeXY}t`?|l|QYlxL`(0AX6lv9MnpNjY*|SUfppsi~J-Q#X=P0jED(^YUmqDfhBb9QPq0En75g4Z|Nf|q0cuHz;&XT2^Daw<wC-!2`TouL}Q_4M1nKJ|bDJ|j`eMg&hHWd!6%-9SDS}xe?ta5~K6no;RHnQ-iwcuSTuRtm93CbJe<c)`vJNVGU=~YS>_k5jZ!}8El`Aqa8BrRdUYB7sm5Ug7)6dW@kt{xrUJ*d1orMw4~FM>RJwv!Al_^rHP<!;#+C$tO$<xXS6nLRJEW|(WA$sF*XO|J^%%}Hgo0>e(-p=iO&hLhMYNo69?Zs1R`Sxpd7Hw}Q^Tc!MIO?a2eYmmx&P<dmdymhS%*9Y9$lNN~=oE$xz{18)))9?jE6Nf-PmCwrzAga0(iV;Nk3ABmLvxN5W*h!=8&x7_qzs9QViOS35bMo?T*atHkJkLD`Vm+~Ok$cXbF7TXSnmDG9?|^Xj;;UVGJHS3c*M;epTio|BRcBb|NC`a#Srjf!#IkUt=M-e;OBss~Jvw>mP_EDw2-L&tugr3{RXPI61U1#=?l?MQ)@Q0yAagK3R9G)N-4n!?wLc5)4m%EEBp1A68eL76!2W6Ry^exDy+F+RBgCvf!(^d|so?E&y16Wf*@>j|gqUkM#FSVSr_G63bmC^I&S$+UNFSG%M_uA&y<os3b6)OO_@zMRW?#r+bv8IN3t~=^)7c{q3Fc&_MIkd<7Hk)YK80G&l&iw{F<AL5vY!L$$7laisG6G)<7||2)&(hB4-t7F<r7YBB{qyY5u@guoHT{1J@8lgql3GLmDi`1_qg)KqZj7ZqKeX@Xu-;=da9NKR!sz#HjHR4mb-ixKJ&!eS7x|d6U(GvWf&q3UFM}&RuJ|$e4G-qDm*6!nOM!L=pmL#1`g$}?UN^PhG-YdYZJ?~i{<lTSyJG!a^Jd>FIYLc8{BCSqZ{k;Fe`{IovY=+(sx2h<m^`k^48R{667-MkdkQ`!*IzCT%8Fmw_Jwaq9N5p>@!w|7#kV`k}Opo-51*PmDeYi_k`t(x@t%#$93ExreUc^#GGM0nSM#kLqNXWFFkm&>yNw~%7#~hw`-DlWgu^Cda5d<Q(?E@aGj5a0<q%kOuZzRtt+(yEL_lK$2JVEHvG{V9Ip^h3-7L$SD=>vu!oi}oV{&e3e+HPY1EvRyT~g~NV(t9Va9Rh@$mA={pD_>(1KYwuL|UCsbvqy;p+IZEg2byub(inK_T}XMu`(D9&OOz=(gO)KWX=f^7<t59#Ot1k+n12a6(GN;+_wm`!rE?!Nzc2v#$m_1H+HW7|IJqo0eVmC3amXZ%recc~dOoPhV<ecsJ0x7lIe?Z=?oTSwYY;W9IGxIz)!{bf|b*e0Pz&29dmnlrM>7?LY)MNlfjLXS@uV<+R{ssXnf~q`O^Axy(nz?9fyk(=Ae{UKPrlQ^}CXLYmr#=u#@<Fcx~K?K>rAJd=h6fKJXCF>CiU%9!TPoJou;DmS0wdwA@mWA+(*{|3MI{rm4<+?~Mu{N??3d*br)=ye?hqaBCdQ^y(UgCK-uDXA>s?R1pVM#90J-QrSTEDgrCfnV%biR_l;a{y#bhF{Y??sGnOGeFY52tjIqrP~F9sRPmD%Ar2g+khis(RHRl`W0ZkF%eBhFwN18rNn0U2Q`>TmqJU*IzI=Bo7zX34K=`F3Wx;=7cBi6z}@UflC?ARUi7yag5LCelJ)WP9(!IZLGKahiwvz@fZIcZ@WS(ORyj6SEF;i8gHy=MLb_J>_&$(bhGgI^_na`HYXp019Nl<zT+&NL7aZMmD-X#Uc0$$!tB!%cI`DB^ec#0@Y0O5fekNPv2~gg}^h&vU7t`CJ>W!=EwKDad^}JT9-gBQXTQg7T&rBuw$6|J;I{8UvM|1=A5d+`eGwhFxQh@%{-%PQE^eU}*Yh2x<NW`r}8b<SzScCinRga}bOAZ&smotcFr74MTjvk}X4fT_+0pwj&uav2GQN0<W-ngb-D^Kr{>a`N}9;v>3-6X6ET+MWzQ=8FEIppLnv9VNajBI<JHLG*H*kJ2EqEq1H8o}NgSLYO@f@#KB+!Xhy)^4&feJnfHbyw)FRB1A&S$Cwu24u2fq{Ma|T)k`Rl~VPtskg(_8yD4&PSjJm4D$@*hsPRYImUPi@bB;bboch_6LeqQ|L2}Mz08gmtt2{lOABbD0xs{O>cP8l7EISDM#;PnzqTuE_?k6KpLRHVQcO3^&fTazajFvYh#AO$tXP)!OPV#h=>|p6IKD)LiyU1gGnmco%=nBa#duq+3`s;VwjQ$E)h+YuLlIvNMX|ybU}s>9FVk^7i*$ohGBzC4IIN!()XmD}^>Xnplvhv1o7TtcVd6c=ygn-4!^;=rQ{dsg1ymcwbCkXC@QFVQ+O{YerNSoj`BbH>0J<vhms}OdTVrD!ji6TT5rHBLHqIi_^G)}A7N`#@tsa)*Ggj7`O1*pdFBsrS(cJ~|>R5Rf$m=KNjVt7}aq^zxygpLilbbIWqExrXA7W&_=uODQLQ2cH#fa|cOfXWH*|bmZj_lxOasWM4t_tLhUF;RZ1P!=`Rm{UtnXWLyv-7pBET%yx+_&+^4PvoFrh8iuJrGlOds29Jt-Lx~-nH`jS$W&p7Aqv>J+8byR^H>v7t^I^>dM?x;-(3KM<`1-MdD?1cAciU2L3J}owIu08a~{+2Q-14uL|U?@v=ncC1xotYVkV_F2KzXA4^{L!8MF<QUm{*@iJJv2X>dU$jB!}ch}0RW93~dub-4Ru9Y91lS$x1WzMtD505pt{-eFSe|-Vsw|BQMfBi#~)VHde^JZvrO1n1>bmsGV;VR|Q%`NbA63o;r$Fb=$NB07E3f8`m(CbBayJVd=grl_$PzvWP%Y0&00k)IC26w3eIDmT)&apkSjUL`T0wz6#uNd%cF?Xpza<QnyjJIL1>c(|}w^KCLhh-CiAM<u<oBCwn&Sz5Ro(|~0p0Fm1pFrHxaG6u;?$)};)Qy#t1<qgU&){x18X*cQreU_=?sTz}J6}B16R^5&5HxVi-Wl#ari@%;IA1NsS3%x10ejZ8&3}Zve-7eIiJv?)y5IBsvcCs3gN9G$<wz>dcnuvq@xc*$<J9MFH=H=L&$J1?7Q}x^_C9OYmytee*C#Od137*<%Laur4qRt|q((j)!*0<%Qz{>lI_#v*w;39Kb*D@pPtF+`T~IjMf7T$DC&hb@TCZ7s@A2!4>U(gz#^7B7g&*Uscy#bd-99UrzA6=ZeVT^$iND3EJLg!BjXh1$x*ou{roO2wvqgd+vgZ1mjk!)cGYm0@Wpfv=%w#uSgGUT4><zslgm>A!O4&`j?7k$styPn=t1qh1K->75#tChwOw+tOKS1ZS-5I;k<oGJYd|WN!o0Q$+?J0qG!MZe;-5_BAeNlG9kO$Kcvgu8JVsV_(6p|S|Q2c2ve9x?2v+Uk;tS{m%(9dw0nU-+t=#EHZ88vD1@8MWwkY#+7%!hq|UjqJj3>)yl<9Y$#SQ$)(hxSl!^<2cgqg+|y{EYC1^UyDgl4tT8%DeDVkaX%U*8}wRsBgWXzT?N#xBLuShEaN7P=t*|4ksQSXU=A*??{1EC&?h0t8aX@2BaE3)9c0fTGV%3l4bE@>icIQ?$wcwZXdjGskH|go;F7#z+9b}tK5t*qi>w~K+qH0i0o<se^T+SpMmlP@hv}t!F>Q_xK{+UOP3TLX&-McPt-R%!=H*I15?kgE_tw1*StzW+dr*7+k@U~R^NNj`=a_DD%96j;x<n?(Y}`ATBah9!(kp#(BNQ%BT>fHcVbhATQO`Rxn9J#Ccoie)!<-bs#v6*aKTD1a(8#P1%Jb#(wYl!h%+MZIk)n}k+MI~uE1BXz-d?Dmv1~|N+WTIGhHw^PTxFH;10Y=q1UzixIHnbAfq~rV%&EjR}1(S6?k_$lzv?}RVvHeK~lTWN(6e&6f&(lFq+QvH+8r1q1~gJeE2EchNFBe;GP~k$>;y2=FD$+!b=8RV4*H!onKw*4L${Jge~iF61%RP;hm+8<FaO)_CPlPm87`GHA1`PvK%NfkZn)a0@aS0I~{PoY~%uKnRW(Qb(SF*_c(6SB^}*d71j;8R@aF2#?nl@Q?&zT9NnmP(e}w0N<q$(wG?<BgdEW2aV)qAj+I5v74Yods&)-1Z+FDY+PQkKpxg{qZ@Q3j#Z0{iv{y^jdo=r!IUBikMlKv;_BmCnM36428g6e5x85T)PbTU92jrrfoiMCdX~vr)>s0cdt;ZQOCu{B)x7Xq0q^H414#%D}khRb;Su<YLq)A)3jIROZT~@D^t9Mzw8LHm8tX?To?^)WbrRqIJ`=U7~btTjoq3S$qA{DFxYhTpO_0Uvz_`U?|=hWj6h*N1YzMdK*&Wtp^0<bs6){O<JR!G>QM_7sBV5Nr`NSw@|um~A|M^t8P?d;WErb2B5i(doEyRKd<S?{`fJ6yeOVZC0e-s9D)<?20NeUYrK{aornPBgz-<ZdH0WXaVLT{HtXShKql9CJ0?YExqvv=tAzMy$6+*4a6B3|7uuOf)EAp}bVFZg^Hs!@+vGK^~KJKQCbCJ*{HUHGsU!>a|k!E~_`g)EigTk5AOoPh4Ppc&ss|AHn$V{`~s()&28#rx3q+wWn5}woA`6>Pw046f?VxAY;{Ka!*9UjTTjSOmK^jd*D}q=>=S^(fM6=g}83IoROS}1?MQ(cis#NM(hA@apBZCT3x{2=~}GEE#6@5<N>h5YE+JEgnDbYid~s}XxilS4p2_8ZTiqg#FzFgrl4?*-U4+L;3DpRt<fduI#sk@0mj>v)2n9bT}y9;q&J@Vu~LrS!_(^|={+`miKV+mlXP2LtHrPqN*8yMB}<bjlXUgCa~xF~!+|ElF37G?_RuRtdTT6Q0K-`d(B!;JGKCwC<?{g#7%|Mh?-CVuecY0d7_Y`OVCQW0WD$=&GQED5-lg<LNP6Q+dZiq_r%<nxr1$*k%e5{QVa4jnu-!RJPXi_vEt)*Ms5q%-^yV?t64X--VB(oYXYLN49_g)(l&Q|0><Moj%~}LJls$DEK6FXbO(-~Vt*c$)Xbc6(FuY0AD!kncz5<YUDZNUT-lg<LNP62+dbJ$AN2S+E(tA|;VyadIkfES3E}645%(#|Ab{$xAarrcpk&p85q@x`?x@LmlP+y}3Z;YnRx))Q%=*G0myTcwZKqvH!BUrjY7tU=yE^2}Org4u8GtDzKEsu}wuAo;*&bxx%2sdwAK|dZf_fQyhok9EXSVOBn0_}wk<6qx@yQf7jC#Q}GVrr<Co#S0XdScJXBu!N=I6n?jpC##lvB~j;Zim=OTGxi^rU#oV8ysH~Y#+;6uO*e~EL|20kL=#1Sp-r(a(XpWB)cd)hSllVy{86wOPt(;kFz5d)HO*mZ%jMQdFdLI!^g785?CBks_<@_y!H4FnANArY|3Ke$pQW=&T{!FlUzQBnn(2{jbDzMp^Uwti%h4e)SQ|pb+u$>SDdPSEnLJiX10EJK9!p#+m&Iu6Y~m*`L8*y<tGhm`CMMMU($AY^nkRUi8-$dKJc=d$tfR4cFHui0|m|axCfJi$b*^Vv?}-!fZapPYZS|SfcYXPSNF#et8{SioRfvkmKk;6WF1gVor4!{N7kz~0wA-dyN$X!m^UVuLCf9jDEsW3N2jb0Rnt5}%idK*nK6!oQ`B8Z@lr(KgmQaoV0W3k3Yomel{ZJp8yCuKWj$z87rE<A$Uc>ZE(jUwnN(ozC4*;-+#L)-H$L!ZK7mf&vzphallPqFi=<2i|5ghEh$R<;!+nU4WuMV<uNtE#QRh_t`-zl!c!9AEUaqEH8_Zh^D-Z60@YYc#TIl2<W<AyF+(ayo4jIFeakL5@>*Z;%aO>sr4E3kR_d4YAxG){Oenc*RNk5aE0TPZ#C?Gi@XR<Sbd8#cF9XPIaM$R0a0V`4MJzW{7*D?~kE)9#W9~%iyKZlz^rvW1#AXJ~nm4`tm4LjlHP<$ti7SuX)PR{M{c4vlCk1NCZ$rSVW3}DYI=AUK2AZMErUD|)qB{>U7`-GL1dZs&dq~bWVj3c_|uZ$9gYxNYQyhoPTsF?T2@+DTr>$9i9?3SJRp_nU{@yFKI#yEIK6yBL1bFz#nOr_v?NwaH%d2@<6rRzu_tukss$_d@X4?U0Kl$^02BCsc+n0?010ZR_<uoqN#JT=0*W?qM8rd=~%jAu}%A;U|BB+3Ol15H0==dy&DCP?O(E9UC!`t<OT<JwGjdx|+7qM0R|Q<vmCSm}h6t<%v#%{Z}jCYiNI7jg%xAhK}m{wx0be}QXWn@leQ00'))
assert hashlib.sha256(payload_bytes).hexdigest()=='f1f0d1695a77dc6aef41f8c003a5b1428ddfa789e51471baeab56c67360792b6'
run_secondary(json.loads(payload_bytes))
