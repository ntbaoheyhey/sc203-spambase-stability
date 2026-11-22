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
    record.update(status="READY",x=loc,latent=dict(loc,path="selector/latents.npz"),split="val")
    def plan(items,status="PARTIAL"):
        return package.selector_release(json.dumps(dict(status=status,rows=items)).encode(),roster,loc)
    assert plan([record])["rows"][0]["types"] == row["types"]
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
    bad=deepcopy(row);bad["x"]["sha256"]="f"*64
    failure=selector.evaluate_row(spec,roots,later,None,bad,models[1],forbidden,forbidden,sync)
    assert failure["status"]=="ERROR" and failure["audio"] is None and failure["reason"]
