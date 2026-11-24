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

"""Post-hoc influence and design-power sensitivity; execution only on Kaggle."""
import json
from pathlib import Path


def run_robustness(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    import scipy
    from scipy.stats import nct,t
    from scipy.optimize import brentq
    assert np.__version__=='2.1.3'
    results=[]
    for entry in payload['vectors']:
        ids=entry['source_ids'];a,b,d=paired_values(entry['candidate'],entry['baseline'],ids)
        assert len(ids)==64
        base=paired_summary(a,b,ids,20263240)
        old=entry['previous_influence']
        assert matches_point(base['mean'],old['mean'])
        inf=influence(d,ids)
        assert matches_point(inf['source_sd'],old['source_sd'])
        loo=[]
        for index,sid in enumerate(ids):
            kept=np.delete(d,index)
            ci=mean_interval(kept,source_plan(63,20263241))
            assert matches_point(ci['mean'],old['leave_one_out'][index]['mean'])
            loo.append(dict(deleted_source=sid,**ci,positive_lower=ci['lower']>0))
        order=np.argsort(-d,kind='stable')
        deletion=[]
        for count in [1,2,4,8]:
            removed=order[:count];kept=np.delete(d,removed)
            ci=mean_interval(kept,source_plan(len(kept),20263242))
            deletion.append(dict(deleted_sources=[ids[int(i)] for i in removed],
                count=count,**ci,positive_lower=ci['lower']>0,
                interpretation='Outcome-selected adverse-deletion stress test; interval is descriptive, not valid post-selection inference'))
        results.append(dict(study=entry['study'],contrast=entry['contrast'],mode=entry['mode'],metric=entry['metric'],
            original=base,paired_dz=inf['paired_dz'],source_sd=inf['source_sd'],
            leave_one_out=loo,loo_all_means_positive=all(r['mean']>0 for r in loo),
            loo_all_lower_positive=all(r['positive_lower'] for r in loo),
            loo_mean_range=[min(r['mean'] for r in loo),max(r['mean'] for r in loo)],
            loo_lower_range=[min(r['lower'] for r in loo),max(r['lower'] for r in loo)],
            worst_case_deletion=deletion))
    power=[]
    for alpha,label in [(0.025,'one-sided threshold corresponding to pointwise two-sided95%'),
                         (0.05/12,'one-sided threshold corresponding to H4 six-contrast adjusted two-sided intervals')]:
        critical=float(t.ppf(1-alpha,15))
        curve=[]
        for effect in [0.,.2,.5,.8,1.]:
            curve.append(dict(standardized_excess=effect,power=float(nct.sf(critical,15,effect*4))))
        minimum=float(brentq(lambda effect:nct.sf(critical,15,effect*4)-.8,0.,5.))
        power.append(dict(n=16,alpha=alpha,label=label,curve=curve,standardized_excess_for_80pct=minimum))
    result=dict(status='COMPLETE_C3_POSTHOC_ROBUSTNESS',compute_location='Kaggle',post_hoc=True,
        vectors=results,design_power=power,identity_audit=payload['identity_audit'],
        clustered_bootstrap='NOT_RUN: no duplicate clean-byte groups; artist/album membership unavailable, independence remains unproved',
        full_composite_win_robustness=False,perceptual_noise_floor_established=False,
        seeds=dict(full=20263240,leave_one_out=20263241,adverse_deletion=20263242),draws=10000,
        versions=dict(numpy=np.__version__,scipy=scipy.__version__),
        limitations=['Pointwise post-hoc intervals are descriptive and do not replace frozen verdicts',
                    'Deletion stress tests do not validate the entire five-gate WIN',
                    'Power is an iid Gaussian paired-t design sensitivity, not observed power or exact power of bootstrap OR/NI/composite gates',
                    'No artist/checkpoint independence or human metric-noise calibration is established'])
    out=Path('c3-robustness');out.mkdir(exist_ok=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],vectors=len(results))),flush=True)

import base64,gzip
payload_bytes=gzip.decompress(base64.b85decode('ABzY8000000u$|>U2j}RlBWNPp=(=x@;kHlcK2ejz|3G5yL&Nc2oy!NIU|#5k?NV=LI3xCpE&0fizkz=w5^`8F(S}ys;ZcEGBds--iUvD_2--G$NNtYuYUiJ|Mu$P@$<XCy!!pCe|E3FeRX|*_xS1R;ZgtoUvKX3zSIA`f3MenxPNz}*FIhS3;(!z{B(P*e}4Rv{`GMG`P22yo7;CR_sYev1fTS}%icE^^;>OA%8i$bt2y#Le#yZldo4sC>azakqUT+wS8{CjxsbIEuf?*|QuwX8mQ&`pT9dce{Ni)W(N;+*1Y55z)%kVhrIcFjb52ha>^r=7(cW!warU4tyHtYxR!dk{c1hpT)>Tr|%lfT_Wm%s+FUi?{{IcY@K4+>W@p-R52!VIovS>%^6713bKwqD1v-*rH>t=J&|JFZUnjL`iCDipiU5-n%Z8z_hT-S$NoPCA%5|^-UY^ibmoX&1(>w3PX^?39kx)yua`;^l9Zd%quPBA(=C>=o4b=jrqKo|S1h1i0vTv}R^{Y7Zp$9gSwdo86Umi0-ikHMZ^_Y>DcZcAC8%IU^+tLuJU%-eoTjP^PGr`fx%h+5XY=?RKke`~tZv=UYJHN5(RsQ2pb-R--pN0I73me-=Xz)^{oM0X{9TVIFboUXey9dn97uS8$9V#>+KoT}F=i%2+$u9mbE(a*Q#b=C^LHC>eMy;MGvoUT9z9wFYqXPUmHX*;gOrPyCV5?Mr1vJQRW>ve;{x8$oRGquPoi>@~mUl-kTjQX=8R`Er*8d~wL=#}cVL9vK;Rfpc#hE88+t;Lt@ZC@T<3niZR<@CVXTMMmnX!b|B)Rxv=C9Nxhsr<NHLrCA|*TriCHMkn94&Oeahp0uonAfi^ul3jZEjbas*O74+dItS7iV9)~S)WO|51m8`KBrI}TUa<AQJy}Q^r!l=x`ZSm7W*`PynUNqi!~O>4qto-wc5_baboADbwta&qCJ+%u?D^3DxYbww5*GbskQ8Qpeoj?A{r<1cRWzjAEe}UGCDEGDc9JlWI|{@?Z?q{#QKMhP3+saWs!v!q30lpp&jsNIkm-$opVcd;mdq1;)xPNZ8=t!&Px!t=_s_56q;Rf%zRGI)okJDqewtkUc?EFL)4BFYlt~GCzeT^mX14XaqU9avv^TliYc&RTR7V7isCqL$Z*kx>yJXLIe0sIEvXY1-Nm4fL6|yaQ9{(+E;To|p0l2;<yv%y_8AeO4l_mFHmAV(h}trYR>ae8<$@-nLnh?1L=GcneTSZ9DY~;#xMfk6cvt@rDK3QrgZ#xBL65Lrpe~Q2kZ{wtd3zk420WS;-J%h^4^Fog3PQfdb(su*iLMrVLG%$}Gf68wxVKZ*HHn8r4b9t`CVfI|qLUXDI6HU#nw!`Ei92mm`UVkK;Up8R1O+1Kwa2vBx$E&n=@KbTqR!i{qBMil2TILViK4ex4>uof?^a1vycds1o))o;ZOH3VC1Q#sw7AA3fkZ*n1L_`pF2-1ro;ov~l=O&pl%ZpUL6Kk+!^01`a>B5+#0Ufskz8WDEGbr6GnT0=s?&fUINyT4(FX%EEH?Wpk%S0Pw7uPdWTHq$+)`7LWH!2%u=BceEi4gjGDiOr3yW4n;C!a()4EGNxU`2cl}J3ACMhB@PICz&MhQtBfP`*<@3l?I>e9Rqq7`0o62OuH&ICYVAxTjw`?iv`M}TNEp_&xfJ_N(+W0Lh!N=7E4zqaT|b&{e-wx*Tzp6;T^OeuO$BT^|TZ<H%4U9uh^uzS94LCC=(x)LdPv4~qlL5{!jS>Gi2DM_H~;H1SCA~z@2l?i0Jq(lzq>=d<eEhULBHdsowl@|#e(WP4%U3(Rq%RJKUh;i0q6hk*;Q|25}GOb{eTgp`5XLRaC__AmgU6jbtRu*@1)~31GMbgbUk&^^b)N%7i`g$x2ACb$+o>>H+CF3M+q6y0=byp=pgSbL8tGy@ju1HhTRIHx)F63cFbBhHdv?>WCk*t%~pRM<$gMk!vS`s9cSM=Yg$B}K|*L9_TbXyq#C;iS7OG!v!N&<;vbgn#&hjR3GKuMYIm9gZJ5MojBgR#DjLN_Dsk(}kPv^SmC!Zk}~cw;zmL=s0jE{(h4J0#VmCp?U5G%xCEhz;3*CNOm51vYZh*=bcSUg}F~O*#^~ORG|l8kIhWXPSMP4h9*ZLxuK?puLVGz(T$nvFKVdVnn;pJH@VDq$}cV(vrGMKBMzV5<QaB$waW|Pug17j)F9j)9quM=}M(<f<)2BPd9(Qz5o31=JxLWhtD^6*Ahzq_S~X>(d>U_>3_U`czpByz5f09>GRFEukK#`ULsQ;y3%jUYh+bI5jS0-I5?hsgNJwazVv%T$BIUD$5jhn-F~`x_vYRI<84u#Gh5PbQ*8L^!_C#7Z}d3&-{;5GSJ{0HJ<^k>@$>*v&Lw-uQoo6IUtNEHb@#^`-emOxm+2|I#E1)j{r0fn$zeGyC=QeyYp9wg8|B$@;wjliGVT!2qPB8e@8tG8J)dNlcw8qG`J1QpzGFej=Y~lsCKmyUlvDSFC;#c`2~lMtu7q-wwfgK4wbTNg>N~|LE+5x>^1_}TQOqbRUc}Cl-Tv^1*hkV6QA$!aarWH<o}9U}JxgIp$cTC6w58*oYlTN7rJ97e*m1Dp<`h1yDBU2jC&^_-Kt9|uiY*mb#Bt@_f+yedX+g1y&I*fJ$}=7wQKm`2gwUag$zw|WDegY%*@}ol311lwvS7k-Nh5Kcye>Sp?g>wx?lU^{x<SV!OSW{Bh%Vso7PF?i6;B@X(~6GsL+VSewZnoD*Hycf!b~9!F6HERpIwU7ywtGQG09p#-U$*O>kM%y<G4S<-F-h3CNkx;peRzOm=3&*_rZ!Xn#6)S#hz~VFu)llCX}B9YEH*X)`ekh;bIpV-md4Br)a{NxIr$Pb)f?}oS}|Z3O<>Mgj>}=;2x7WXBB6TUXm9kQ~LOf4Mi?HKNWc;(iZ(G?!k?HNvQxag6@(3ul~S&SaP~))F(95i<?u3<g}hPgUXg!jY^K?`GO7?CYc_?lFR*yr%=n;A&SGLWaTJIa+kv)V&v#CVP!cltzYmIv3XihhNcc48&tbG9-@<eknj@IB&@#JuXu|5Jn@P&s!S3z6UJtG{){q-^nc<Z`B@S>J+qtwNasQpnJo1YF|#@$i#aGGT}Hel=0FXc0#Rq14jH3bww^4f<BEDs0zftmMvPARxZobodfKtLM2BDG$Vyipw2IVBCjJo+>!V9PMa9mfgT#o;p(G1H685N=rFO-aI4%n&Q>U4qqHE`5BXd~Ju*7Kehb!@-J$ZTwF)O=uAYu0y-5KvS7)26RuKk&&|4x<~WUcd+p(__A-F&z7D&Q3Ad*T!=Bas#p!JCc@<?0az!wVup=DHi%BZg-JTLQ=jI3M5YD6tDi0cAS^NCRoJ2OiHQcEXC)0cu<Rs78ZKH9~|ji>N{`u}|^KbL$Ixh|q_0{ozJr*N8?j@8xf#0nO||(5L0l^B5>HIU3&j^Aoi2npjI8lVj2E_$iorzGIyO5ic1D@(K<cHm0h6!938)gFD`0vS)V^g0YlrT8Wi-)S~#}dN&hdT>3jXg?7)aIl`o31A>d;aLEZby<w^#Ia>FGPZ8oXM#cu>vSfkfBcI3s$q2BJ<*7*-^x}FCG(VjoaomQ99UbAe=a)iAvEUI)NuVR*Kp1WT>oc;Exlsa<YRt<cCuahmjz`t~<pJmIaqlzBq1da%!aavA>lF01>_a4k<aMv-PvP^k1#ug6)w0WU0LK-p^f7UO#RNqim?C=^{>+}!WqRT$*}U54dzPu02p-CXk}Pk%o<BwN&q!NeEF)DME%Wg3gi=~WuVk`eis!)-o{|D*_bi)uAq13?J4!F<8QqI?7`G`Ow%_rdT6hwNdQHz9#e%Yj>cMVEM8G8&WHL(ujO6Q{p*T0O33fX(_LtgO*a6ugr9(t2^|yRVbUZzwPENM2WURNS_45U>;&8Ds>U7<HU^Z;|lIH@}6H2U@)4hN#QYs><M0m1i=2P0`Y(ZxRpd^lT?_oLP5KlZi%g7nr@hN$8c7#$<+BbirZ5@x0cZs^9^yGl_54h)mp2<TUkl0^px3=8LLvK35lb9J;*r!y|(}E%~*^-H1tn|(E^=g!FCT?B0YCl--l#n`;HMl!+8k)pi3<rTN&zB5|%&+Q*3im{_=e5p#3X8x=@=3yX9z9y2RoMZ_sAk}p?fJ2@OBT;*TSONyz7E%nSBoOW{gtE`D3v|Wb}nGW^-kg`v~~;;$OiV>vs|ela!dm)bxPNrZCW0Uyw?~AARPBBJ(~Ct<9Yd8xz{SEwBNZr6qSi<aY)P2!WM~YxgwU9e3SSdnO|G_@Z5cr20*ij`&>QB>{!V;I1(Ot8MsnUX~?q`r6uw92n5&8AC+AzPA<sIlm|C`%4VK%i~OiakW>#s`sQHK$%kreSazor-yj&YXGNc>QUcU^V;LC5T9M?Cu3Q&5k`HTY_51;`@$`stE$Tr_MHH#%NtS*<cJ}M-3EHz0#Gk}_An$ZML3C3?JuO=bXAu3eMDH_Z(Q`E16~e0JxTO3jg3j6mf%^Q{Km66!{P_hBf4+VA)BT69MGs$#9)6ug5ApRPTPW#1zYVWB5D9gsUn41eG6>;y!GOS>(r5LQQSQ86wcvZs{Dy6Z|EBlJo=T+Ht1^G3>-1`>tRRbvS2OuZ`!ciwd3=3YBS@SJD-dGR1@o$GTCxN7+1m6QuNLBh#2>?Jv8jYZX!hjUtP(yz1%R_Bk0K~?fP67hQ#{SDvMIEQ#J9nGTG_ssq6u49GC<$r_~IfWklwU)9oem7+e}2XWDG>h=Ib&NACQdKF4n`5bavai5QaUvrD|H`i=i}9p!Vp5&LbbF+72-TeSoTy=Iu}s2FQkWo01&1AIW!oci#6Tzn8$5iOeE-RKB+o9I>Zq(E@k+HD$u}*>+iR;)2~E;zRdshfc+dT?JfINR<Z?u7zkZ>q;W%dDibGzQFtBtt5x-uRP+!Xed)cAYaE`ZN%iD1{`tdom0?5$~@(JD=wuk(GEIAYFYR!`xbqzS0%A+hv%wTTU_}(Y0e!t5_TMv7+Qo}SQ%oG8P1mV-1<kUM%09YqtUlWmb@BIp-sx_@%Hd!pJG}mRTS#E3uLB*tzDKxCE-;Fu@I>;vL{(6La=2$*?8WUtcXM{SCXuRyg5|D9@-rrkV(;qa`6E&!7E!xt1asluBYnkY2^G!*YR1BxgxG)cPz$=D|r`~Eo?iJLBLXhA^_Vig(WT6(O4l!wk<T6F4@x(j}ey}Nz2XB##Ro~e~S@%D)Jp_GyafqDN<)KX?O95k+e?9OEB6dvnv+O;usUhyE1XZ1-561)O9S*sJD{6G;%-)RAYVWbc(TuoSvqgt(;AG!j=`cMq)_odFb@*RT-y6O3!W*p>D@4L8NnN_M%u#^kSE;FU8cgi*z{pWtCt0l3Gm8)I`3Q-4K1V=R)7*^}BFvotCg)1MAw(J>@9Pn3X(`%rZMh%9!kStS~_9eW8Tw$<nxxbR|<N$&EKtVxzq1dD7L=VWMYz+QlyPJnQPH7eVW4?>c{Rz)#P*QfyUqHz_oZE*#@(p1_Tz_xOnSm(#A=liXsxib8em=wRR_Sf-&?-9&H6c6nFMs8E+8jV?RIpFLrEP2r40viLaQ5sad{ecF|HT0;D6;f!PM$5CRTMa7tWBwkLuQXW)Y&_NA1&3=8RDy2}0=F8>GtEZ~L6HuoFM4I9l2$Lfq@rpLd#GEc?UNPTfUdFoJ^)ZYuCsW^79p!@3-sy7cm13qu@x(?u#~6e@PeON*Tw@CpsaL2G_n1>kz9&YRF;xC|Y|~Lpw#&WZ8N*}9Co3C0T(vyDhG}KBmtl~I>~gOtyHfRkizIjM14B)&GlwXm<0F@ouR2As0#%2S<wRMIr&xlNCU!~S19>9-idClDbVl9K_%WQ1X;Y+TLo|!(a{3juO!nGnQ54zbsE7_B&z(`v<@75apSkcGg_o|hp!tYK)@MXop<T|vddzB>ZGNMkW6mK&>1sl4(xN2dClas(^vUwAJa{H2{OdyLR6*72>ZGTJqNh*6%5GR|$_R<b5jy(35_IJHu;=8H)XOPY?RwEwZqhMy`AFP1>QS($GZlW9ldxPiG0E*2)A4Q`^&XLWW*K=hBJ$-dtd`7GhRjCe-I7>jp1N0AP6X@S<vc6}1Qz8U%L=0X`6Mg+<t(iCmH_dqpwP2)1wJA-N0kW`Y)c<tJmz63nJ9~;tk$2d#9+a^PSP9NS_qdjvGBDI*nulsA6Hx`G@;%JM@eG&awe9_J&K^>Dt(URC}NG-bcRW$K_tG*#o}`=Ry4BSb?zhuMJ`01ihZC=WMe(bUxxqwbJW)o@0q&j#+!W(ze~rW3Nt0#+c_RHF7i!6dOF8=IUj4{tePA@NQzyWiA_ilE)??5BxJ2T2HC&;9BV5gZcL`Sdm(IlIVJ0<`(EnlVvd`3NcYoS=WsbCi;ZHH-K+XPJ|d+Cj@pKWO8Qaq@0gPHB&7)atya`>465S%5nUvZz6`^@hm@?g9Elk1dp`1XfLQB^7;C+pl=YNOkh9qAs3Xge7RqEBtDQ=_oRx(kGAnLBedQ2E_)^o7X#C{MX<5;do<OQ@mA3h~?__DRB5%+xyI#)AVwh15wVBMZD~huc^aNd^F-Dbp$IL9K7u=uS1n^z;P}a@yUq`{k<;1KfC!1uNZ$F0xc>~o-%uhf4Irf=ZBo8WZv%-&ZhqBGx1|O)bE-y;~z6<R{I|tJ7TIq>&%1mOG0J%g!*?zjTqBAH#G_Z<J_;O|zrL|za?jGSW4N<8m*}Q}}xaK}Ji{;@h@j8A+?8ehGrgS+si&2lkFxLE%?2Saus`;0iFXv{_g5CfftIc!Nf})qaxtYF|LE&tdokg5ecDixPv7%Ckp1@Bvoc4*_EIANgDzRO2JA9YY*Ae9g+(@R&Kr(j8S)E}mV595=mtzenX)qb($whP12e;CtXHC73!d~g7E5sGeNW!kpU~2htdKQCB)>s^<m(3t+8G9@@<3ArR=VuW))P(Qnc(f!iY%Tue&9{q}^RuQ^iS}=jF?L!NV=@80qWC9VPSApPYO<eqDHb~G+t3o&qL@3qEzxIay+tWQ8*F=32a#~X%jDB%XblZQQQ$`3$A{F#5pR<T0~#pT%NbfoJd;3PV<<g^qo4JZ#khJvkX?$FV1k7<ckO?SCQx!u64YFd-XH8!v|3U7X{QyBX=%~mX~B^R)n{oD6NRwLrm2rhf^5}S%KtUh<SyrFk!1waW2dv)>jl7OPHQyArx&7ShcvBD(OVdNla5`jjtmU~FNI)2Y4K;|X|F!q{_*bS-B)n>*F5cS7@WRT;AeS*%niZmvT>@}sJ<B<`#%_)j=8mDVwMJD`?=V3km%CVGIrL#0;O3pP-oK4_JsL$EP)dCh<HjX*mYqK)XBh0ZVXS?F+_9r9P#dXc)C86<he@$usuMbMQRlkh5eral_dh%_F{s-4e{v>hf|M4CF_PT{$luavT6&SeIj8$2TxCw(na%v{RZO|d26F2SSgE}#iyGBqc9LSoBNyM)2WlHL^Ta^(B|>!z(~pP>QSQ~1Jt9{t05AW^)m)gC#bJ?^aUG29iN?KFg_bE8Pt>K@&?-dxe#@bH`EAZ5&~fwqAo{S-(E=gyRd#{;Ssf~4QBl%AnLNuY!wnF?zaF@=azK_Y?7R`J#rKG7<YmgnS`j*ZbB?VeFk-EK-4p+%!IhAQlh+M4w}(gA#q%Ah>}PmHe!jH!_X6oW0w=M9VzQb;bGD*5Z5$9T}Mjb2JTKk<Q*VU+{v_~v>{H;p0vH_d5BP7C<>rrR&v9LePJ02l`-|~d}aXZ0W*TS^2GqZ2LG1S(HTBn`xHK1M9f_o;F_J|TzCu_!+0Ava!b^#R}!vuh))L|wxAUa_LU~_>85X}&J9><lK}Nx30g?Rq$=$dUjV2li3t)h`<db;W1!>4fq*s<D`p}Pk{UUu6`_t8^wLz81T^YRmbiCT4^`}dsuLSpXjGEJ<hd0DgAPSq4<YK6;)b-=Q;6@z2zB(oo)OYVG|nQ_NwwyHBCDovc_ARW^`u)v0Z50~yFOXUPlu>K+4f%urk((S7V8CIna$@Yb%dxlf|N$`B)Ol%)E$2$O9GkPO8Yr5bqZVx#TqEyBj!<8@A2Ph7z5;`P2kiQ%8j%wl61ZttDOV+MJmWdJBfhy1X4ZW3(!CznsL$xPOSMx!n%>eQQHhueK9z(NL)-754)DpN>RHRhD1*$Dke}vSn1{%E#(+MNEHJX0KB;kbq1?0D??Hr6--j3+cnOC#1r-Op7iAmSe*)UZ}m5HIy&N_#dP2`nlsy?&4ATC<z7I}sJw2eL#v}kso<>Gv?I)ak5-2fv?SJy9HHD}X|SQRal*EK00-{@>kwoE-$-)}7jj3C5<dn8!fDNU0<bP)4j?crqtid)BD4?^Sh|8jpFt#jfLJdeNU1K>ail(jC;A~h>@5S;@(g5MYMly!vUcq_27$qB$n2IDB;e)S3}l_qs+dy-E6|#bAZc14iR`H(pmJ{pv~F4%qznC)x{Pw5T|tUwOAl(b2B39{=@#(b&HDKqo=|!SynTyiySORHIwTk2902(T$T}Sc49JEHwM-RE;KYej@EgHm9-wDpXfysjXt7b6e*jsR;+CrwF{I)Vtl}u9t1_KwdnHRg&Op|YJGxB_d#ZN_a;M6sq^6e4#SCQK({Ltn&8u1P9Kj9Fnd(?%r&QcTsf0L%z9q7K5%{H(wUp6H1~e13Q;2m8cLE@U2PnBd;`AvpuFV?Xh<Dv(%(^v#!eL1i$Q?235)l@Vq9IW8aR#(bKsC?|Oa^S<(t=XiN=XA<1bU%3!mL*iHQtg{&2>mu`j&u#vN(gE!K{;0Di+tV=)u_$Hb{Uth`}jSoCU2H5P$NWh--vn1YPV%;d8J)S$#d#0JBbc9Mvi4&8}WR-fJ~*Um(d*W+3aps3lyBtofQd0Jj_f*$A1EFyEK<jS%aE^UUo80dP!IE=W64QqqlWB(8hNx&t?8E0)+9BoQx_%5MuiEp7&}PKy>Z-sN)SdbAWH9Vw8yXztn*^#HO?xG2*diD*(jT4Csa2p9Z0J!R4iW}V1Gq8kwLmQFDP2Enf~oi}I}F~F=#F6hK@pO&s{HB(xH2ZnKxmNo-fU(9Q>2wz9j;G(UV5pOmRvTFmtdPV=xn56nXrJt}-#2>UEldqR&0PBcpq9GDC;;t@(6Rj4XMh86X6k^?ak%3pPvaXKla@GlJ)2KKyzIwd6I9?PD(og(+%=8*Olipr*?<oBdj^OHY=4tD*G~D(hS{;YlBN}9kMxSQT>WlTcsn+c+wLUo+3V4e^+-lGssjrHVWe73=Ouf9@kUG42Y&6BwqB6n43|t)ugCPqD0`v``5+Pa16XN{U&%o7X*ARCIgg3oEcH)seKqX|e_C8_IWNLs{N4iG3%~2!Y!PN`3G^9`62%$fMt7pD~bUERi*5lPHp*rHG!3}`S1H8J(kEp!)Qmzj0>UiZMpGAUwP#@3())xTLv}uu{fp$1L6}XTYJxVjIGy_<doe9ngjRvmZfLNz`hujcdDhD<E1HgI(pa)<*SkB>4r$YEy>b;p;mS^zl5py;YxQiq`j+Um~7-jw$q}yQ21Hif@vHWjm0y}lReRL$U8&CmcR9u_^tV?(W(p)q-j9u9x?s6baLy>dLGk|s4y@1WOh+yCRODxQl5sdT{^GzVu7pWAf&x9Dz1sx?~B0r9q9ccm)X8`LGoeK?lvh1vO1Zy<=Hl!S0XPSYlbKv-S(UJe^@ahGDoiH$D(T#li9<PoClgJMiMA=c%7y3mN8L<)+c~EUXfUDQV6fl8YN|}$<dl}Jdts2Nllo`Z2vM^<u4AI}~h*+2MY~GMg`b?ZbtS86;6d;ax?fh>ts5Io%iBQs+W+3a<ELjvuyuSlh0J)XVAuUjFF<bjGwGdx%>tE|3erve(4z|vI(wBy<%OV4_F$r6z+@Y?B*J>D)6}FD1+F<LUl@7KJ0CNSm{upfCZLsx72X=t44*MhZuyxr!{-?v%b!!HSehIct3*i-!j3ce@_)*w8{o;NJY+XLQA-i9Mt!F}PN7%aPqt$wXt(Ugp)(e%;;MTP<>GEmZI(f+-!>wE81-Ny*v$a>iuN${cZ)msT*6CUQW4LunY3dVheS@tN)?8uh#FfepTW@x6wAAJne;l^Hu7GyK#k5C&k5@eXGvGS8#S?JdXzyj*I>kb(YyisQehjxxj-YI~bxEBaw_c;6#*eslx~cydZoRFGy#!nb{9)4JIdGk%XxV`4_$0RBOui=Aqc?_C)D^i7p1H2b^@Z|@4Y_VLu}9>3AWCqAu2W=S&-*fTUC-uM=(+(mRxXC${7-<c|Aa*BPk^r%IE2_>hg+voiR77tXRSSM9XqoDEvG{5=it^sv7%SE^6(C~ZVel@H`5$$9Rt~KNa4^WLrl)gY*~T7a<OKh>y>7vJ8mtXL)Qr!we5{0qMydDGg`x!_yQ(Hj86wldsA9-3cDV}5@iQnl^(pF$oH){ff3|m1YRf96~hh}?!fC*sO9a=Foj*G`&I0*1simohK4KP3gI{fUB`xM1M=CR>mtzHwsXvW2D&bT*JE$32bDYQdbXZ|D>^w&LD!`t{f?Wd9dccEN%A|YW)8V-jUV@)W9BOp)hYYCGr;x2)u$CM+q#gBlrbY${02MlQ@C~PmsB<oK-Yz~&{Az{vXG}x>-6JaHvDbZmVx;|=v@05kj)6Su49m{+3BKhh;PR7hFDqZ6ly(K(eMi>7ZU9h^=`a0YG6Ntty?CoN8&Wu-*WUfn5uN?G;E!6q;P_Scd&Ivx8(KBAxvQaTlXU06P~a`trL!3`+89EI0afKyb(8uOX@M}nPCtcw!6(?)+vVCn<#X0kwQ2Emg||sDa5)V++PwAL~z4NM5Hi<Sx;7Zxht(6v!27=iXsd~J`6DHbd=l)Jhcw9PR7@5Z{{h;y4a=e^xc6xsXGjQXP7=7ID)J@L(uK|>KKEeKSx|!Jn)f0cZ(5bof>R6Knm@cbt{(Mfj@JYb!0)?_@#A_^+=Q34N?<l5bNaM{H{@JSMRbg;%M*AF^5>M)q2jaS6zEihLgNoP=mzK2(nH}BkaeNI>@@U+TIR1PeIo49P*A^>)NSG)Zq879PjfKWF35M4%?3(K-QNHXD!3tPhr+Gb$&Z;&3Bk}LbQ3K)-;7#$9qVw@5!)Z)}194)(;GVzaz{#7GvC{MCvf>mhaf!9QEQIVAc(gdg`InPrIO#c-r-ao5HLEldNw0=^*PKcOh)LJWoN^3zd00kh1oW^<>R(?I+|Z$a-Lo*lrdclf8&ekKSFmG)zI(vAzd7W<#u3w{}_K6L}7?-d3Ez(Ddez#nii?h%=aVN(AUwziOEdvtFF@n+6gU<tfm*p#%06eFs{{(cPCUbD(u3pc}gf6yaGLzg5ThIm~*shH<;(IX<HC^sZJ1*8B*w9)WSap!;>Zz+QIU@8&@3wOR@Is_ANnT9;HRZBv7T8mu8|oesn&IT1V9x{h&|6ERQW))544Z*6h3p&~+rfqUD}3~oK@LQm+{<=EpvN`^|Z?aej?TL-X_U$7f-NK!l5jdQT|M4zC&$wTa`uPw>8d%vUl*&erU$?oL^0WQ58Xos*1@G00j)5?||zwLX?N|(g#%`gXBH+OVvi&h7y_0}xCz*7!N&PS;A;AjRjUXe1_Qcf$jDbRXs<jr4zn1k0W%u_NhEHjvOfEr8M$v5?&^+*hIqyB+eHUO;?hLUVq0pVQ~LF}^RUH8X1%(^8jdbPS?)|q0kxxg;XLDnNM_nu)k#5$3QWqr>L>VHOv^-36F5O@Q!6HWrBhCB^f2esli<D<*``mn}Nx84QE*5cnE(zO4O-u!TT_xa(?*Lmt+Q?$QX$hx<r0uzdMfO;qtA2q67$*3Bxt*o^`OTqgA?M07BF>=Ge3cxgjb>KjC1WN1-q@6gH6G$3VCK(RHPP+~A3*5!Vuq@Qd8<3isB8iE>&`d+9+ISyJN7Z$NIQaBLHVh?QZIm#zAq)kua?9FQWFkWZo)EUgs*QF*l-PGsI7qpop%A^{5COF|<H{Az7%^Whs|7sWgAui<SIq6BJ<5vh1mR83(85p^n|bTWYc8oR)&P_50!JNf#F@?8W$)nLnP|7dMuDu$tN=|?F+9MUHh@!Ls~s>eAfk~O9HdpfK_@wkW~Nfkps=H1t#zA=bz#}Yac3Igl@-*wPE}rNvhvRrpK4di<Xw_j)-Avg><cE^6KT*H0LzStB70*3JsjN7P9JIXKi3IYMiATZT90wqtYsZ!vrU}_3qt9iE|#;f-Un`lQpRE^>SAT{%+f&116TLVl%_nBM4OFMcV0ANEsN;l2Ew11639l2OxpNp&|Q?5$8C~5A?TJ@L~U3{r2}+jUpAgPu9#W__-99rvCWDm&zFFJQZZ$7mr3Y38v|5q9I=E)V-7Ae*4DwoRw@l?Gt>^EjD;G`$YWbFu|V&PFOH}&+9E=@IFn3%!(9&ce34dg43KG*wDU@cHi>TIKm8RD{6r2NrZv8iJ4|i5gn=QR4L>etgYcvcxwOU(WH5;XQ0HyCVj4CDTAobqiaOt?R*PPPaS4+NLtMf1xverITI)&!!P{RE`4!R9Cnno>trjo_ni%d^I8B{NhDIg7&S~n^dfrm^9)IaH^-TXd8nD%0I8D8QMro4H<v-svb*dsWw$46G9dJ{#JNpr^db1d>{`eP7Q+GD(u&fi#|Kq2rN4!@tu<r6#GEH4?r|g$i$bI>F>b>dzQ^4wcHL{yH2j_99lF<Dpd_x;GwphdJXJB>a>LS!F;fTce=~WWan`={g5vA**-Nmq?fx`-EkbD^wNl0?(RqV2gj4Iv0$A;Cw06B6mmn$RyT!~x>k4bZ;F7ra29N;J#&BJ9A6%vf9wUL+$`0<0o8=AM#QXZpDUp`SE0Yx#%5q^*z<vZj819hEc(50IOkJ#5oMC3PZq4f068%}N$e;I8?V+>&bc~F_$S4d!^N)j+8+q%Se1r4;fZnU@dqv3dcg+!!#zoZXMHmIgKJ|l*Uhy#N;47#5VDkNwdM1>hy+I}Rgqg9A?)QHUhViP422@`>_3Jrj$>ywpKOc~-Uwl+~Ak%AR=(<G|kKOBMYNE<`M%Y11QFm)a<(#8lalX@%!uzZTpK>4}}kh)Jc?KRsNsL&NXRWMD2rN!<r;6#N)1PMo14D>;tY;x4aTL&SMFC$1vUn9ZTQ~IkEP#~`B+L>trDn`ODsDqUBphO~(o{=G8DVJk=Rx9{JqXc?v53&AzfkZObg3?f0V;w?^RzxIbF)E0|*}q+Z1mG%0Nq`v_#dTPuLU2@~mSW&R*siaSNWgVzXJW~rr2{I`zeG~l5Kv_>x4bWqz&|3ks6)rd?8@7uA{s->ZFcjZ%&RYuU@il}lmeN!d_)%3$nZlS7?HXR+8Or+5|Z2^CV<qSgWOT(Xw%UwFzF0Hl@kRL*6nA(Ycb2{D7&qilo6>mS0r4Vt?uQL13#f_wZzzQA~Pd8>2bl+wV8(gpr9m?nUg~Iu>)F`t{!w<p~tivK*0Oj2-*@->g{O<bnKrlDQ>ef%`_&!Gf^2qD2SBGVx^v4y%TssTJ_Q0fRfgU!U$?CnPo)z8a1q4%v`4-LzK=cFw5oA2s-^_1|(y~97j+G8_{6{)~V8;DU3)As*|e*JD2YH7O;9b+e~>m617a!MbL<c${FicaZLT;+KP>Fcdf9c)QQ3fYUM%fQNrfCnz3kPO(zh%{fVjwnTb~WO{QLibA+2wg<z#WjO5hX6IBs1xhXsc4M&f?zWfEPLJ@cvY39BtB1Q58z`}^mbj=7vPZ$D*xyS=Uwl9fDaB^lb0%k{WKHihVnyT7ySY|3BjQMH&<cZ-Nd*%>w!}Rhr^o=v+5Qd_*ZkIIw?Z!1wbWdYCIzi_WC(0qPh^@y5u?9cLOJV|M>f}Tqd4$~V${`Yn{%SZ%F8XQ3vf_O32Xt>QOvmY~A#iX3z!1fh>^tVF=wZQzfdLLC0t~7l5^`1NKn+0YV41YG@p$bL3@Mk1VhFTIC8AWIxz2{g(6`XVi%o*MVhF0^Jri!NaPl}9hwgb2H5F@)Xu(V|1X)o`bEeR@ZmKmX1gv^=Ddo9gq8cLF$WJ-Ygs_&*q|4M^u?2d$#$~31f3g8oi0&HevDcDyV6QY+BO@}JI@1?JB=c06@9exkP9nkjLh#B>V7}l~1OKQ~Pk<BX6x54YCQl~{U#wfMpQ(jN93ini?Yrw67p%u5AuHL6^514kA(C~FG}9f=`zUfST{8nVKn~>zygJ?mF?<YF+0#cg;7E=W{c$v64{4?rLZ`|Mb!Prq#H=r@WGpwR@XXA;iAo5oL8;iX-T*L93pz3+pfn<_$R)zY+2Xzy0*oLjg9QFR9NW4Rz^zvC#RRs|B!sRMf;OGB!=omGUMQUj!5tIn%QSS%gRFaB43Vs`%;u%gsp)t%l*CbTX<brsohXLjAnBr6iZRc*I`FSOx<b2hL{h{Y<CE;_Ata*$COVzIta0tJK>@vS7jP+c*m1uvhoE`dIv0%=8^;;p@)QCvB2OK#E2FZht{#H<g4A1C5Bwt=>dr7@8$G}Z-8UxcA@CM$mYyfc*eU)D!^>${)>fYr^$^iw8We5NVYJ7sGmMkQJ-R*8W@VxvBGGz@Y%C3g{IOI_V%W)8BV<n=#DAH3h_A5quQd_Bdf0lVV*@Bk+MzN_2uv+yn(N%?l&wV3kesVaYEVzfwrC@j>5Xec?f|Y!rY&y$s3YIM;?^_RQhOB$sSO^M>64=DFoOt_yD+>q`4t-Y8kiS%!KR*Ps@0mUTS&M?gGKLHycHcwn@dAIGorfMAZ3(V^=_MZT<c<+&@L;D*A0hHi_sO_4Rn5mqmmb*Yd?#LVWgD}&6}7Y9Sk1M2ra1$kk{0EEC!z?+~HTaZ}V8I)qbV0qZu9;IbGt4M6a?RR^Te(p%qk3;uQ11u-`h!xMH-)McO%AQLHR7J0=R>vONp~%)9}~7wFi)<JMT(uP|my@EKZ|+Iwekd-}A{&&+O*Ne3%vomPtyJ_cGRg<&V7zY5Grvp);#-~et~f3@}xu%3$6*MPEF@Ios@oT_cxP0W^WuxpUj7j14k@eeS@D=u7S=6cEmzjX?>F{)GYx-r_!XIl&hQ_AV<to5(6*8elkT7NkiI}2FHEU+^CZK!7KaO*y<1VaI-;T)gg)&m)I%4+ca{LdJ-ZeEbh{a7pg4~AH+^eNijOM?Jymyl)NG(eZFB6#V0f_Xp`dpU966S7Om(!tz6RY^PFS8`L}ux-KhoiO{9tfQC-Rl5BgJuC*uq#fB)XOgmPyHJhRO@#e!N0_%|*^xilUCzmhG$<L4+pfD9sI@cPVO+~#dSsuIT@iM{?*Qq(YQGQ@+zQy!#Kd)H1rju^Ss}|^!MUd<?{t#&a#Gd^k}|ao-k&;(lup}WDFak^my>1FwB+891xxKl>=BCJ$HuvGIV)>*I#l0n)!fHuQKr0P*~gO&JghD)D|_A&lrKz$wQ+vl?*P0sF>xLAyr-68gMD;)60_y^>A;~(fY-sUmkexZMcW=}oVNKX@A%9%(LLN+!^$q)r^0rws^NZ5AlGy`GYf8(8{N^uJw}?aRy|>1CUUcIwiVTGKOJW$8*8=w#LKB!&~t&{&4xuh=FBYxyyFz}L<eyj0N9=&c3sC;KtpxM-woPZbg5aRM=YofZZ_zqO&D~?NBGOBSv@0NPEWIS`v_~Lt;}|B<#K8k5gx7VbvUe-;_h-<aG+-T)T|>r<e5D(x)(`U$?em<)OaZ~i`?-{W80|vh|Dal;e)J{UoNL+9W9$J-Zs<+vYWEcCw(wL3U|rbb#SELr`C3zf|*wqcl1#kG=1%|vlJA{H%l*y2wI%PlZfyWO~jqm8`M06W}^6)yd$o1A7<>5vyO}b<un_J>!|s?Ex9ASh8g`sdX|A>iKc7okLz*k4byuUA87)&PK1{^rJIy0J!V#3{AnWcM0(cQ<TCOrEA@7>BycqHiL@s&v=$~|C|}p-VO4?Dbh{n3Im(Q630ia#!fR90$DuRSUb+)5xn9oDQeKPt*s#hacd&JaKI{xVu*kX;EybarBzExVF)7V!JG5>jw~rZGM<-*F5F1N(liO|Z_4a1-{&J3%K$Z1W+tH!NdKD`oJCXP094!N*ZBN^r-T`opiq0K5J;HAvbF^f!t$<{c5q(pJRCYl7sOqOn(%L`=261h&v`d$W>7H6;O!N~+<VgJPwtP3w+w6gprSB#>iers2G-)@yJEzE|6{fQ3+sj#6NC!C2z{^@yzKqszG8jj#{Et~$WKLR6sLZ~TfG*ALu*^aIL6@XuP!TiCcOlTVf&tjn_FfroXha;cwA{3N8p+%z#$>1Gonh)kQ*n}}g%N5S>GTtED0piA<gH%L)0+Q6wZhn@W#B{&Pd4qutaY0?SVG=4NZ*J8mVdcVR+p!R1Lati(?K2SJKE5W-Ls6B6SX$TFqOTPS63&8*<wxP*Pj+IXKEcdB_@6B_DokDLSOma5u6ycjvUBA=I?6mln%-4m{)&_B246Iv1ut8ctHnJPLy^XI526uG%Xd(6i*H8u`R{V@V+M#Z(`6oAES%>{wGH!6t~!@fXxWJoTVlHjK@D9@9n0sOHLe<CP3@-U&lj#!TGi6yX7Ry+{B=D6gA20q0ML|M^856z?A4xw5F&5+`V8vfib8j^Jz3i<d~zy*I+W`iv}4u#?y+Ujts{nE#j6&M|*>ij$dSO<r6u^QME*urRB1Lj=m7o3I^6c1+{AZnQ7Xu)7HPHX@C3B^@z<S+H0x)Hh}AyfhqI@VK8BHKO4ACYa+P;09{vbH1nz$B17|65zM#gH7%e*HSnn;Go`(QD9tv~i}p)n;Cdu;YqORp0-gn~C&sOc%V{G(Hp>h$W@4h@)^Xbar4w@zyp0<kz}6F$={j?pUK_q7Y~5Sga$%B5H1z5WZk_(`=X1ruty>{J8BMoBOs8<`7&*WK7_a31wz%~~wV#<DUI#nIttU#&J#%8RUt!gbL054b$NUm*onFh8qQ8{Zh6@V`Qc94^HZD4WucTiAlnUGMN6p~v4B#-H{h7dZ#v`>rx#b3fodmAC0+5X9@9Q#TICXxc+wCJ?0Jr|{JYxNq<JSMSBi6|#M@xGDq5<nkN4OEhFC4H=+8TN4f60J#9Rw4L4Egz68L)m1S-1J>Wwl(W;FyH0|NH^#lJa_D=ZsE&$$)jST3vbi7Y<mD6q#2#!~SO(u>K2i>v65~PgIkL507OMfuSh6*kbhxl=(i#tvew8ZdDw<{2bi6i55a8^tJ7pmdO|kKovbwC#5!nTen;!L*^1if5)V>#3<R+A}!&2_iq4O&oq=^uA7)7^bLb$vgz3+puIJSo`S72?$u$BN&xracr8Y6IGAMA1H4DAgN>G0rXL_3KswaA_FF1NevC&=GoW>vjOgS=_f;}H_E2GriOk-O*=9iNfs;*S_oacl4y`zkSm+oujEs#luys^Q#R0VGx?OG`i6)^yeUFHz)fwD6R)K6YaVl!s_i-X7xT5T=b!nIZu4C^}q(=2%*JPUsuVmsAVrd4pPK#Ee_ZWJ|;0Bd@va>PiWJZjNih9_(1V3{p=|6$%b&Oa#lV^mT*uxBNowgm!m5Z22H4X4NWVZ_Cb8eIz8UWYn$(agudg~yiBQ=(SwM)@0!0ajDIt|!qpkSqhxi2a*BZ*;mBv#W5aNQ&79a%A#%Q3M?Z791IU(wfU2DgrC1&Yr_=5D+?_|0ZRcIXv8C^8w~*1>Rte#@(S`|JTtDHe>QEE^}*8QA(_or`G1iUZgUs0UfuDyhIxK(z<0M{@8U<CvB<ONU$t*0r6MT@<Xj8PK{IoROTAO1azx<0-Zd&C_;G@@EFK4kuIlkl>5108d<5<y48ss8bpxn|jPTs(?s5{dY=NfalE_U+9V+=qNA&S{G%?6Qhaq0JBb`7D~V<xrk*3w2p%$(@@qnty~YFb*c@$^)vREKXC%JE`p8Z%rkShUDxXX&!gcR;|7ib(j96Y)L>-xJAP_#T`mk^1Xhqi8RXe!VC#BH;L38PptLS2RMv6h>tx?Dfm(Ng(PtRPIdr$egj9SFiX|a~3D~-hI-8hh3~7w54@f&od+8sWNAqw8xOL{wMAEZ*PAQjT)SO%ftyGyeA}KaX9{0d?D(`IEbnujM9cjCnV?vGuA7ZAXKMo}-F3~k2c4;A92>b`*23c%*qBH_7VXC)L<q^70iY$8@lG<n!HiKQKW3Ds5T(ad@cfeRZDI7`<bXdzwJO4y6zQciJ!s$V1Cwey6baQ=S8|-+5UB`u`|FI6kA4d(*w8TURanez{>K?lurEo>^riw~eut{Yql)-dv*}5~W{9|EE2GIfB>e3~SojHn(J7M6U3lrFN+B)Sx$(W6JJSL6-?j?*}3buor>E$1ZjT!`;ejYXV6~y>8NXG!Gu}t9C8JXb=ZL6fEYu7pgD6zL*j4}*dodK}>HRKUUT9u=TgPF$k^u#3bk@_3p*GcMm0Oc4?vBR$yQ?*3sC=Ho`uSaVkSFx93=eATj*;~&vnT*lT%vvYgS*&**PT;Yiv;oy>&ZZ46qmJ4=cpXK`JOqHT0r=Q)2ykHr3kC0VIBFB<b?uiXn39Sz)sOtQ_DiB&h4sJ~6j}_>>qOd!u0q+N$6XuXt1?EF4r65oy}np$NPJ1D&tsPrF*9xw*kikx8T7iN5*gq^A!>6(_G+JW99(cRB=RS!A~;3jSW?i%+Ol;RX;3?K=K<`R;tYJ9;bGSPfWUUAtsJE>!J@Q;98#UYuhXn4xV76E3aOjg;4$6{*dQAJ)Cv4LhDk)eWZ9<f*pp92I@q0Hz4Y_Qx#|JzF*j@b9|@b+zQmFe7zaWv&{L>Pz}Jy15qw;tmr17*m{)3%61>hj17DAvESg$ogoIk{GWr-8hOGmiIn&G^Ln~PKWEi7M=$B;BED~lkaA-5&b%!P_8OeyaJ(4(FCXp)9Xrq&6!0QY3q7*$ivRKEeF=nS$P$dAlTS_zNb>}G01?GS{KE@8{f0I#^O)6uinLp(@xFrDEV(EuTdf;-*Fp6Q+e{q0a*G=1W6r#hrp00MIks_c-UWSbr;mcJ;d<C$7t&I2zV1EI?PGMJ^1h6xKJFftC(U*ZhVF+tJ47e0fgaMVG0oWVk@%#k<d)ff(TFU^ky3@i?(hk6GMH@dEz@B6Q82We&U^feI2eA8XqWMesbvl9kBK$h7V0!?2&DKZ&!7qEb1F#d92v7KRx8v7~T_nZPw5*y1u$O2nya-^&L)-A{1Py-u`1P+d*T2qO|976b{zYKyh3tzp`=?Z90Aoi(%MHzm@`nz^UL{ZgHi`789{(9I_H3OWw(9O4G|cQJ=ARG^nL)9W11X^g@9iLVP{U>=(~7dqfY=$LwGV+!c`%Ml+(NrXd&E2gVz28I*lo7lu_0r`+@f61#w*tu4131hO9Nc<4q|7B14Cp8&zCp@Vh1W}EnIAXY3)K#Qo&TZ*~q;(17Wx3Gi@*5?(*gfrcQM07`8BlV7K(y2Bz!6)RA6@*7n_oR89fdnaJ5*>Zri;Nr_gQ>ox$=3;^t)y5tpYKfVL7S0c%@u};GP@Cd+8{H|>Xb>EGzH;b=eN>J5QX8`Q73ZSSBTu}xM<f)M&HcwitP9fN7-FCu~_LwOgG5N8e+9(*Dg0Nfb=M%cD_VE*1uQI>^kZMd*7<T+ow<EER4y%ZZYC7{2v0bJx?11$A4pNUjhTZdqvl>I!W+3dDA;NCE?!Nz@%uy@9SO@6VDGa-aJd~FjXqX~QHdu)Q<T?dn57u9L+jWPrpr$w@$?F*OIsma#^1PH6WVkap-Y&!aOn-4$o7%A*UfK1gXxMtRJCvp3TAV?#OVoR-(zc(_H6pPz$9j%!3d2s>hu?7}9i-bDr#AT!27JAYVJDQqfX9wsw(-Kj^wtL03{xm}T4K6g^mLURkx90@=y7oh#ZHr)_JVk%Fi5PjiN`dFV#ix>FG>kl)=HRFN`yLvVy8^6?OLXXlm^S3(MfUCJ7a`n$8jzFxa$qZ-f-XWe)Wkmg<`KX5$op*?;v&>7BnW@Fn_B|f!K+e?3(pBAs#Skp>PxYfKNHkpx99{Ih|$_cPMtrO}W6)`orWjg<_{+SlFNO*u@mBmG)<hB~8KDGd-|(YV6A9G9^kIG3F^0d$z9j-B{f3_JQ0L{03z`h^r|SJEfe1UNaktoi;{3GfAP2aFqiTyA-!SnRwkS_XSzFnRtT^)B_N^lvTzY=m6q7h#l<0s`x{TQz-Ve3)zOR?m_HaSf=l<=%Y<x*ggHjwys^>@ND_z1iGl0(7S^&!4ZfZ4?4eKM$nR9?7o{3ehS1+!-SJD-*wIa5kRbmPT6G%Qy}(Wd6sR-9xP3Xp2_DZQjK*A#?F+bI_{C8tDqPN+^#9{DG)m&Da%V@)??|M#O&Y+M<{k1)Uhk*zI8IpOmP%5iwUYt!PpCNfZZ4D?wTHzk%rO?OAk{pc2CV`4@BNk?3DI+jOjr5HB7<SW$G*^yl4+&r<|iUt4eRKO~Kfii;?!uD@RcVG=vU;&gO=X8ukou?BJVT>U+dw1I~pEtbJq($6l~%Uh>idUVS@x>7#PI0gl~fA-1Oue@7g9G7L<hoRIMaQ&4tYPu;sexDLq<>}Ho0BPV!(WXF<Nc7T5DpzKTuqGZ970mxHWb{f&2PI820PfsT~2W3ZVrM+uG>7nf421z-C;&)S6cEDbHH=;b~S^%(RceLi9?6MV@9=`S6=&<ZS2%159M!iUeP<HCh{Gf}*s$Hv%w%YkHPJ!7$kt}=TtWI4!3zB4JpXI@*sS%bPU9lM`{g4bg(tt1l;WY%u51{Ofuv=bofGH9w<#aCtlYWF`*TEwUwiZX-RR=06w$N4}W&4M3U){dDxqG~Q{L7oG&+l#@38QY`a((~#?r{x)e!jc?)90Hv=NZ{GMEdUb;qmtF`ti;62R+1_f4Tbe&HMXLKfL+=>f!sFhxL!&eg632_WJ7aX8X|Fzv$OLe!Bnsk;LvFEE0S5?&|UC&8Pc++5Ym)`i=Y7Tzz`f7rpu6=7+a8pB}!y{rKkU&sVn}uHJsoN8Vq3c;GW1-hTe!$3OD){BN#4>A!dHZa&`JvHv&gH|T+0{qMi~hyVHa|L4E`SHj2N-(3Im$NO8o|M=<Z_U`uXk8f`N_2d1+=TA5G$^Y?pfB%2~P9MCxx6`|S^WpyL-OW4w=lbfyhrjHP|8RZ(kw5tF+fjdWb@%R@n}4;l`{OsCZm#b?>94+7xBkuj-G{&Ymv3(V^!e(;cbt_zdHvz@!|nauH}CHC{@wlKH}7s9Z>}Hpryq2#@4k7szx$*9@YA-IR(*K&SEA&%KU{tK%bSm%?(g4ov;TDeR*!KVzT4jU?h_jJpKm_h-F$fS>E=Dr@T<GW?{DwE|NeIm*Ag4w9Y6f=`Rxz44?K+s<cA-im{)JpyQ}5>l}xev{`y^gTi>UABMERF-ZtIr`z6Ke_x=je`RV52^M}VbAFm$2*B{=0e*F0P@!@wLuI_Fges>*yrw8P}XJ7fd>-!HMwAY(=XRrTmUFP*aY2#0eK74;A9}7qF`s(f5ci_#+wYz>-u5PaM7}9j_ua>u77B#@&_*O4UT;5!VdgJw!*YC+Dy$$94e)YP^+dCfc)$e6NKE1d-wuS7!>`u6EtxNwc;`?82M{xSX^(~nak?_s+=f`t0HU9YPU;jV6xQ-j;{r~^'))
assert hashlib.sha256(payload_bytes).hexdigest()=='c6408a47c73d845a0054a0c9cd5c7edf56cc9e4a0a459b3a4d03c5f0b7dbf3d2'
run_robustness(json.loads(payload_bytes))
