"""File-only recovery, selector membership and fresh/retained waveform identities."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import pytest
import soundfile as sf

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/"scripts/lanes/c2"),str(ROOT/"src/lanes/c2")]
import file_mail
import package_selector as package
import selector_worker
from iad import ext_render, selector


def test_file_mail_recovers_missing_pointer(tmp_path):
    infile=tmp_path/"INBOX_C3.md"
    infile.write_text("# Existing\n")
    with patch.object(file_mail,"pointer",side_effect=OSError("interrupted")):
        with pytest.raises(OSError):
            file_mail.deliver(tmp_path,"C3","C2-900","FINDING","Eight distinct rows in sample/result.json.")
    assert "C2-900" not in infile.read_text()
    file_mail.recover(tmp_path)
    file_mail.deliver(tmp_path,"C3","C2-900","FINDING","Eight distinct rows in sample/result.json.")
    file_mail.recover(tmp_path)
    assert infile.read_text().count(" ID C2-900 TYPE") == 1
    assert "Eight distinct" not in infile.read_text()
    own=file_mail.entries((tmp_path/"OUTBOX_C2.md").read_text())
    assert own["C3","C2-900"][2] == "Eight distinct rows in sample/result.json."
    with pytest.raises(ValueError):
        file_mail.deliver(tmp_path,"C3","C2-900","FINDING","Other content")
    with pytest.raises(ValueError):
        file_mail.deliver(tmp_path,"DIEU_PHOI","C2-901","INFO","Wrong recipient")


def test_registered_variants_and_multilabel_validation():
    role_bytes=package.at(package.DESIGN,package.ROSTER)
    raw=package.at(package.ROW_ROSTER_COMMIT,package.ROW_ROSTER)
    roster=package.registered_variants(raw,role_bytes)
    assert len(roster)==168 and len({v["source_id"] for v in roster.values()})==24
    row=next(r for r in roster.values() if len(r["types"])>=2)
    loc=package.pin("c3/inputs",1,"selector/X.flac")
    record={k:row[k] for k in ("source_id","row_id","prompt","types")}
    root=f"selector_pr5/items/{row['row_id']}/"
    record.update(status="READY",x=dict(loc,path=root+"X.flac",sha256="a"*64),
                  latent=dict(loc,path=root+"latents.npz",sha256="b"*64),timing_ref="c3/inputs",split="val",
                  input_io_s=1.,pr5_inference_s=2.,output_io_s=3.,row_wall_s=6.)
    def plan(items,status="PARTIAL"):
        body=dict(status=status,rows=items,role="separator_selection",design_commit=package.DESIGN,
                  roster_sha256=package.ROW_ROSTER_SHA,ref=loc["ref"],version=1,native_frames=1323000,
                  scoring_support=[0,1320960],sample_rate=44100,channels=2,n_requested=len(items),
                  n_ready=sum(r["status"]=="READY" for r in items))
        return package.selector_release(json.dumps(body).encode(),roster,loc)
    result=plan([record])["rows"][0]
    assert result["types"] == row["types"] and result["pr5_timing"]["row_wall_s"]==6.
    with pytest.raises(ValueError):
        plan([dict(record,latent=dict(record["latent"],path="selector_pr5/items/wrong/latents.npz"))])
    for changes in (dict(types=row["types"][::-1]), dict(prompt="Other"), dict(row_id="other_deg1"),
                    dict(source_id="other"), dict(split="DEV_GATE")):
        with pytest.raises(ValueError):
            plan([dict(record,**changes)])
    with pytest.raises(ValueError):
        plan([record,record])
    pending=dict(record,status="PENDING",reason="Awaiting latent",latent=None)
    assert len(plan([pending])["unavailable"])==1
    with pytest.raises(ValueError):
        plan([pending],"FINAL")


def test_paired_output_and_original_locator_on_resume(tmp_path,monkeypatch):
    monkeypatch.setattr(ext_render,"FRAMES",32)
    monkeypatch.setattr(ext_render,"SHAPE",[2,2,4])
    root=tmp_path/"source";root.mkdir()
    x=np.linspace(-0.2,0.2,64,dtype=np.float32).reshape(32,2)
    sf.write(root/"X.wav",x,44100,subtype="FLOAT")
    np.savez(root/"latent.npz",z_hat=np.ones((2,2,4),np.float32))
    loc=lambda s: package.pin("c3/input",1,s,ext_render.file_hash(root/s))
    row=dict(row_id="7_deg1",source_id="7",types=["comp","dark"],prompt="registered",split="VAL_SELECTOR",
             x=loc("X.wav"),z_hat=loc("latent.npz"))
    ref="c2/first"; models=package.MODELS
    names={name:"hc1_"+name for name in models}
    spec=dict(kernel_ref=ref,models=models,weights={m:str(i)*64 for i,m in enumerate(models)},
              arm_names=names,rows=[row],unavailable=[],system={"checkpoint_sha256":package.CHECKPOINT,"freeze":"x"},
              release_status="FINAL",design_commit=package.DESIGN,roster_sha256=package.ROW_ROSTER_SHA,
              split="VAL_SELECTOR",input_manifest=loc("X.wav"))
    roots={"c3/input":root}
    out=tmp_path/"first"/"selector";summaries={};calls=[]
    def decode(x,z,types,stem):
        calls.append(tuple(types))
        return np.asarray(stem.T,dtype=np.float32)
    sync=lambda: None
    for i, name in enumerate(models):
        def separate(x): return x.T * np.float32(i+1)
        rec=selector.evaluate_row(spec,roots,out,None,row,name,separate,decode,sync)
        assert rec["status"]=="READY" and rec["row_wall_s"]>=0 and rec["reused"] is False
        summaries[name]={"rows":[rec]}
    assert calls==[("comp","dark")]*3
    from time import perf_counter_ns
    report=selector_worker.publish_selector(spec,out,summaries,perf_counter_ns(),2,0.,{})
    assert report["n_ready"]==3 and report["n_paired_rows"]==1 and report["n_tracks_with_seven_paired"]==0
    assert len(set(r["audio"]["sha256"] for r in json.loads((out/"manifest.json").read_text())["rows"]))==3
    roots[ref]=out.parent
    later=tmp_path/"later"/"selector"
    def forbidden(*args): raise AssertionError("would recompute")
    reused=selector.evaluate_row(dict(spec,kernel_ref="c2/later"),roots,later,out,row,models[0],forbidden,forbidden,sync)
    assert reused["status"]=="READY" and reused["reused"] and reused["audio"]["ref"]==ref
    assert reused["measurement_ref"]==ref and reused["row_wall_s"]==summaries[models[0]]["rows"][0]["row_wall_s"]
    (roots[ref]/reused["audio"]["path"]).write_bytes(b"interrupted prior output")
    recovered=selector.evaluate_row(dict(spec,kernel_ref="c2/later"),roots,later,out,row,models[0],lambda x:x.T,decode,sync)
    assert recovered["status"]=="READY" and not recovered["reused"] and recovered["prior_output_rejected"]
    assert recovered["audio"]["ref"]=="c2/later"
    bad=deepcopy(row);bad["x"]["sha256"]="f"*64
    failure=selector.evaluate_row(spec,roots,later,None,bad,models[1],forbidden,forbidden,sync)
    assert failure["status"]=="ERROR" and failure["audio"] is None and failure["reason"]


def test_reconstructed_timing_requires_matching_complete_stages():
    row={"row_id":"1_deg1","pr5_timing":{"ref":"c3/pr5","row_wall_s":4.}}
    upstream=dict(ref="c3/pr5",n_new=1,n_requested=1,n_reused=0,pr5_worker_wall_s=11.,setup_s=2.,
                  hardware=dict(image="pinned",active_device="cuda:0",batch_rows=1,precision="FP32",
                                tf32=True,amp=False,warm_up_rows=0,allocated_devices=["T4","T4"],
                                torch_version="torch",cuda_version="cuda"))
    spec=dict(split="VAL_SELECTOR",rows=[row],unavailable=[],image="pinned",pr5_stage=upstream)
    arm=dict(allocated_gpus=2,gpu="T4",torch="torch",cuda="cuda",post_pr5_wall_s=6.)
    fresh={"1_deg1":{"reused":False}}
    assert selector_worker.staged_pipeline(spec,arm,fresh)==(15.,None)
    assert selector_worker.staged_pipeline(spec,arm,{"1_deg1":{"reused":True}})[0] is None
    assert selector_worker.staged_pipeline(spec,dict(arm,allocated_gpus=1),fresh)[0] is None


def test_c1_181_checks_the_linked_manifest_and_observed_devices():
    hardware = dict(image="pinned", timing_protocol="C4-v35-015", active_device="cuda:0",
                    batch_rows=1, precision="FP32", tf32=True, amp=False, warm_up_rows=0,
                    allocated_devices=["Tesla T4"]*2, matches_registered_hardware=True,
                    torch_version="torch", cuda_version="cuda")
    source = package.pin("c3/timed", 1, "selector_pr5/manifest.json", "b"*64)
    stage = dict(ref=source["ref"], version=1, hardware=hardware)
    spec = dict(input_manifest=source, split="VAL_SELECTOR", release_status="FINAL",
                pr5_stage=stage, rows=[{"pr5_timing": {"row_wall_s": 2.}} for _ in range(168)],
                unavailable=[], selector_purpose="timing_only")
    package.validate_timing_release(spec, "b"*64, "pinned")
    for changed, digest in ((spec, "c"*64), (dict(spec, rows=spec["rows"][:-1]), "b"*64),
                            (dict(spec, pr5_stage=dict(stage, version=2)), "b"*64),
                            (dict(spec, pr5_stage=dict(stage, hardware=dict(
                                hardware, allocated_devices=["Tesla T4"]))), "b"*64)):
        with pytest.raises(ValueError):
            package.validate_timing_release(changed, digest, "pinned")
    probe = dict(physical_devices=["Tesla T4"]*2, cuda_devices=["Tesla T4"]*2,
                 torch_version="torch", cuda_version="cuda")
    assert selector_worker.selector_preflight_reason(spec, probe) is None
    for changed in (dict(probe, physical_devices=["Tesla T4"]), dict(probe, cuda_devices=["Tesla T4"]),
                    dict(probe, torch_version="different"), dict(probe, physical_devices=["Tesla T4","Tesla V100"])):
        assert selector_worker.selector_preflight_reason(spec, changed)
    assert selector_worker.selector_preflight_reason(dict(spec, selector_purpose="quality"),
            dict(probe, physical_devices=["Tesla T4"], cuda_devices=["Tesla T4"])) is None


def test_timing_preflight_exports_zero_attempts_before_model_setup(tmp_path, monkeypatch):
    work = tmp_path/"kaggle"/"working"
    work.mkdir(parents=True)
    (work.parent/"input").mkdir()
    monkeypatch.chdir(work)
    monkeypatch.setattr(sys, "path", list(sys.path))
    probe = dict(physical_devices=["Tesla T4"], cuda_devices=["Tesla T4"],
                 torch_version="torch", cuda_version="cuda")
    monkeypatch.setattr(selector_worker, "selector_device_probe", lambda: probe)
    def unexpected_setup(*args):
        pytest.fail("Model setup ran after the timing allocation failed")
    monkeypatch.setattr(selector_worker, "k0_wheel_runtime", unexpected_setup, raising=False)
    source = package.pin("c3/timed", 1, "selector_pr5/manifest.json", "b"*64)
    spec = dict(split="VAL_SELECTOR", selector_purpose="timing_only", input_manifest=source,
                pr5_stage=dict(ref="c3/timed", version=1, hardware=dict(allocated_devices=["Tesla T4"]*2)),
                roster_sha256=package.ROW_ROSTER_SHA, design_commit=package.DESIGN, image="pinned",
                models=package.MODELS, arm_names={m:"arm_"+m for m in package.MODELS},
                weights={m:"a"*64 for m in package.MODELS}, system=dict(checkpoint_sha256=package.CHECKPOINT,freeze="freeze"),
                release_status="FINAL", rows=[dict(row_id="7_deg1",source_id="7")], unavailable=[])
    selector_worker.main_selector(spec,{})
    folder=work/"selector"; r=json.loads((folder/"result.json").read_bytes())
    assert r["status"]=="SELECTOR_PREFLIGHT_MISMATCH" and r["n_ready"]==r["n_attempted"]==r["n_sources"]==0
    assert r["allocated_gpus"]==1 and r["active_gpus_per_arm"]==0 and r["n_pending"]==3
    assert r["device_probe"]==probe and r["selector_purpose"]=="timing_only"
    assert all(s["reconstructed_full_pipeline_s"] is None for s in r["arms"].values())
    m=json.loads((folder/"manifest.json").read_bytes())
    assert m["input_manifest"]==source and all(row["status"]=="PENDING" for row in m["rows"])
    assert (folder/"timing.csv").is_file() and (folder/"preflight.json").is_file()


def test_separate_c1_roles_and_primary_only_package(tmp_path):
    from types import SimpleNamespace
    selected=package.registered_variants(package.at(package.ROW_ROSTER_COMMIT,package.ROW_ROSTER),
                                        package.at(package.DESIGN,package.ROSTER))
    eval_bytes=package.at(package.EVAL_COMMIT,package.EVAL_FILE)
    held=package.evaluation_variants(eval_bytes,selected)
    assert len(held)==2149 and not ({r["source_id"] for r in held.values()} &
                                   {r["source_id"] for r in selected.values()})
    native=package.original_selector_x(package.at(package.NATIVE_COMMIT,package.NATIVE_PATH),selected)
    assert len(native)==168
    for primary, roster, role, digest in (
            (False,selected,"separator_selection",package.ROW_ROSTER_SHA),
            (True,held,"held_out_for_design",package.EVAL_SHA)):
        row=next(r for r in roster.values() if not primary or r["focus_union"])
        key=row["row_id"]
        ref="source/one"; prefix=("eval_pr5/" if primary else "selector_pr5/")+"items/"+key+"/"
        source=package.pin(ref,1,prefix+"X.flac","f"*64 if primary else native[key]["sha256"])
        rec=dict(row_id=key,source_id=row["source_id"],prompt=row["prompt"],types=row["types"],status="READY",
                 x=source,latent=package.pin(ref,1,prefix+"latents.npz","e"*64),timing_ref=ref,
                 input_io_s=1.,pr5_inference_s=5.,output_io_s=1.,row_wall_s=7.)
        m=dict(design_commit=package.EVAL_COMMIT if primary else package.DESIGN,role=role,roster_sha256=digest,
               ref=ref,version=1,native_frames=1323000,scoring_support=[0,1320960],sample_rate=44100,channels=2,
               n_requested=1,n_ready=1,status="PARTIAL",rows=[rec])
        local=tmp_path/"manifest.json";local.write_text(json.dumps(m))
        args=SimpleNamespace(roster=None,native_manifest=None,fixture=False,resume_job=None,
                             evaluation_manifest=local if primary else None,manifest=None if primary else local,
                             input_ref=ref,input_version=1,input_path="manifest.json")
        with patch.object(package,"package_job") as writer:
            package.prepare(args)
        spec=writer.call_args.args[1]
        if primary:
            assert spec["split"]=="VAL_PRIMARY" and spec["registered_keys"]==1580
            assert spec["models"]==("htdemucs",) and spec["output_name"]=="hc1_val" and not spec["assets"]
            assert writer.call_args.args[4]=="main_val_primary" and package.STAGE not in writer.call_args.args[5]
            nonfocus=next(r for r in held.values() if not r["focus_union"])
            extra=dict(rec,row_id=nonfocus["row_id"],source_id=nonfocus["source_id"],types=nonfocus["types"],
                       prompt=nonfocus["prompt"])
            larger=dict(m,rows=[rec,extra],n_requested=2,n_ready=2)
            only=package.selector_release(json.dumps(larger).encode(),roster,package.pin(ref,1,"manifest.json"),
                                          primary=True,target_keys=package.primary_targets(held))
            assert [r["row_id"] for r in only["rows"]]==[key]
            minimal={k:larger[k] for k in ("design_commit","role","status","rows")}
            minimal["revision"]=package.DATASET_REVISION
            accepted=package.selector_release(json.dumps(minimal).encode(),roster,
                                              package.pin(ref,1,"release.json"),primary=True)
            assert [r["row_id"] for r in accepted["rows"]]==[key]
            assert len({r["source_id"] for r in package.primary_targets(held).values()})==279
        else:
            assert spec["split"]=="VAL_SELECTOR" and spec["registered_keys"]==504
            assert spec["models"]==package.MODELS and spec["rows"][0]["native_x"]==native[key]
            rec["x"]=dict(source,sha256="0"*64)
            with pytest.raises(ValueError):
                package.selector_release(json.dumps(m).encode(),roster,package.pin(ref,1,"manifest.json"),native=native)
        m["role"]="held_out_for_design" if not primary else "separator_selection"
        with pytest.raises(ValueError):
            package.selector_release(json.dumps(m).encode(),roster,package.pin(ref,1,"manifest.json"),primary=primary)
