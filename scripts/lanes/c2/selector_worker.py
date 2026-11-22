"""Run and export three paired input-stem trials using one fresh GPU process per arm."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns


def publish_selector(spec, out, summaries, started, allocated, setup_s, stage_errors):
    from iad.selector import atomic_json
    rows, timing, breakdown = [], [], {}
    timing_fields = ("row_id","source_id","arm","separator","status","reason","reused","measurement_ref",
                     "measurement_version","read_s","separator_s","decoder_s","inference_s",
                     "write_readback_s","row_wall_s","reuse_check_s","frames","sample_rate")
    available = {}
    for model in spec["models"]:
        arm=spec["arm_names"][model]
        summary=summaries.get(model,{})
        recorded={r["row_id"]:r for r in summary.get("rows",[])}
        tracks={}
        by_arm={}
        for source in [*spec["rows"],*spec["unavailable"]]:
            key=source["row_id"]
            rec=recorded.get(key)
            if rec is None:
                existing=out/"items"/key/model/"row.json"
                if existing.is_file():
                    rec=json.loads(existing.read_text())
            if rec is None:
                reason=source.get("reason") or stage_errors.get(model,"This arm has not completed this row")
                rec=dict(row_id=key,source_id=source["source_id"],arm=arm,separator=model,w=0.5,
                         status=source.get("status","ERROR" if model in stage_errors else "PENDING"),
                         reason=reason,audio=None,reused=False)
            if (rec["row_id"],rec["source_id"],rec["arm"])!=(key,source["source_id"],arm):
                raise ValueError("Conflicting row key in selector output")
            rows.append({k:rec.get(k) for k in ("row_id","source_id","arm","separator","w","status",
                                         "reason","audio","reused","weight_sha256","measurement_ref","measurement_version",
                                         "x","latent","x_sha256","latent_sha256","types","prompt",
                                         "clip_start","clip_end","metadata_row_sha256")})
            timing.append({k:rec.get(k) for k in timing_fields})
            if rec["status"]=="READY":
                by_arm[key]=rec
            track=tracks.setdefault(rec["source_id"],dict(ready=0,errors=0,reused=0,missing=0,native_audio_s=0.,
                                                         inference_s=0.,row_wall_s=0.))
            track["ready"]+=int(rec["status"]=="READY")
            track["errors"]+=int(rec["status"]=="ERROR")
            track["missing"]+=int(rec["status"]=="PENDING")
            track["reused"]+=int(rec["reused"])
            track["native_audio_s"]+=(rec.get("frames") or 0)/44100 if rec["status"]=="READY" else 0
            track["inference_s"]+=rec.get("inference_s",0.)
            track["row_wall_s"]+=rec.get("row_wall_s",0.)
        available[model]=by_arm
        breakdown[model]={k:v for k,v in summary.items() if k!="rows"}
        failure_info = out/"arms"/(model+".error.json")
        if failure_info.is_file():
            breakdown[model].update(json.loads(failure_info.read_text()))
        breakdown[model].update(per_track=tracks,attempt_error=stage_errors.get(model),
                                weight_sha256=spec["weights"][model])
    common=set.intersection(*(set(p) for p in available.values()))
    sources={row["source_id"] for row in spec["rows"] if row["row_id"] in common}
    complete_tracks=sum(all(f"{sid}_deg{n}" in common for n in range(1,8)) for sid in sources)
    ready=sum(r["status"]=="READY" for r in rows)
    error_rows=[{k:r[k] for k in ("row_id","arm","reason")} for r in rows if r["status"]=="ERROR"]
    off=[]
    for r in available["htdemucs"].values():
        if "dev_parity" in r:
            off.append(r["dev_parity"])
    dev_ok = len(off)==len(spec["rows"]) and not any(p["above_one_lsb"] for p in off)
    finished=ready==len(rows) and not stage_errors and spec["release_status"]=="FINAL"
    if spec["split"]=="DEV_FIT":
        finished=finished and dev_ok
    manifest=dict(design_commit=spec["design_commit"],role=spec["split"],input_manifest=spec["input_manifest"],
                  roster_sha256=spec["roster_sha256"],checkpoint_sha256=spec["system"]["checkpoint_sha256"],
                  freeze=spec["system"]["freeze"],w=0.5,weights=spec["weights"],
                  native_frames=1323000,sample_rate=44100,scoring_support=[0,1320960],
                  status="FINAL" if all(r["status"]!="PENDING" for r in rows) and spec["release_status"]=="FINAL" else "PARTIAL",
                  rows=rows)
    atomic_json(out/"manifest.json",manifest)
    temp=out/"timing.tmp"
    with temp.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=timing_fields);writer.writeheader();writer.writerows(timing)
    temp.replace(out/"timing.csv")
    wall=(perf_counter_ns()-started)/1e9
    result=dict(status="COMPLETE_SELECTOR_RENDER" if finished else "PARTIAL_RENDER",
                split=spec["split"],n_requested=len(rows),n_registered=12 if spec["split"]=="DEV_FIT" else 504,
                n_ready=ready,n_sources=len(sources),n_paired_rows=len(common),paired_row_ids=sorted(common),
                n_tracks_with_seven_paired=complete_tracks,failures=error_rows,reused=sum(r["reused"] for r in rows),
                n_pending=sum(r["status"]=="PENDING" for r in rows),arms=breakdown,
                dev_htdemucs_parity=off,checks_passed=dev_ok if spec["split"]=="DEV_FIT" else None,
                input_stage="released X and precomputed PR5 z_hat",common_setup_s=setup_s,wall_s=wall,
                allocated_gpus=allocated,active_gpus_per_arm=1,gpu_h=wall*allocated/3600,
                gpu_hours_basis="Measured worker wall times allocated devices; provider allocation lifetime unmeasured",
                quality_metrics_computed=0)
    atomic_json(out/"result.json",result)
    return result


def main_selector(spec, files):
    working=Path.cwd()
    inputs=working.parent/"input"
    if working.name!="working" or working.parent.name!="kaggle" or not inputs.is_dir():
        raise RuntimeError("Selector inference runs on private Kaggle")
    started=perf_counter_ns()
    out=working/"selector"
    out.mkdir(exist_ok=True)
    stage="runtime"
    try:
        with TemporaryDirectory() as folder:
            code=Path(folder)
            for name,body in files.items():
                path=code/name
                if (not path.resolve().is_relative_to(code) or
                        hashlib.sha256(body.encode()).hexdigest()!=spec["embedded_hashes"][name]):
                    raise ValueError("Invalid embedded module "+name)
                path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
            sys.path.insert(0,str(code))
            gpu_preflight()
            k0_wheel_runtime(spec)
            import torch
            from iad.data import file_hash
            from iad.ext_render import CHECKPOINT,checked_file
            from iad.train import VAE_CONFIG_SHA
            from iad.selector import atomic_json
            allocated=torch.cuda.device_count()
            def locate(name,digest):
                values=[p for p in inputs.glob("**/"+name) if file_hash(p)==digest]
                if len(values)!=1: raise ValueError("Expected one pinned asset "+name)
                return values[0]
            install_vocal_runtime(spec["separator"],code,locate)
            stage_dir=locate("v29-train-stage/result.json",spec["asset_stage_sha256"]).parent
            assets={}
            wheels=[]
            for row in spec["assets"]:
                asset=checked_file(stage_dir,row)
                if row["kind"]=="wheel": wheels.append(str(asset))
                elif row["kind"]=="checkpoint": assets[row["model"]]=str(asset)
            subprocess.run([sys.executable,"-m","pip","install","-q","--no-deps","--no-index",*wheels],check=True)
            roots={ref:ext_mount(inputs,ref) for ref in spec["input_versions"]}
            checked_file(roots,spec["input_manifest"])
            cfg=dict(roots={ref:str(p) for ref,p in roots.items()},assets=assets,code=str(code),
                     checkpoint=str(locate("iad-train/latest.pt",CHECKPOINT)),
                     vae=str(locate("runtime/vae/vae/config.json",VAE_CONFIG_SHA).parent),allocated_gpus=allocated)
            plan,settings=code/"trial.json",code/"environment.json"
            atomic_json(plan,spec);atomic_json(settings,cfg)
            env=dict(os.environ,CUDA_VISIBLE_DEVICES="0",PYTHONPATH=str(code)+os.pathsep+os.environ.get("PYTHONPATH",""))
            setup_s=(perf_counter_ns()-started)/1e9
            summaries,errors={},{}
            for model in spec["models"]:
                stage=model
                proc=subprocess.run([sys.executable,"-u","-m","iad.selector",str(plan),str(settings),model],
                                    env=env)
                summary=out/"arms"/(model+".json")
                if summary.is_file(): summaries[model]=json.loads(summary.read_text())
                if proc.returncode:
                    detail=out/"arms"/(model+".error.json")
                    errors[model]=(json.loads(detail.read_text())["error"] if detail.is_file()
                                   else f"Trial exited with code {proc.returncode}")
                result=publish_selector(spec,out,summaries,started,allocated,setup_s,errors)
            print(json.dumps({k:result[k] for k in ("status","n_ready","n_requested","n_paired_rows","gpu_h")}),flush=True)
    except Exception as error:
        (out/"result.json").write_text(json.dumps(dict(status="ERROR",stage=stage,error=repr(error),
                                          wall_s=(perf_counter_ns()-started)/1e9)))
        raise
