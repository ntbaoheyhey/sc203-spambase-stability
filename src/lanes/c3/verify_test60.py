"""Independent primary localisation verification from prereg and data schemas."""
import hashlib
import json
import math
import platform
import time
from pathlib import Path
import numpy as np


def stratified_plan(cohort, seed):
    rng=np.random.default_rng(seed); plans={}; order={}
    for label, size in [("vocal",8),("no_vocal",2)]:
        members=[r for r in cohort if r["vocal_class"]==label]
        ids=[r["source_id"] for r in members]; groups=sorted({r["group"] for r in members})
        assert len(groups)==6 and len(ids)==size*6
        blocks=[]
        for group in groups:
            indices=np.array([i for i,r in enumerate(members) if r["group"]==group])
            assert len(indices)==size
            blocks.append(indices[rng.integers(0,size,size=(10000,size))])
        plans[label]=np.concatenate(blocks,axis=1);order[label]=ids
    return plans,order


def summarise(values, plan):
    values=np.asarray(values,dtype=np.float64)
    assert values.shape==(48,) and np.isfinite(values).all()
    return dict(mean=float(values.mean()),ci95=np.quantile(values[plan].mean(axis=1),[0.025,0.975],method="linear").tolist(),n=48)


def point_equal(a,b):
    return bool(abs(a-b)<=1e-9*max(abs(a),abs(b)))


def derive_gates(primary,models,complete):
    gates={}
    for label,stage,other in [("VAE","A","B"),("TRANSFORMER","B","A")]:
        raw=[];aligned=[];metrics=[];veto=[]
        for model in models:
            r=primary[model]["raw"];a=primary[model]["aligned"]
            if r[stage+"_minus_F"]["ci95"][0]>0 and r[stage+"_minus_"+other]["ci95"][0]>0:
                raw.append(model)
                if a[stage+"_minus_F"]["mean"]>0 and a[stage+"_minus_"+other]["mean"]>0:
                    aligned.append(model)
                    if all(r["loss_"+metric+"_"+stage+"_minus_"+other]["ci95"][0]>0 for metric in ("mel","visqol")):
                        metrics.append(model)
            if any(primary[model][mode][other+"_minus_"+stage]["ci95"][0]>0 for mode in ("raw","aligned")):
                veto.append(model)
        gates[label]=dict(raw_geometry=raw,aligned_confirmed=aligned,metrics_agree=metrics,
                          opposite_direction_veto=veto,pass_all=bool(complete and len(metrics)>=2 and not veto))
    verdict="SEPARATOR_FLOOR_TOO_HIGH";reason=None
    if gates["VAE"]["pass_all"]: verdict="LOCALISED_VAE"
    elif gates["TRANSFORMER"]["pass_all"]: verdict="LOCALISED_TRANSFORMER"
    elif not complete: reason="MISSING_PRIMARY"
    elif any(len(g["raw_geometry"])>=2 and g["opposite_direction_veto"] for g in gates.values()):reason="SEPARATOR_DISAGREEMENT"
    elif any(len(g["raw_geometry"])>=2 and len(g["aligned_confirmed"])<2 for g in gates.values()):reason="ALIGNMENT_SENSITIVE"
    elif any(len(g["aligned_confirmed"])>=2 and len(g["metrics_agree"])<2 for g in gates.values()):reason="METRIC_DISAGREEMENT"
    elif not any(sum(primary[m]["raw"][stage+"_minus_F"]["ci95"][0]>0 for m in models)>=2 for stage in ("A","B")):reason="BELOW_ENVELOPE"
    else:reason="NO_DOMINANT_STAGE"
    return gates,verdict,reason


def run_test60(payload):
    assert Path.cwd().parts[:3]==("/","kaggle","working"),"Kaggle only"
    assert np.__version__=="2.1.3"
    start=time.monotonic();cohort=payload["cohort"]
    ids=[r["source_id"] for r in cohort];assert len(ids)==len(set(ids))==60
    assert ids==payload["expected"]["source_ids"]
    models=payload["models"];assert len(models)==3 and models==payload["expected"]["selected_models"]
    plans,orders=stratified_plan(cohort,20261118);vocal=orders["vocal"]
    assert len(vocal)==48
    index={}
    for row in payload["rows"]:
        key=(row["source_id"],row["separator"],row["aligned"],row["contrast"])
        assert key not in index and row["source_id"] in vocal
        assert row["region"]=="whole" and row["stem"]=="vocal" and row["contrast"] in ("A","B")
        index[key]=row
    assert len(index)==48*3*2*2
    mc_plans=None;primary={};comparisons=[];floor_checks=[];loss_checks=[]
    for model in models:
        primary[model]={}
        for mode in ("raw","aligned"):
            rows_a=[index[(sid,model,mode=="aligned","A")] for sid in vocal]
            rows_b=[index[(sid,model,mode=="aligned","B")] for sid in vocal]
            floor=[]
            for sid,a,b in zip(vocal,rows_a,rows_b):
                raw=index[(sid,model,False,"A")]
                f=max([payload["calibration"][model],*raw["cross_separator_c"].values()])
                floor.append(f)
                floor_checks.append(dict(source_id=sid,model=model,mode=mode,
                    match=point_equal(f,a["floor"]) and point_equal(f,b["floor"])
                          and point_equal(a["calibration_f_s"],payload["calibration"][model])
                          and point_equal(b["calibration_f_s"],payload["calibration"][model])))
            a=np.array([r["distance"] for r in rows_a]);b=np.array([r["distance"] for r in rows_b]);f=np.array(floor)
            vectors={"A":a,"B":b,"F":f,"A_minus_F":a-f,"B_minus_F":b-f,"A_minus_B":a-b,"B_minus_A":b-a}
            for key,metric in [("mel","mel_ssim"),("visqol","visqol")]:
                la=np.array([r["self_quality"][metric]-r["quality"][metric] for r in rows_a])
                lb=np.array([r["self_quality"][metric]-r["quality"][metric] for r in rows_b])
                for sid,ra,rb,xa,xb in zip(vocal,rows_a,rows_b,la,lb):
                    loss_checks.append(dict(source_id=sid,model=model,mode=mode,metric=metric,
                        match=point_equal(xa,ra["loss"][metric]) and point_equal(xb,rb["loss"][metric])))
                vectors["loss_"+key+"_A_minus_B"]=la-lb
                vectors["loss_"+key+"_B_minus_A"]=lb-la
            primary[model][mode]={}
            for contrast,values in vectors.items():
                got=summarise(values,plans["vocal"])
                expected=payload["expected"]["primary"][model][mode]["contrasts"][contrast]
                point=point_equal(got["mean"],expected["mean"])
                status="MATCH_INDEPENDENT" if point and got["ci95"]==expected["ci95"] else "MISMATCH"
                check=dict(model=model,mode=mode,contrast=contrast,recomputed=got,expected=expected,point_match=point)
                if point and got["ci95"]!=expected["ci95"]:
                    if mc_plans is None:mc_plans=[stratified_plan(cohort,s)[0]["vocal"] for s in range(20263200,20263220)]
                    intervals=[summarise(values,p)["ci95"] for p in mc_plans]
                    sd=np.std(intervals,axis=0,ddof=1);bound=3*math.sqrt(2)*sd
                    difference=np.abs(np.array(got["ci95"])-expected["ci95"])
                    if np.all(difference<=bound):status="MATCH_WITHIN_MC"
                    check.update(endpoint_mc_sd=sd.tolist(),three_mc_se_tolerance=bound.tolist(),ci_abs_difference=difference.tolist())
                check["status"]=status;comparisons.append(check);primary[model][mode][contrast]=got
    complete=all(c["match"] for c in floor_checks+loss_checks)
    gates,verdict,reason=derive_gates(primary,models,complete)
    expected=payload["expected"]
    out=dict(status="COMPLETE_C3_TEST60_PRIMARY_VERIFICATION",compute_location="Kaggle",
        source_ids=ids,primary_vocal_n=48,comparisons=comparisons,floor_checks=floor_checks,loss_checks=loss_checks,
        gates=gates,gates_match=gates==expected["gates"],independent_operational_verdict=verdict,subreason=reason,
        verdict_match=verdict==expected["verdict"] and reason==expected["subreason"],
        seed=20261118,bootstrap_draws=10000,mc_seeds=list(range(20263200,20263220)) if mc_plans else [],
        source_order=orders,plan_sha256={k:hashlib.sha256(v.astype("<i8").tobytes()).hexdigest() for k,v in plans.items()},
        waveform_metrics_recomputed=False,secondary_tables_verified=False,no_tuning=True,
        official_test_outside_subset_accessed=False,c1_verdict_changed=False,
        python=platform.python_version(),numpy=np.__version__,wall_s=time.monotonic()-start,
        limitations=["Operational pseudo-stem result, not causal or perceptual attribution",
                     "Secondary subgroup/no-vocal/head-tail tables remain unverified",
                     "Outside-tolerance numerical discrepancies require a third minimal Kaggle calculation before FINDING"])
    dest=Path("c3-test60");dest.mkdir(exist_ok=True)
    (dest/"result.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:out[k] for k in ("status","gates_match","verdict_match")}),flush=True)
