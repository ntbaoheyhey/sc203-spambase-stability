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


def selector_device_probe():
    import torch
    visible = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
    physical, driver_error = [], None
    try:
        query = subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True, text=True, check=True, timeout=15,
        )
        physical = [line.strip() for line in query.stdout.splitlines() if line.strip()]
    except (OSError, subprocess.SubprocessError) as exc:
        driver_error = str(exc)
    return dict(physical_devices=physical, cuda_devices=visible, driver_error=driver_error,
                torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
                cuda_visible_devices_at_entry=os.environ.get("CUDA_VISIBLE_DEVICES"))


def selector_preflight_reason(spec, probe):
    visible = probe["cuda_devices"]
    if not visible or visible[0].split()[-1] != "T4":
        return "The frozen separator workload requires a CUDA-visible T4 on device zero"
    if spec["selector_purpose"] == "timing_only":
        physical = probe["physical_devices"]
        if len(physical) != 2 or len(visible) != 2 or any(
                name.split()[-1] != "T4" for name in physical + visible):
            return "The timing chain requires two physical and two CUDA-visible T4s before masking"
        upstream = spec["pr5_stage"]["hardware"]
        if any(probe[k] != upstream[k] for k in ("torch_version", "cuda_version")):
            return "The local Torch/CUDA runtime differs from the measured PR5 upstream"
    return None


def staged_pipeline(spec, summary, measured_rows, device_probe=None):
    """Combine separately measured workers only on the same complete fresh keys and hardware."""
    from math import isfinite
    upstream=spec.get("pr5_stage")
    if spec["split"] == "VAL_PRIMARY":
        return None, "This separate primary evaluation records the post-PR5 cost of the frozen method"
    if not upstream or spec["split"] != "VAL_SELECTOR":
        return None, "No matching upstream PR5 stage for this development or partial release"
    hardware=upstream.get("hardware") or {}
    devices=hardware.get("allocated_devices") or []
    if device_probe and (len(device_probe["physical_devices"]) != len(devices)
            or device_probe["cuda_devices"] != devices
            or any(name.split()[-1] != "T4" for name in device_probe["physical_devices"])):
        return None, "The observed physical and CUDA allocations do not match the PR5 stage"
    keys={r["row_id"] for r in spec["rows"]}
    successful={key for key,r in measured_rows.items() if not r["reused"]}
    if (spec["unavailable"] or keys != successful or upstream.get("n_reused") != 0
            or upstream.get("n_new") != len(keys) or upstream.get("n_requested") != len(keys)
            or any(r.get("pr5_timing",{}).get("ref") != upstream["ref"]
                   or "row_wall_s" not in r.get("pr5_timing",{}) for r in spec["rows"])):
        return None, "Unmatched rows, retries or reuse require an attempt-level timing join"
    if (hardware.get("image") != spec["image"] or hardware.get("active_device") != "cuda:0"
            or hardware.get("batch_rows") != 1 or hardware.get("precision") != "FP32"
            or hardware.get("tf32") is not True or hardware.get("amp") is not False
            or hardware.get("warm_up_rows") != 0 or len(devices) != summary.get("allocated_gpus")
            or not devices or any(device != summary.get("gpu") for device in devices)
            or hardware.get("torch_version") != summary.get("torch")
            or hardware.get("cuda_version") != summary.get("cuda")):
        return None, "Hardware, batch, image or floating-point settings differ across stages"
    values=[upstream.get("pr5_worker_wall_s"), upstream.get("setup_s"), summary.get("post_pr5_wall_s")]
    if not all(isinstance(v,(int,float)) and isfinite(v) and v>=0 for v in values) or values[0]<values[1]:
        return None, "The producer did not supply compatible model-load-to-export timing"
    return values[0]-values[1]+values[2], None


def publish_selector(spec, out, summaries, started, allocated, setup_s, stage_errors,
                     device_probe=None, preflight_reason=None):
    from iad.selector import atomic_json
    rows, timing, breakdown = [], [], {}
    timing_fields = ("row_id","source_id","arm","separator","status","reason","reused","measurement_ref",
                     "measurement_version","failed_stage","read_s","separator_s","decoder_s","inference_s",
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
                reason=source.get("reason") or preflight_reason or stage_errors.get(model,"This arm has not completed this row")
                rec=dict(row_id=key,source_id=source["source_id"],arm=arm,separator=model,w=0.5,
                         status=source.get("status","ERROR" if model in stage_errors else "PENDING"),
                         reason=reason,audio=None,reused=False)
            if (rec["row_id"],rec["source_id"],rec["arm"])!=(key,source["source_id"],arm):
                raise ValueError("Conflicting row key in selector output")
            rows.append({k:rec.get(k) for k in ("row_id","source_id","arm","separator","w","status",
                                         "reason","failed_stage","audio","reused","weight_sha256","measurement_ref","measurement_version",
                                         "native_x","x","latent","x_sha256","latent_sha256","types","prompt",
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
        staged, reason = staged_pipeline(spec,breakdown[model],by_arm,device_probe)
        breakdown[model].update(reconstructed_full_pipeline_s=staged,pr5_time_reason=reason,
            directly_measured_full_pipeline_s=None,reconstructed_s_per_audio_s=(
                staged/breakdown[model]["new_native_audio_s"] if staged is not None else None))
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
    manifest=dict(design_commit=spec["design_commit"],role=spec["split"],input_manifest=spec["input_manifest"],native_manifest=spec.get("native_manifest"),
                  roster_sha256=spec["roster_sha256"],checkpoint_sha256=spec["system"]["checkpoint_sha256"],
                  freeze=spec["system"]["freeze"],w=0.5,weights=spec["weights"],
                  native_frames=1323000,sample_rate=44100,scoring_support=[0,1320960],
                  selection_release=spec.get("selection_release"),pipeline_sha256=spec.get("pipeline_sha256"),
                  status="FINAL" if all(r["status"]!="PENDING" for r in rows) and spec["release_status"]=="FINAL" else "PARTIAL",
                  rows=rows)
    if spec.get("selector_purpose"):
        manifest["selector_purpose"] = spec["selector_purpose"]
    atomic_json(out/"manifest.json",manifest)
    temp=out/"timing.tmp"
    with temp.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=timing_fields);writer.writeheader();writer.writerows(timing)
    temp.replace(out/"timing.csv")
    wall=(perf_counter_ns()-started)/1e9
    result=dict(status="COMPLETE_SELECTOR_RENDER" if finished else "PARTIAL_RENDER",
                population_keys=spec.get("population_keys"),
                split=spec["split"],n_requested=len(rows),n_registered=spec.get("registered_keys",12 if spec["split"]=="DEV_FIT" else 504),
                n_ready=ready,n_sources=len(sources),n_paired_rows=len(common),paired_row_ids=sorted(common),
                n_tracks_with_seven_paired=complete_tracks,failures=error_rows,reused=sum(r["reused"] for r in rows),
                n_pending=sum(r["status"]=="PENDING" for r in rows),arms=breakdown,
                dev_htdemucs_parity=off,checks_passed=dev_ok if spec["split"]=="DEV_FIT" else None,
                input_stage="released X and precomputed PR5 z_hat",common_setup_s=setup_s,wall_s=wall,
                pr5_stage=spec.get("pr5_stage"),native_stage_transport_s=spec.get("native_stage_wall_s"),
                pr5_rows={r["row_id"]:r["pr5_timing"] for r in spec["rows"] if "pr5_timing" in r},
                timing_protocol=spec.get("timing_protocol"),image=spec.get("image"),
                allocated_gpus=allocated,active_gpus_per_arm=1,gpu_h=wall*allocated/3600,
                gpu_hours_basis="Measured worker wall times allocated devices; provider allocation lifetime unmeasured",
                quality_metrics_computed=0)
    if device_probe is not None:
        result.update(selector_purpose=spec["selector_purpose"], input_manifest=spec["input_manifest"],
                      device_probe=device_probe)
    if preflight_reason:
        result.update(status="SELECTOR_PREFLIGHT_MISMATCH", preflight_reason=preflight_reason,
                      n_attempted=0, active_gpus_per_arm=0)
    if spec["split"] == "VAL_PRIMARY":
        result["status"]="COMPLETE_HC1_VAL_PRIMARY" if finished else "PARTIAL_RENDER"
    atomic_json(out/"result.json",result)
    return result


def main_selector(spec, files):
    working=Path.cwd()
    inputs=working.parent/"input"
    if working.name!="working" or working.parent.name!="kaggle" or not inputs.is_dir():
        raise RuntimeError("Selector inference runs on private Kaggle")
    started=perf_counter_ns()
    out=working/spec.get("output_name","selector")
    out.mkdir(exist_ok=True)
    stage="runtime"
    probe = None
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
            if spec.get("selector_purpose"):
                probe = selector_device_probe()
                allocated = len(probe["physical_devices"] or probe["cuda_devices"])
                reason = selector_preflight_reason(spec, probe)
                (out/"preflight.json").write_text(json.dumps(dict(
                    device_probe=probe, reason=reason, selector_purpose=spec["selector_purpose"],
                    input_manifest=spec["input_manifest"]), indent=2))
                if reason:
                    publish_selector(spec, out, {}, started, allocated, (perf_counter_ns()-started)/1e9,
                                     {}, probe, reason)
                    print("SELECTOR_PREFLIGHT_MISMATCH", reason, flush=True)
                    return
            else:
                gpu_preflight()
            k0_wheel_runtime(spec)
            import torch
            from iad.data import file_hash
            from iad.ext_render import CHECKPOINT,checked_file
            from iad.train import VAE_CONFIG_SHA
            from iad.selector import atomic_json
            if probe is None:
                allocated=torch.cuda.device_count()
            def locate(name,digest):
                values=[p for p in inputs.glob("**/"+name) if file_hash(p)==digest]
                if len(values)!=1: raise ValueError("Expected one pinned asset "+name)
                return values[0]
            install_vocal_runtime(spec["separator"],code,locate)
            stage_dir = (locate("v29-train-stage/result.json",spec["asset_stage_sha256"]).parent
                         if spec["assets"] else None)
            assets={}
            wheels=[]
            for row in spec["assets"]:
                asset=checked_file(stage_dir,row)
                if row["kind"]=="wheel": wheels.append(str(asset))
                elif row["kind"]=="checkpoint": assets[row["model"]]=str(asset)
            if wheels:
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
                result=publish_selector(spec,out,summaries,started,allocated,setup_s,errors,probe)
            print(json.dumps({k:result[k] for k in ("status","n_ready","n_requested","n_paired_rows","gpu_h")}),flush=True)
    except Exception as error:
        (out/"result.json").write_text(json.dumps(dict(status="ERROR",stage=stage,error=repr(error),
                                          wall_s=(perf_counter_ns()-started)/1e9)))
        raise


def main_val_primary(spec, files):
    if (spec["split"] != "VAL_PRIMARY" or spec["selection_release"] != "C1-171"
            or list(spec["models"]) != ["htdemucs"] or spec["output_name"] != "hc1_val"):
        raise ValueError("Held-out VAL uses only the frozen original H-C1 system")
    main_selector(spec,files)
