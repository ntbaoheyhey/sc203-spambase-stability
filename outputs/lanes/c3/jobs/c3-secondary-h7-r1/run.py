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
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|>dv7Gkb>+W`(0}(d;{BNY%aDb&fwe5G1uU?J(cpA*G=yimXS;hWYXyDxJ-?e-WL0HQWF(i1RTnMWn&B(5BIDk;k8{uY^Q+HaetG|=SKq$+p}u<k>boC5zWevjufF})Kfn6%>bvV7_4Uu!?>>HbfA#54`u6pI{(SxJ%k}$L-~Rd4=a0X9dUyTy<~=|D%BSdJ$od&yLg+r}pIUdhbiP!5E6MAhf-BKy`&vvPHn;qfPl4}xeWj#sKNpMs4qr>vwaT;k?t96Fe`+lU`&w|Jq>}8f<Q${@z2=$^%U^c2wq`%)^)%7e2*D@&ZconJgZkogjrLEi#^o>jtX2B*S8~^v^-n!Iw>*1s+1uv{&Xu%0XKpp~^FhB5Bj4@L=@Tt~g3oBbpyjiDSpAHz%ZDvh|F`_A>$U+t)Yz8&^d-4uAG-(dN?RVzd0RrCCAqkKFxS%ZbJ{!Cm%kTUUbaUMqSs>I4I$^ed^fvglXFVmHcA`N^}6h(X+xd;Q;(@f`^&Xwm+d!V=Y1@%rLAAf*`>NXX$vXZ)9d}DWs|$B%Tsy1alO^$^ZHcQ&s$TnpVNPJ`>wA#Ez4)q6I8$aQ`ala%b_Zv#aI9KT1S*4$yxB;cb(#oAHRJ5^6Bd5x9>k){ZZ%BJN?h=S31c0>gO+?Iluq%_Tz`QKiz!z<?~zp<M-e5wLkvw@yBca;lrzMOS(JnZ`XhS>E`q2n-70j54~3Y<-^SvY{YCq4|Vh5{mr}U&u>5fa20e^zkSv7_gAU)>)ttw*E;bje;0CnAFe{p?|ThbdRgCvny&qI)Smfrebuk8^|S9vZ*13NKiyB)S9(nM#_4Eimtv{Drl2EH_2lnvde$S`cYSHG>d3WXZ#%rUua=yf4sK|z$ZoSf-20nP`t&y+^;cj0{PFY6mz)3KGk*SZ_2m~W`|8*K{7=98Z@>BdZ(jZ7^{X#eH$VREZ(OYGN@ja}ZaJRpTa<le{jCsdNb*j$Z7Ij(bl9sl-K7+!woUu?yZp7D!65${IB8XeFY`XxOV{xRMNXtvHrg*|Fx4nW?BtDW(Am7uLzrBTc*rd8=UvSwJEwag<>H<8sU<n^<rK<kMqOvUw64<|^6W7@a)!UlU(qSlwJ*EX_1(3XHK%gw3Y~X)xKx_1@vhsx7TZoOQ1wh%Pg;6$?K01yLNMJ23MRPCYs&d->#E|Cs&C1N^$;~KTbEl)U6$Nq;6`b4CsCXC^Yy2<SD$`5IfS>)@o#!Z*_0GZSNv5&Kf9KF@<hQpgxa~R^T&3|5jKTw&Fexcp-dh_jQVeX({u(?(U!Ot6=u4VQ^>(<Nr7((`fG97GuGAJQIrHIrcINZwz$8)@hz)5YNS`S$JWc~j&)Z`jXGwDovq83X}5?POP7zVwai{02Z#5S*r@_%?NF8f(h2gXj!(H_RI=t%D@9phGPmcO!bYX8a+pb3)`c2sA{y3))uOcb^w7z9>AWRU^IBqA4xRj9QVy(SFNfSO(oSV|C6ZM)rOs!rt?NJ9v(~&4kG^bKX{k{fAVHDqo4j1LZJ$2=aVhWImT&Ykcg35}?>>II{ye^W-~Dj);luThZ{OeOkAHZ_kF5`?NWbN*v{8{$O7^6Y*s7%%s(gx^iaqJ_d&_6n1*k|@wo+Zv=}>xb{pr)kPp`iH@XL=s9@)gbt7;9sx}3VQR;~s6qF3;%*Qm=?mqyqwswgjKAC(^~W-k7G(dAIxyQEf3t^|2aMc&>oODaGQI`=v-_y)gS)4SMm&)F%G^evsPIdY!&t*@{@EATHtK3#e0@{zT&Jdw_VK5)*f>posz3x`Nxrr4s9?N4rW%uSzFpDro82us?l*DGfif-V>rwB?&cquxzZ?2`0EI$U*bqhrZ>L$SD`Kq$7w#VQh|AQwuJ8`0k#tjXuAsd{aXF1fRf)>faL`rAU~o>Q-bE9(tZT9R(fvTjRPQr492>Q(6}wud3fDEMW4Kj9?i-i3~kE^gVXUWwlJvN3wQ3V-Ahv^!-@{f^hvRi$6?I=R^?jGsL83g}BpI(54BysTzfGW4iewgrV=A&0?|dI{Q@B5##y*?;7t9-!A&D8R~3tX{B&NF_GvXy`+44?^p@hm)L34V<LuUDlOEomSiITe<znvNIW;Hd+@~8*DR&Nx^6d+;=WbZnL5<g|a#n+UK^es12sJ+VvT9MGRKd^`Lm8rK;RN)`t%KZ9RU^dFRTJc@;c+$$fPLSr4o%PupDBsqL$fQ)(P_Wiq;DroFt@Yf=BNQr%BwiB^fvWPSQ3HIEdx8>7%nnSJuy#jVf12|f=7lS0K@mk;XY#k6MB$E+deK3LLWVLJDoN<!Fw<Yj23DjaAO#?s>Cwd>h+E;|{5g8I$!x|DQYqSA3XExH<J_nDxLvb&Nfz2D^kdMd${V=W((<KO_&g{e-C+Hw0$9(e^x`lNb;in5P3S_z2WwEniv_u$ngY>Ogo)@eS!%?3{Xw)M2<&=+cwE=GlD`S#FfT}|5R)D`Q8ShmlYslF@JAOz8eD6=mk%m2vVaT4Ve4%fV8B37Lz0N5_73s=6Q23^TfzdZLYGJ#F$%CZ%2%IzIOi{A8VE3Fn?ZQC^?rY-B_iqIK-!l9Qr7e!SHab$dDJ@uV#4{urNs)FV1sh7jFfUc6vmNdK3iPdP9=wp<!+@_eAUTxMJkn7s6nHuFpxwDM>DRbMbJe&T3MazoEmY^Z)FgXSLI;rk9s6Sa!C!Jz%Yn52)!NBIO$-3jrD}Tvd(X6t$Op;+|J~&K3H+s`e)WT+0^h;fFX;1=;`)bo~LV*R%sN@tPYv*lW=tF8(h+nCWZ6n*R45K9yaal~6eHU_V8H>uc;&S3;I@;hwRACYJc1foLA9NXHy~CL6?h~)HAytKf<je}Ldt0_ykxRha(;6<@V4iSGw{Ip7(AM<n`?Ll{PgR$T;-elGe^xnD6mcnn%b{;RbfxK4WD|<FSa@!qtD?uw16TPbcd+cdwxNlF`!;~AxWGc_s>q_}2fh3)m|$OMqo-*^vbtI7(o!MJ>+-<Lx9yD&vJIWf)MS_XJ;g=SH*RaW5})Xb$?J*tBrpnI6l4(P4C3k@m2Gm{mpGrl0-sRgD@UJ6+Sc^7<6QOU!q~^l^ttHeu@sZY6+Iz+RSv;tQ?hPd)W!K_U9eT&v=C|ZHb`Gd`*eEbCrg+QAUi!CPit2p(i%>2n>UJ`#I2)@38;juQ?DT<<?WMY0(sD?TScFfCdeAsR9)XnY^l5I50}BK)!|DPNa+=|N1XT-G_$W{LpeaMCj|od<s?)d+bPMBm8b2dC@Rov>W$<_r)K_5(ATWoDavtjU9u`Y3H=SNSaXV_94B&W6&bjmdz!2x$S?y2qgScJwR}q5?mBWZAiY>WSWrLQwNS-l^<484&U@(E-l*hg`NW6tLN{eoWEged5By3dVYaYZVXJ<6I(f}}u#9_Z(XFYZ!{f^Wx;z$X^k!8|vUWwQY3ZFzhBdV-{ZRs_za86}rOBX+!U$b-iW$=2gC+_}bY@9;>x0?r9XM>yiO*IpAdw`i?tXn4LC>g<zTQpSXVlJ6z$(_^+)<>IQIj9}x*p%<g!N20Tv?(HejFGY%SK22LN6{(*3NXe^{bJ??{7;)`s5VF^ltj_zKsA2bS8DDbvkbQPrcreZcdtVl~cHQzorOF{xB)>aJuofbpj%4{B4$9YS*VXIy#+eWk}@S%7XiPg?nd5ObNZVbo-&TCj^e53MnZ}ZgdWSt2{A`a)Px0C^x1UA}NdnAvXvc3e_pP=ay7I9LgVXkh=n#0>Dq+vlBJ0tttg^ln5|cDl^;jr|eOonf!r5YEq=>Lr)N!b;jiYsUNJ>ThEShDeA9>dd~?|YNV`B&ox=J(U!|&CV&dW5^b%<R=Na@9>LJ-1u}?AJnTpVo)X*W4^W>zEVXuPl3^fHSKe2Lxg?RNOhOkwb&BboR-UiuofDs{{M4Zwtf#@`ab9WA1j$r#lcJnNR5HEOE&{6IjXJ&2wNxqRq4%b1RxWQ~-yz|Q$Q>z}JnZXlLBBhWy*#!8nMz7}=Yr%IbQe)Y<R%Pt;|;W4&y7+5N2umm7v#7<Ym@QVz3%I>s<KFZ^r(y+ryRDcD*C2gQ^0f8NoVhtGN&RI{kLAqx+b+s?td>&9Je8c)|A6)oEQZoI(xg1y;3Idz<72~dullh+R5N`t47&G_FGfe1JW^7?yf(e&mX6EItQ9h27GSvD$A-#?^YiOjE$aa@Op`D40+?^-rD3wXL?<V%(9Mn^6LjpGBu^Q%2svhZVNY#G)^hItDtMc!>9fh;J(Y*6Kp7s1CvnK99I5^z)aV^u7J`;No=F^CachPrg=}VR5F*6Kp!fdS|e<bU-B#Rh05wiiG)sF>J*%7Z*exe();DiMFmg_7UE$|S&<x!5(?eMZQ$v3>kxz~@=o17p$QwUCE4`iaZ%}TrE=tD>ctg3-{4Ah0KS0J0m+{3!OCm)PGPqx2+nJTA|z5KcU!^QerVpmwuw;OZzAl6lP9tko?ID)FH3x*e1`mxaRxiwgUdx>kG=;mOYZRDChYAf$F8Uz%#D}pwL<ZlcL4O%RtLS0VcSf<!1r`H>z%~uLmykxf>~RjBiG%EWuZ{6xJ4(!Vu0;cPklvO$z7iZ+4BPl7NvHsR=J3h*N$W+<j}eer_=^r*i`j8^lQ2c6?H$s&wIn5uu#jr>jSPqy$m0VQY1-TY7o@xM~ZoCzu-qF%kxAvfgX%f$h<a)Xcj5B)CEv2x*X(eE$e>iI-guZd2*+V&N@H~cT^Tuq_3D+!IUe-m*58#df*X?{FLZYNPRf0Ka4HysnBznD$YzdlDv0aO2-O38iyM5)YY>o9ea9viVG<0%bUdM5`EXnFN*CWHHNiBpE>u6vIDK}xIOlrrm>ulw+t=JbqE75o&ZXhSX7*_m|6$ylBrYa8g~OzQ+`{3&(qS>OWdE!%6NcV;W217F5qww96Av6S#^6Umf37{Dqtgk+fau|v&Y^N=iCiPh>u;~t}I-ZB)6q3r)_T-YK=;P94HBW`Y`8Tf)(i%*s$9r9!`|*748^oa)!ZyVm`~FAFW)@yKkeC<zYf^kE>@KA{2s3`8>V*6+&3(QUlJ=hK(|;EXNfywO<7Xbw0!Lz}K|l)!LzJDVMZPo<ia6D5m!^i-y}}`55LCEbS$;d>+T077qlXM&}{=C2~%KH5pC<3C#dVegfo1>5F^{#S|qaeJ$oGA&Lsyba5pRE`uIXQZ5=S4dtE)^JPmzJ17HVG%&26S~m<vAbSGIy)||H1XU|NFq2tfvNPpqEa;*2601Vt!`sbrqp{NkrBpJgNGp%j4%2_rPCs0!za2;2b?gC$%G(1V3~s#xletuqP2H`@r@^srm?kaUO1*8qZdv8d6BgHS_iHwx6q-Cn5mp&s+q5luCazFmk~z(m)0%<f<XL-AT(d&?l`FbR1y5!_2r*(;C?KDpc(dX%pMXH15vwQ*(2!q-S#%VrtT3Uf=q<Jp0736o7b0-JHs735zDghsbhDMP7Oiw7Eib0G*hbsTTaZIyE=TEXn~fxu{TkN4%a^WI%glRgR1Fqn>-Ibq3b#N36=OUisK1@N-gD#|MG;D*Gz<?|kk$e)kOYcMZg;ya%}#3}DAG+ik2KS(lpj!3Um2Z^>j5Bwj%;=>iaE-tHLlaqbiojTPhPunnlwpdXNjA4#gHmY0_BCzu&Z~wCf6;4K}6QxKcPd#U?#<`9+w+!iLVr`%bOC^GZZq2uYw{lpr+&msZ8Ig3@=8o1e9>v!PFdYFS%%=<6(QL>MjCCpa=(`P@U|GR13>+XN>x<z2_RVWGvQ}?0E!2;1bXclsOO&<16n-26h388R*m{9~E9utv|#X+GI+KxiH(gy^T1Ux&j)N&5Z+m#Jwwfray|i*V{N$@DyQT2w_3qZrg=4RT#=zf}B}IG1WA^OgZkd7OfpUQ97fUkaJL1aQ6A-`Si~8WKU>N>757s2p+2R74@Yr*3f~P>Ymk7+qwoIBVf;#dQF$gobIozbW-oP#l`E|mt<odSVGN%ie&(0B+nopq34<`4U?T4imPXfqF%3G3{=gCUcmVcDwZYc0@gR>e)7X1{VkcsE=Lb`2H<jrYh!iuG9d%3(?xOvH&5}Yk;E4Lte=i-s8%SB4a{W7(AM^3G>EIGxTUih2bYT?DZu8Lw#Q_}QdfHcb6^+l3ImWi6G`hc_U1<w!<H$ilGRx}{gm1bfRhf2M$Xl(^(x&jLGd;@xf{YDniYGr8OmTlq0aBKP7<yE0D@>;G#JQ(FDhUgEy`GvPOTCv5b?8sKF>slJ{Cdb0XN%vpaQD9J929dK!i-kfSjdv5+4C5zGaQs1+FZXUujLqOVV=udIt)TiF)+f+W_?!=-FE7Sq8JCbkk(ZBySE}_1ckTYTN4Y(fC%jrlvrkTcMNK%D2hVjZ2D)<=|)rtf>`!qG+8VS#RI=XgtVf1wTL#80Fd@*#xb_{jH$hXMIMyWCBwo@N{HQ=3AVjz73{|ghGMlw2Kc^g@E^FNP7H=s_M<avz<~x8oXKMSJ8l1vQ990Q=1HWkegp=ik^Hq@!EMRwakSiT8i6`NxK4|Pq58+IDfq*N801#6-2n8FkWGK#pV~I^!9qV^5fXw0$B3;ji_6C+Q%2LJVrYLCV363OJpL6mVy5Af#2qIgrd_1tE5$++~%B5;W{FRXpN@C5>*hg1lT+jd=3y${0^~%PP|URlLGl%&7G$OUa_oB^MmQy5|)5+U~Y;oXbteeQ=LwkvVtONO>(xd3@t{k{Z%rl%PlV`&k>;0O1SufG~4}Sibx><zpRU;uPYKXN6?9M%C-y2v}7Q9FWx{R4;O3>9ALXfMhsIS)1vK`4oJ9Ax=S`r(+B53K0}*D>}80p+1G&Q%2bV&_J*|!29_!S+Sf-1fHrDb$U(?87rIKbuR*R#AG02ns2SaedatA`WQYU6pYpEaZEVfvRi99zguZ||(7ZIf*J4fKv@5gF0jYgdp=5A|N~tcUK0ho1t%*W-<CQp63*|*4$yWr|tOGfy#6h<J?4AZfovZ~fIWYrvN;{Sr0sIs=8wOW&!=-^A(@)d-V-V4Awt0KpZ;9@9p$=?N!PC{RjHs-KFJ!8K9Y9w1qpBS&0010`2J?J7oGejqUgs<wMsF*bn^u+IS6Dqj-YJT5m;;x8pDde^loGy%;(Ay?mB|5S@{EhNA;MLm4^tXZ361V#@An^gqGp8=9ps!pK$+#z+by_x1iDgM#XJj_0u`p|15Zu1%dH$`kTzyUD_WaCX?oCcQ7GAP2FkAdZ1YuatQa=7T1Ro6LIY*lD_wKo`U4bQ&Q_(R0}^9=L?3G9bKC`;moryXn+xM={eVBwBX?d0gobg@sGvu|w5om&)M=cb&r|^6*i{@(k85#Ar&-?JT7q%V3B^6t0LDK<;xsue5@;gi>J(Dk=8cxXP=0gFzSrUCtwj|EQ<1}b0?-C<g+bgF=-fJR47gM=-F<zqm>7>I&$Ri$>2g?gUEzDDtU*e)>~pjtZ(@oh4GN+P!sP@z_@hc(GCglh!!|O=UDs_^##Kn6VLa+}G;EH6C^h4v<>Gnh%paIb_ndgj&~2G6rLVoj7uww=aHXEq2iK51U*ejgpyb?iJzmD%jW5e$jl5zwmBm(Gi?_bi09dFC5vq$EFqpX)0Ya3EAp`0o+g_Kf&RU=HJ#LV}8Ni%U8q+HV#@Kz}VLi0zS4uBwMOc8bg=w{QxOGOeN|CM7>ru+d;P&h`H@OGqOpLW>sXFsTJC7h7svCUf#`ItZ;{~%wpWNqeU}qr2=`f*S&jEr{0hXr+Gg!0IEU^Cv%H?4%f8gld)plk2Z@Ih~s$atzo)?hseKXj!OzGR%5O$q@8J;A*Wdq9RJ7}3Me1+=J!;O1T$)F8@KRtvTv(U1&(Y>;Vtgs65BtuIwBQ{7LWPeJN6YWGsf1UuGCxVAs0e;^DmN%1Dz$ek@&<`>Rxs^oT(imb$(;X-fG_qKVY2*=yP`=S-SHL6JTgGrYFd*8RjHS2P348F}K}QM_=k*59fU$L1TI;!uChTc?%Ihg=V0h=@(eGP6>RrVesx2AP0-HfxOY)AsQnOCakZq&Fx}yv<gN>_w2i-wtBdSe-hZRMfjrXK4up8G#<71Gc05sJDhL&c_HAJTh(B(bDnx-=>ayJ+_;MlNQ4rO#2QTuC?bnr869sMbIaqVjX0+mGBpi_q&6z$+@j=G@q1brU0s&@lw5BwjUlUrI5Y8?rJ3uV-UrYlhp%qLW;rjsU;J00%Ylf`Ol>5mW%@^I^T4=R7q5@y(atc>~aq{xAGeV3bW+^U2MwBgp0E%<O!JFn}nv;pWOnfFm7iW`XYld!b?0tn^4!1dS2);G$)^qLh+4xlceeS_Ug2C1Ed*XZKZ$*x9K&78^dMTp57xMHsH!F&LmH@bH!F!GR|P_m(s?#$iYmBn<ylB_Gd8{3-=6NaKtLpNXCF^0xmL$@p<uUs481S9YyxRBgv_EK?8G*W8$x;j||hDDF+I+dne4-@vCf05fKb05L9f%a46A*BhvKMXUt)fd?1<LSxp4lwFNG!KMRFE|3g8y3fFSiqNh&<GX4H17o0L?WkS4seA!73N?gjo9(@Ex;ND8hBg6>oN=ZP+$yS1%-%K^WBn0%yZB9wbnGL1V!BxZk~WA^XB{*t0zBLR)-cXfMhEc<84=uA;P4R0Hw@3d1g;3aZ#*d@@r*S$nfdGuw+f|!A(k1rTwre$k`eDY%Sgdq(kR?<*DQoR8F+Q;W)w&Wtn^jxvBHOP55B`dQj5XRkDF0F&X`U70T9uRM;xH%$>q(H#Eyg1Iknp(){SR1(6kq3_KHu@flYDr;#|rGBz670bc34jV#S#C<C=v$QdkZU%{dw(NrdX%4vl8(3%ElwYIz8a4gJ~DPh%M1ky2&wGP2D-Uv75J+zI<(5%Mn$Y9<MH_u0t!7w?zzFQ(#IFNm?zUZJ9%rC$@LUcPjfM%^4=nE9nuYr6-)ukwiq6Db>YOtcB6b6AAi&paVh$7{x7_)0Gis8sos_}X$n_lb1K#3gF>DK5R@Rorzqt=`uRhkZKw3%QtGcn469u;JyF^4#k<59U-hR~ZXO-SVWWWhMXiAEo)9nk}lLK_``S<-0DW+XJ;2wvQ#lrROLOpMnN(2^Id*dAKi^j?{N)4vR`H3{MY-NJxy!hFL|*3G+OLId7}wM<^@mR8&{m~JM|hPj0wXt0mXPDP;%lk~Fa8?IKyTZS=;V4lj?;N8|_;5M(kT6_I)@_Nul+F7!pY9>o;wm%2L<OnAxliiHZj0Qw11zrX{<btN%4<UJALP05I$ZLx(G06*7%n(-twn&A0pe_R}xqX&U3yM(C6y!>`#1mYziOLj{`1(+Tk_`Y;Z4KN+DLf^VcZ>t^0SX#J>y0lTuFH$b6<U)6s=#h^iq=PK^CZOjR5pVRZoS{~{0I0u0IGu79_(^qAd0+4*>j&IQfU^vRECuEn!PH%vf^I5_sClfkFg&nfgdsQeJcXCt1{nWHyUPBg*gncIO_BbNQhzOx0U%0r$}R}p@9IHE*UF?b<}>3ONPXJy5W>E8w>UTGVJWab)A49=h>36>?AOoc0@jFcrgVId4+NgmXwL<MCzKS%=QF)4I#Tt(E`^>tI5H`Mu}KHPWSpCu42xj7_Al%u=$aw05DL#gz8CLU5j<xfsJ`AVo)ZaF9a7ybd)jU<e{epAYYh~7oz+0di|47N><wHBUVBzKgI&MhVhW}7=p@G@NS=@Cxd6!nmYAbK1uMc)yg3Wa6t@e^XylowybaOaP*wp2(GW(%_qSNTPdKErIs`zSfFgj<Tf|<>?k0jcL54@V^>~_<J`k3+r^8`r6H+<TmWo_5YRn^)u!9bbCWAeYnVZCDr5$tDp^w;l?=(3U{YjSV?K&ZbZ$V9G4pe%p)_ixGBlGE8Vu!u-A>#_yxZ7k>oyVQj6~i-buAs3;(VohPLV2)7>hV`L;yyL86Hu#S+yN^xq7V<aM?yLwVXc4uJCRvpX0#MQ|53?P$zmO^A3n`f)JiA;~L$%RE!T8wTCi-Iv}D4VI(uTt<D~KC5|{558~O#>X+dU>P9G{!Dp2Q&1StNUG}j3RO2<>--Knr#No+~@T#PCbSiB!aWs=h2M%yfgyc;IvV(p*1L3S;X+Ev60~|RmQb=S*^zTfvz-<P$u}z+Nc&8eeXy|~Hj;u@Svcd0DyzwJqf8%zG=6hXg52NL8WlVP+dP>jm)<wAcR#>ZyDA5`;&ZH5On9JlUV56zL#Q9Mj19BM0u5tOVlQZD18Xm0=nqZJh@gA6fre$0vhjn05V5nA`duY5tfCW?u$~3B(+m?6(Y#b2%U}!Lgr(kV#xmTFb?A~9Suymf4&o2R89Ap&KUGPR=U;6YmQ<gWX3b;QP;6Z~I7`LLh8wkc=KB=Ny3MV+w<Jp-gJ#K`(8NRqRjYUoa45O}6nSI%^j6)0t_(1mq!B~8_baN}%yQ^5~tvXx{6`a-{EN}n?b0EtZ`5jUH6vFaYq0@Eq@G`|2Asdq%T0VEwz}n`D0t;L@W6D~p`NqT0XLS~;T`+oHw1-zuYv?)@k<8Ef!J4pUx&%`<MV_a`^bC6BWYn0jI3Fs90m^$~Iz`_D=qe-XT&9MrpFZ^v7QoMuduw$0Rv=%o@nOV}m^mMzy%@9wWN0)rvm0%A4*l(RH{$u=k_9@3XhLV%_eYFH9ki+U9C`(-1-G5Ek;$xF?4S<IA^RDOFTl~wbdNFCmg$JTTEk0DwlXcYGUZkjmLeI((kb0`!U~YP2FV;f#L0Jouk!%g>XNgs<A-$E3pB{U*W+-u-5Tcznw0(A9)T#Sk{lRsP+Z5NAh>O&W86mI)xc$HJk6-gYP+Uq0qF=p?k|%qD>o*zzYzOZ>-`P}ewn7hu^5AA@^NzfECOdMur6|at@ALXQq?3z%2u`m<V>_lYp4^0Z;t@ZuOjUG_-uLyz*%9lD=YK>ze3p<A_F(d?J^9@irEk_3vHUDlG+gB!DMmN&GKRRnlS~UY`L^Sdary_=@>(@DNQ#B9c&>+Sc0CeKM+#4Vysb1`D#!uq6~ptD!fy=2cH1933{sxI8verOBxFo8)%w?_s?6r4Sa14WdyoCX&y&RDyg^#B8PgY%tflUojJcTCAQ7gCrm}pTBqr3Dhe(PsOLKo4cKZNu=-?l_oFqr_femM62G*E(^%u(+<WSs-UIVunFduo)NbJ2C}5QGP(lxmsbs-8P~dqaNFdUL4D~p=iCQiJx*+i%sQBny(u51v*DA9`dO#YK-xR7uQ~g_6a1oZGCC8-7sQqiCc`(LvCFQ4#NI|C{$JvQq*FqlB>ZWf4x*-jmZjG=-Q#DV3Ql>XrS)(0YU_<NWMrcPc+gGyI!9FYBRN5|2jatIACZlep%Dq(S;;iu$^aYXeSmu0v9*J5QL!{nNf*bYWG*)5X?vNf41EYCq3({%vfYh$3<)I}N2j~~_j(~P1P2+h-4}^`Dx=n%AL&cnUuE1Vpbiso{Zq9+cE-|LvCh>j%rW6=?q7=7I1zH-xlmN|v5%ar)cB7?*?oJ-_38fpR%E2$0RMA>F)NK#qD-Q`Ot*#iX+7W8-^Wgbv@dT!<j~EUU1BUNZh@k*-AQk790S4=aL0UU26v$u&OvK@iCI%Lf<dm<N&Tbw}M(Cu&jQ~Cz`JhLj=i&d^o5R9m0A*oAQSKmn03ACtDiu27LAjFlA@n3reTKegDzLT$yt*3$=;{i(;u_t4v<KQKiwH(^LZLmtTid1)H&8(;#6?_nMO=9zJ8)NY2ik}v7qYEx$Yns``AI`k^!R|GT4CT;dl$N6I8qhZ=aKM%LNUelO!nm+(8@Eq<&^`z$jl1EGcduAD0Ga-*yyxIioXx+G)a(-2DGy+uG+hvjuhag3@iPR>K^XEV0`D{5e!a<Z|vn|^~S!4evG4%cDpUw6Lg0mo-U&{p|{#Gzo{3NrmOUx8HV0*pDVMFiBT$n#Trn28I-GCCVP&^hq_sX5f%cVh*pR`TwkwTXq{l%yhjnX8Y649n5*@tNWvQIpO0)n=Jm*9bCgj{?|7hTp*KJR$gqlH!1)4wC1j$_9B&J>G&z`bMJQJJO&HBWqP$E&-{r}cH|%dPtwj{~NJZB2SYyh9nm=R61IGfm5P>?~sL`j#XzJ+V-5b|nQ)pJT4oTX<-(r+{8PsR{h^W*`d?xU@Wn*{@VHtei3Yrj6(&=6a%b<^hEzp=62l_^awW*7Skn@wi$8-iG<&k`+aL$2Z21(~J`4Qp)$OEr0E$lu|8UMCQSF}OPyCE$KIcTp^U-2W^NE@3*8YGxB_Pk?B3`UUtfbd<-oUzOTs@@opM`xaU-x<brz9tOS6x5?yGy8hDP79?-!YQWCN4^EMXT}6*(bY!;Hzqx}oACgCdD{J;9{NFQ23}MTGo>GrCPMuM+&NfMHc#@w04TYYoqb;qT(xMrL%WbG<BEf7IWSnVjs!-r%<2UKk<5&q^H~p!glID|qF;&H2L^8NJM?m4pe;}6N~LDeyBw@D0qnz=o>eL%Bw;QMuyuu$*Cr+%^5gTzo)O$`MZo3{I(0CkQa`B{X^#}obt@q`UA0?negvFA#xLWxYqAd9fs)n2gg2_(P$M7^1AOlvfj^*mz86tUeg@o-nQz!z);UrBRlzJHC3OJHNTDvjVYG?!3`3L-6KD_`pzUC5#*C{(T27{o=JB-{4EM@7W1-|W3kET^D(Yf()YmmV1Mt>)24FA%-I$J)ela52_JmW<pU~9;DZt&heXa%~1B&G-jSt9m3_*Z>$Su!z0HdjD-}OCKT@z<yun7v2k(7o}Pau9l&{6X&!m^+%&DEH~-P>)*4CBV3a~W)Og(?}ID?Mm_1Q&6py||l;xOU@bfO4`PG|H(iRihh%cznR!$c2gSK|{HDnuCHjNkfdeowQ2XDYf%Px5Qk-2zUxfJrYvL79(CfIV*+E0-lZNIrIbhG5ZX$3D@g@qq4%2mC$Wtg7+yCv5Ed)YAC0|HNBMRvlR{#DkB5L1xRs4bq%&?XwIhnJWK-ApygW`y<97#*=95du?vu=?PoSNMCz&$mCng+ZrQ4G5CYz^i!do*h$F>X^o6%ecIr2o{zU;){s{guq_g)1^_`P07r4;M917QRNC9SU%1&jJ!~&8-GS#Mu=95@>$iT-1gmu<X6MZSD2aR`SlwQ$KjW+DkV#%}kCy1mgt<P{^`(VukT_v2Dc*H^GjJhD2(8y&xiH2B)1!q=g2D`6wOSFNJP^IHOQgpHw7FBv(0ci2g$2Qd{q2LpUsjh{&K%!bv=W|1F<wBa9I}rfjh1rePpO%|%i>Uf4!wbtW6Yx4&l;{U*>Zh$ZM_>FAK>A87wD-`X=mHcz8@Iy>0F`0NOnH#baLtgVlFnK*aJuXBBl(Qm!m+A|aV;In5jdEiYrQAv;{w3@DE7^+&9cd%(#WS-bjsEhDcc}*zKlr^R;-ji2)ZDzs88v{8s$1%627dw2h;<MS_n+(z{%4TP&CiPyMmBBzsK;`CfKM*f?pr#L8+TI=FWT`G3e1C3Z^_#XPY2}ZVUHeu>$ZqgNx1`3@-N${yI<qz?XyJ;vR<Ez@kw0^L%(F1XEv1^6PO=nXyT^0bRs{Yp7+a+;(x!6KheRWwMZx>;ZZQ5})QftQX8`4469=VwlvI9lbEi6&gF|%2bcn0c`4B)**0)?;4Ci0(p-{jqEonkyD2qGKUI{mknFSHKs|7K!J$`{V;$X=+Gc}0`dx##OZBDK_{DILa1X+9^iKlcu`pH2ZK@>K7Kfp6GGr=GK^>HhY8PyD=Y`rKIiT@5BvaBLiPrs3Uha@Kf=GGG`d>|+0o5J%9|OaLopR)W%OQkJcjXYpo;~h0<>``(+Jm2^_Kou<8ochjAkgAE1DA{GCAg>GA#4D7){q<a!^VyI5)`a?odULjRcB^c%hM`43Eg63{3Lp_7tvpDBG$DkArSo?@<&UfyOte-3QK(^uE9lv*`KEQ^kS9f=C36xLewdkn4~Pp(g}KXWGJgJEeQH<a%XLb8@30aiVCm@G-9N<$8=A9W7~`c_~6w9MU7E1EGHF`>9zWzJRYo=eQjR6d4GCFsy;M85J@TYA~rXapKy%`gaCs#1S^U!+`@ut{C!<T!+J1dJP%L5vH8NtT<-Gm*}ZE_qU4kU>u0#n1lm=Gw29`*oV&)gG^5W&-2)!+LW_9tWUdu#sG>NVSu!V0GJhvMR?eKo2Qou==8}iEn?G$F{#iA=Rz=#QwRM}I$$x`|8_S!j#i+fq;*q`y<*j?g1D*}lgm&QtQs+T24m(QGcnSMt9LtkNa;x8IL9FzRK$Qj7%j9-tPb#Hr~^?=jKNKxcv^K8xnrtzhlV79YX#Zcj2(7>JwZT{hh%gu%rXrzab%hSWr57CYszS0l1FW1P$LBS8leXPixm7*Gy>u6Z;*-IhE__|Z2+qmD^L!qV#r!CVMp#dzsn9a5rAY$CF4N?88Ju%bs)8H1J+0wrs#6V<!%eJ!)VZMJ0tE!xPBdg3kKPu_MnSx1l$TxXELy;L-Ck;P0p|}?d6+?p06;;P)VfLbfZF%*^L;v4%*>_xzYHu6?@II5rZv*X(kcE)%9KI_9fR^J0zpBd`I!dq(-43nN~n1d;!i-ZUwxk3(DgHEz+?VF?~2#hM-JW{P7flg^E%`=E$3@@G57+_Q|N?Jq$wd$pQ_6>@M#R{iZfW$H^VBfg1S$sx2tbr9p*?Nt^%+w<*=m(!}vv725Q?pru!8b#GH5Fm>5L+<+<x@(oxZ4K4dH>;R3oxU&IECz9Y!0sXCl6VNekKh%n--)*H`5@fI@v%xW(m3E<~4jNOJ69m+Y5HRx)8Ac7LA_kh@OnnFBf)YV}>66+n#EEbwG;4P)<&wzQCMe-`_I>*~={{s*RW0QyB$ddC+;;nxc5?uoiv%sK_bF}RCxKy4_*6Orls=bf1s$RbFb!aam(bCOFJW2&fJ0P2V8$e+b1+(fJ)RUkMs73%^0yA<Axm$`#)xU<*F0EK3pJA;1GMNK_VC!M-wi8cDl{;bLNhLuTO<$?%?Uhy9bj8Sg8PR5g?K8=Bc2kirihj?wVA^p_R^bLa=JFeyfBs*6doulpGSYdqivGBIUk6|@wc=h=yR8m1n`16rmUCa6AJRokumKUbo$zXV&ACom=Rs1RYoc*a>rD#3xY#=9?gVQ5nx#u-}}1Dl=eFXlza3uP#}*=*{#$wK=wQ|Clb+pG3|iW${;<cWK7;_WP_S0b&zcRekHv5;V}`Dz}X8R)*A&d@8m$CQChmu+6bNu&{u~$Ys-<_nD%B!sZ;2lE}j7zFeYkh#eHeK1{**pl2f{_`*>Ti(<_3v6>yoNQa`ESRcIpV<awhEUq%CvVr9NLa9s_slz;-^lz}H#chUYMAHn1oE4kdt%b-W-;Wz?pEBAN4I2~prAWAm^8b7_qu&*R*b1(wCyxBx^Nm*N31|zo@OE$kyA$rPTpf3K`H<>s=zN4Bp)>`h?(V`qBvyDTJaozX~e}M(z-pdcyYCwlnw_7!e;TXMGvc`kB5CZ~SYZdn10i_pB9GzK+=4{?;8eHQrC8%AHZeP=R<RluggWWc9B(PC!kh57hGT9x8-0%lcz5`pM-VE#=g+9-SRv%)wVv|#$Y*8jte0>e>>qEc6uY<-F3_t;_DX%(Eh&1kV+#)mfJCJ)N;T~x0)B|!aFv<^~fWc7*I0L4l3b6%ZM&8es2dI3(9sv#O0nZU&4MJnGm_k<@qK82+GJPiJQXau*1KMtH6RI()f{64HBYADsnS<eYT){$ul?IeD0B|{N{?JDzAF`5w41d8|EMz9LCY_0~m<a=l>?B;&^etw&w+p0Eu$+Pp%m?mmI+MCk;ier`2rH9#1&yc35W)Uf9_dpLdsVmB`+D)im2m-PK&<w<y=0u-qtN<0IH;zNy#gZTM?mRp*nGt_QiB5)1^dFF>yJ7kJRGSr%`l56gI$n&DOq3lAkEa^Lq;ABa@v8VwL(nWL3!iDA3<p&!`&OqFD+IFwNQZcdc{%V<RXd(26P=@T9tR1@+?{{c|MqTG`V`IhEZMFqY_Yhf@(V%gRyTKr7Q>m%7EbIA<R69i~L+&=n2;~`Ka>1&3M2EW8XD08s|_gt6LW|(|?6X3D%57v}ut>rMJq2G-8QyJAwur0l61&IPl)j4=2QaD_L}y^mI@-L6}KkH<(Rv9keG<YE)0t^msk!xdJjUP%v6Meu-8TfYe1*V=xbx4ZT-v>4!xYOd@!9g%Z*>u2~H1AjS%O94KcPMb*4KhO+gZfJEf^J~%~Uqw8GcFIS4(Zu0@ic@33xGETYB2B)k(+XlzP$W@~;q^^VxGA;$T_Fv4^4tROvf+xcZZ?wavN|Y3Zs7Y8v6;?@;2pup4nK<O_Z3;zXAo#%@_b@L#s=z%#(UqA6Tct-C$g7C_hT-8e-VZ!-S6~E<=wv0BNeBmI3c{mu5YnL@4FzSin)e`4N9qEZnhIp_Vc2km4P-CPfw5i(23O$K>IZTUj<au+>W6%_iq>HHTNqMZYdhYCB0NY>tt7iL*6QubMPvrQ2h$n|eMK8Y?YYlR0%j{N)xI{q*3M^R4&0f56XFYl*WauwZ8MKgVD_Mk5sGn=z^1X<IOCy6Zlp!fY|#23op3e^nCEHz$x$m~wS;d63|&OTv}KF#n7kYGA(;548V7%Dnw7;=NDj>{H2t?ld2(pP%9Xa5G~9sMIzjGdWy%~|dkmyZK4dR!7~oOD8N_^><$!xL-f@`%&HWLawwaPnv{|}7&vIb1hSY{B?3Z;I5Q<D7P&E!UA|W9v$<$(Ln$6Ozz{N@#tivyKs8T`#N<*~E`bLZsj<SlL#voSC$ES>Zvx?Eu+zvu3DG$U>9el@#3OO2SxLyGy4Srr(gkk<@V*-q)q=T9TCR8XHQKlFmv~vLhg+Leg>EyAua2%(`0RMsXS<yN}DV3lCP|FB7%rsO-R8G6{2qdKfleT*p5NT(S%CtLryM<vu_i=j{57J3Jxuv<v#a)}ne!yKqtEE^G@DN%z(|1AbTpnXU-B}?KvrbByt|$ZtYAq3D7Dg4;HOaRE`9UK17>QE?JgXLi6!!#a5rQP$DUs}nYRsyqgX)LEb)z{LeCC4WRY2~@A$l-B3s@O|rH5+-A_p~C2W%ae9_whh9yBGIe%W|~XUY0tP$xaUL#;wFTo8^4bxeQDt=AC<L_6pa0{0br-A&<Sq*)nZV7g0dBc2HkR8@)%C=Uh!Ax-QE8Nzxqed6&uu&}3Uoc3!A4F4lPh;JGtunac97D)$Qf$%J~2RueWDZ$$9T-StcNUtKpVbw=u4k245I6=$sgahAbskZ=^s5{I=(Sw(h$tBukS|3R<l7B!g2lTnjLk>F9L_9sE)&qfsHGX2dC!E)7p$ioO$xx)7RaR$~3c3{K5^XIB+gtz&$gBGA;MFoAUZ`PEK-+d;^&9U#e$erLzx>j_{+WOO^6BdH7g+%N@b;&h55IhVyS#|kuRdM>;fBpwE#dX6k6(Vc{`B^z>o1>f-s#If|1W**f8YG{<>L>Ze!Srm>4(ju{O8Zt@4j5Wf4lzsPdA@G-+cIkOpTAI=lJEr4QnnIs6TS^;r)$1|J%<$T<KLJZk4~kQVe?yDNC)_OkL*hLay(_l`Q^!ui;7=+IPCYul+SZM_;b5`t`Mb_8t6~81nVCEE~cncJB47?>>I~@>!qu=eO@aUHwrHg4&hS!(Cr}SSkQOZL19(CtAgjeZ9Nsd4;zc$p=ikt=Kr(LV|4c>nOpXfP0XM`=n35?A*^EKi_=0`42v$-qn|1wCt;2|MNfn?!W!!_rH1dmvu*HcJ8sC>N$4w{H+~!j)DtVG?XEsb@9jhR?DIlT|r_v^HUy~A1VM=K+Z-rxZRz5Hu5i=;-7xL`gHTzzVYjS{_U^-`M>}D-~IOYZ~x^V|LbpG9e?}nPaogwpuhSD|0`|IfBDt_Je<{EeY%#{`SAHyHy^%SfBJCs<FEey_y6NpS0CR0>iWa=r$7AZS3g~SdG~`h{uLL+)2!q_Za)97k3YUx%8R9F7ns~j?80)dwBvmvT?PzVDG67<6vEq56VeT|{KnT|Dt6_6_4f&x5W@8l8k9zp_Q*(J%|@&V^(08%%tn$?4#PG;=VnbGFU&^t2caf~J1&xj9&cL!S4wT)7$BXM&Z#poB_9Iqg78&a$k%w6yjaN|D}lBgp*Kp^=QoKdW*5d;Oy$>9N42W%mF#qHE9?q?Lm}7i@};LGAf|)Wbh=Z@Ur#Iq-Z2_8-4wd>QvI|hMuyusTQ#m;X0+9?4wp=kv>B1<-NxZlP(P!gN>`998v;9pS%}9ZqOSH8Tgg|Mmb_TX-n_&?%LsNGMx}C+!D9-xr3J!LL&{W=xg5#tnXHUogPmMRPLf==W=JlP&Otsg5hm0T!+?$fgys@%p>e_h8y#0_j~5wlW%_!Im$hJR)#GprMM3QjkOF5jz!5UEZX-^R^?e=T)&->`FGjMj5DYCX)FFNOpX0J1{WVlHklG+)p-UFvpbn6OdSiz9n@rt*moG3UVUjmGNG>4>z%!nPTF7PqDGcB$yIVM)z&tQUgXobQ<3Ygl(qb)UNfd7}jzHt&EJ`&=S7%gbieMMI8W88^YHCML;48M1ukki{v6cO{0>s8KU{V;#isiI8*p$F`NN0Nm=9Le`a)1Dtgh6EDE3lQz$V_0SR#F}d(`7Z~d}bvul~sK!8n5y)Jpnx<qccor1rtKQNGr*OsfLWEc|l6<c<0cUvr!r}WP7)+A_Hc0ZBb~3EcWX)lCSbUc`=l|h7#Z?Ziy6xv4GQFQ*EWeyciO7z=iP^aT_Lcy8HjUXQF5O`P0o$SD*g$_CKya-F$z;?*Hqb?;iM{{_gj`{)e~!_}jn#&F_Ar|M%P9>k)qbs6YJH{>ZCuzkK@T`tH5{ZNKXF#v(3sml8zX>G~UYXC~iR-Pfj1p%w6kq%|uE9z_ub#Jtn$X&h<)1-HZN`{i__{_5I4e*7Z_G+z7FFF*gxcZbiQ6LzwV=iB{G2jb@a)tBqH%LCLm47#DW783;dkUV{N_4)e8n-8Zy0wZZe(~eQr6%G6G(|h^P+c)%mFW04B<@fJW`Obe|zjyD;yAtB}u3k5uAfiv#eZQ{3y?^%}A^Pj@zYFiL(pBi4`q9rnUVZq#_{#sn8~Nq^pUhr(;fw8Phs>rPQOEk>`s%%%l)FI6;J_DYDc|@v1)%!UMef<ht*N*QE<Y@aa&m@C#S2p41XZn0P^>k^9kz1c>c_^iUH#ZvHcv5YE%A-9)r5_WEZ;!o%C3t`wvaW7x?n5mZ;)q1A2NHAQa`W~G{^zE!^vf1%df*5AmfZ@26*?B%kyh{?Bt&HPwZs7{=rbj&oOH$?v4GC#3XNEiMX*D`;mYcw#x}!^?1o<^V9W@Z*{bPx@5x%ZvY`N1W}TXtr8X;y}OF%H}Os7d!@ji%Fvv?U0z2pOdSbOH2s)P=F58w=f3q1mNQ=eU^wIFm^U0)i&BTPXhpq4=)AF=<)>gu)mjX4FnxZx=JW5DeB(S%$N8@t%V^EjP6lh<MPZw@_hc+BdL`M#mtsJzO~QioT!nUw;WkK)F2^v|($-7D@{C>Phb&{T=$&b77QM5L^Tl_hCpA+~U^KtgJV;Y?Tfhuy1R$4{r<@zc#pfwHi|E_JH<66}rkxmv5w5_llU=XX+bCY@6@6&qB`I~^wJ})q&N$8&y|azY;yW@D{c*&lAfKp^Wo&{fE#b8~y$%Mn5x>1$19{0v4!LrORE(f2F`C-5R6Z8?Jag&FqEk~A`_0;^w|-gU5>O-(c9p#DS^p%J->iQyntPsOPey_$1LB#T8gvUS3^Njsx<E30lV$4jlFjGBGm>YTr+Dag87zByy9|~+x?j$h-;<XFbW(JB9qcrNyo8C~9s=a^slo_(Ip%S|aJ?iZ&p1W#pml5)y|a$<MUOfs=Zo)1OgQ+Ef_7WDjyfo4W*~3_6&{0#muwv`*$G_w@QKTtm)u=AMM6UD9Vi4rxPy`}2RQpmqy!33&$G`$wu|0b$Y#+a6FFOaProE0mX(r{cZ3uM5f*dL5m-v%8T>^X$V+ze?Kkxe{3rp(NuzGmXN3P3i9P6{ytTZ)NsB6wPPonhJid8vqj9|cNpiAX|28`rKgYg)38ESp4#-~P6dLtQAhmSP=<f8hHC(j)Ty%Q!O;b!0NE50~PU)p>O$QM;Byn@k&`PYlL}cOUmZ1b6T-;?g_bh&FH=D(eVJw@6*a!MTeGL&*<7ppazD{9bUz@Sqiw=Ild>xsJf72kMTACGEzc_?^!LqY*S7sLukS`O^Og_Or;{6U&xo7b+#Mjy4XNa%UhuDYs>TZ3Ed=K*LYrISzZ66n(t1N)4WUBF$pUSC?7@`Vg*Nmj8e1EX--{P=RcQ8;WGVy6o)$5++4_0!|@+W4pd5m3nuLaE2(Fi~xV1)NNgM?kI&Ag;9--b8J9Z=@2rJ<OX^EukfL#EqM9SglVpH{dRvM1Fdm=2xqPPEs3%in>$hRfffy#|l57wnb7g7%_;lkNq3ok7Ab)^;wvv+_I>d=FN}w#(jC#<t5IcUI1ppHEk`W`o!-G286xFkLyrgk6kvya2wQeQfVR)7Y+gXByizkE_PVYwyWTpp~yKuD`#{P0sLO7i$$S{ggL09A&Zy&UN2T;a(6VxRgpp%`CSNSEV_x<QE3rkbFY}VxN5sRz5P2?aD_MvU!3%nF&gfg_e6%$ks-g$vHIaVh!abF}X!ubrhm~ujusX_?*MOvN8iCX=6vbzTe`$LTCy?LPxwccoUP_i~HI<!71=-^8{zeuk$C_m7dg|GXl1hi(?(!GWX!aF4lrBJw16Q%Blx1nZde8m&|6}qdVq&{T&I4TO{pj)gdi?n4p}2!!E`?UXWk^Z+NO6j>0zUo&;g%>mCPTXY23DR8W;vkQeXkqHF+Smuny|$%-+j)+}#YOmWtm;Nr1tkm7W{8Wpy?uG6~`tJ(q5*W_hO+<B3VmOiqS?b64sl=DZ}ldk9r%2jJH!(Z#Lk#dd|yIf;=NmzhVwH95Z&u3har~SwF#>@8xbib=og1mImzX|5`OVn3Pxjm)5II!{Zhg@a6{B5c-evEyc6yNmwTEm2e{e7L34Or}QjpwpaVCjvo@}%&f$j?SQc}ERM|HkLEf_+0o-`je8{*6l!_1Z<jJkoBj`^;vz{K0PSS^i)+!^e0oB-mHY{`J?SwO+7bCs?o&0a76@n3-c*4&<G^#11ZzUPREzZOehpruz$13Hnma=!nWLFxYVQJ98PXelVBeQ#=zI>?`I0o3WLPPh;Yn&S8zw^q(Pxxc<hwJA<iAwb$NT)|t%75gGN@l~FA8*ShzJRdbH_Wc>H7elVEv>IZunKE-pP!oG4Auo<IyNoT(OChO$3ZnfB^L|AXs&feWUQ*+8C(>f<n_S^(b_e`j*b^u!$Vj<(-+G9BPt$%mZ4A;NAX-3cSywI?(oCj>ifG)iK@+^wD50%UYi{2K@wu>H-ft@Y>9LTV*o(t>|%D^w_%QFh$KFE`|UG#`3?|jiCHn6kBp8+2BwX=cEn8r)f<qc!HB`BZ>Op4Tc$_Lh!4+KR!3TRR?K~$e~Xc5=$P0qLYeSBcsMUVKv&KEs`6`w8sEV!@>AOxGSk(cCTg;u2;0g;dZD7@Knf)xcDbi9Mp1GZLIY#6>+N4$2Oso4B(WY}Q&6J*$C`BPxn*<(B-EbQwi1e-CR3r|fvu&l_u6;Leeyxn#572`z3D++m(FgSy~_~=W^>%>#YZ71L4cGbIP{$|x<!pXDMp92;4)f0mKHS>4@hMiM_=`^H<UROBJPMi)Pq}r5ZlL-O=cxk@ERo6pXeq$#o*k;)~1KBQn1a>)J{yAV_Up*<<l!d$`DK<0ZBPtBdw^(XAnSX@1%O%i^q3H*ViXv70R8<%fVID3!iNOZT9x;QRFMB-Wb+-JoAi}<SYOpCYdC605M?ie_`U4#yAi45$cCgxdY$-E_*h=-Uq4ZMN<8lu!yQ0)#FDC4s<xk1M&X>PUQ-+W6jF_;mpBik+el8mpW)R>E3SL=3h%xzCPYtK`+MObj9OaYaqQUKRK?g-4Qh;07@1FbGE`4k?=S!augPlLZ4menCGK5@G>`Q5200;9(yY!@kUVZ-CuNq(dc=Lx3*Y95xA@|=hsmEgd3#JlVOlQ|j>+<n+`L^PumHG(c$XX2fsMuxKXz{(vpIkGW<xi-O&L3kJCagHw%l%1AFEz)w5CB}f!Mq4WuCY<lUx#EE&Uu&1xk6-NX1*%wuSI9;b$Fu~No%B3V~1C@?3KB@Z~0S!$g}0|<RM3ou`8!ZF$AV-imn?!1csHIOLfqXx8%a58_r8s11nckHlY{lvm+08@tibF-d>SW)9IDVbuJ$?B6Y}pmkZXR3f=A2h`jFs?r6h?4{#(BIe3tr;INi3%?M9G9SW>2Kc$E+$I`khwO+gtUAj;tF5PilP<pU|kGmGXVt=C>)}KJ6tC>_}k+)Y~(K<xkI}tG3Mekbtn?;YcB2O3JmCjVa%erey7>~C=kdzf4dPglfUYdQpAjHn~B5Ur<RP}{)_(U&KS-GoP5^=^`y-3pFRutYVEBA4)VC4C#M}m>(tDXo(p02)6F;a0{j`zt$YWY?vErfjOw(-(^A$n<g7|5~|yLWeDADmNtts7;L?~7)nQB6dMxNGz~xm^aU9%01JS3U0GpRK-6G*VXJV~xsFS{Z`GC>pmOoNkzefnK(myyPi&!i_~o7A?Byi|<?ENUzwvd7VxVYviq9BS>Li(E$cn{}kcKv-Qt~BTv`g2uGei$4=o$z?nrCRSF9f?H-(1g~C-wK8Nfs-h?h*Jd#m!G#b6q){y%N5~lQ8LJ1I`<l<I}V}^Pari2<4uk4k_+b(;AgxM^6OmTd+{GLpOA~uBL3g_<8j*PnFYGELt)=RUH7qHk?KT@tWP}Tu_6;AadVSH57laeFqF$u>Ulbn6b`WSNkyY(Z_7CqLFJYDoeKk{_(efp6GQ!DU;-6J1aYOE`NSjiV}ATQYpYL1ooAM(21(y5W?L^?(GLH<60a4d_4Bnh~W49t7i`d$&q^JR}kB+r*UQIR}de&0|_PfoT5&vJ@mtQcsu+<R^<_jK`=@{+JDh^w4hswMNkA&$i)onAP2ts*C{Amp3)rblvX7>t~boPUCr<Y@hKG0C&_Z!?zRbL`ZTY`MAU4NlpHj1>!Dtg^ew(x=cb-i9t4GFIM1*oTxfC@4}gJ5b3BJ$N0es$-r#@+ro;8j&n%OwU7%zY8;V&)O$)lILq5BVf*-VON(WDe@{ZisJYKThQ1!tn6#FmKQ<E$Jk1KQ))jbrTFf{;G!vA?|ErD$f>V*F&!bj<7Jken(q!<xo7Ru*~zoDPvs=fo?#zYtT<)yO7w%tRgU0dCwQ`pww0GGW~s$CU!wP=#{!4y2^*5HPKhz2S{}-XV|7Uohb{$X3$ya`u#*sZwEhuI<!Jp=dCBwV*o7C%$tgPu+B+*&kMLq=kg|)moR_RdzBE^tO11uW*CF0YOh(sY$p9c19xt$B2s>(FeI>TqcOu2^Tl+{~a=Z2&Ol<oMdqH9?=*F?F_3?g?*cp`UqAlm*1tu%p_c_K$w$M(hW<GnLTu<5Qu*7B{81Im7$od_c@j29;0+X9%j|3(+%N}=M&X(UXsUMMz^mJCVOd4k}XGpS(GLaXU*hXd2msH!53AmWfWF|90+ody8pBHh86m)PaT|%2=PrH>S&(}SXnmk+gL~8PM{atioO7KezD;?QTZSodNcG2eXlC``cla^l&ty=Km+o=v%q>nCNp0h%F&-{srJ-XfjoahWUExNOfKUn!#>1ea^iQMGb6YT21Ft4A$u|Q6CkKE)bsO+Mx<t0<OQ+&)m*>EpP!L4mHCqvBiNRqMwFkQErlZXwu9t~`@ue*Qm6P#&Io<G64=H%Iv>?Ie|B?kc$$mZDY)0{kqmR+<Jz35Kr=#~l(w(^8_+U$2a)7^6)pxjlB7bfbACDXklJCA;^?Br(IW7)~GWsg-S&z9fOcj>Y~8Ek^UHI!l2a*8UuC<A$cjGbGE^D&j~;D=~2wsvYES&@<JWdTs-Y5|$90R3pnsd=TwG4HgI?ZU@4a=!3!Ja+y7yV4dPqp~4mU+(oD@yQc(*=5_wOZM`{2H@pab@Ci452c-E_&!2S<TJyI%8C~qW0$C5DL3zMeZ}26t%IeH^(Qw=pXg7XJ;I*+CF@$MOgDEb4Z}{$Imqm?4dx|*K{N#dRmke)OGE4%5lX73G!Y@&b}k-7D1Gq0gzgdNZn>4c0J3}5zf++ct$(CKIeL!0jAJ<v_sMvbpVa$QD9>SLmu*5Xlw<PxA%{x!D8^XAY3`q6Rx*)7@G;bg=`2j(xcXvi>8o+~tk`z(<FtRX_-WFA{t(ZCAiD_Ku@@=I$68FspT}D$R~W&_m>Pzr$msIXV0rzGe^Z*y=z_lTI?8eHeRIzPoC20N4{&QZ;|F;zJlR)IKlY+aIb%FXsRk;nG4`JQd90S+&?PJtITp0L{UXWDk)?^)bI^s*+HMY|dzL?#&OOWD2_Fw0<GBE37eGMvqE0zyJmF1j1vxu~JYBxK#YO({U_IrHzSeNM`k~~bw{QD5(6qFs?4m1L(!uA;d#vZa^$+GVUjNQ|M$hrQ*s=>CAbU}$oKUFDRe3Mtx{yzVa;#7Z4VaFu{;O%VWCE3u1Ucre@V_;`Q=oFQ=AA(0`I^W2l&5Py2e9lS_{Ux}DrYn*Yt7XVR>$I$NHlg|7oOs@ic^N3ApG91OnJN1u_Wc$Qm2xXw@W?)fb0_J#$GfjXEiDLYuTk9_`h(fNvX(ODS$k?T<5|B!+1S#5NK9+c3=i;9!pZ5t$8d-d9wDiK*uhFZ0tppa;GR|^vb7O@jaBb)ugOF)}}}(yBPDGCZ$L0z9nC%|Hdb&Ql74VE=qa2{zjDY^f{gpId&OzV=vN_k8k%Y8P>65N<B6Hb0STd5K(m=UJB*QMr#?m&(>!QjNSX4xR~v#N79t%s~+7m=c_*lbnGJd#$MzpCu{^YdL_@TL#i6%iF|ABiyF85DMEM#9@D=O?CTUX#VmEFjcivv;^aGD^;n$pZ1v{>j$H)l*o#EvyhLSfA$j?4g+l2RJEr5}VaPL<Ne};)iA2^+*TeM!3wYbDQF*@Zu}0<jx+fx)r|UlpZ0s_K$6k~w_sJoJ;9XM=k#rJ$*eF$Y1?>^mudb}OCX=enE$iLKsuQ8#d!kh3`TA#4mFMdpYgKNa;~9}-mq9%?tylSP`p^FX+(Zc8j@bbK'))
assert hashlib.sha256(payload_bytes).hexdigest()=='5970506f1c4fef5080afe31ea811b6194d02f75735bc05670d73956d3918ec27'
run_secondary(json.loads(payload_bytes))
