"""Pack released hash-pinned source metadata; statistical work stays on Kaggle."""
import ast
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT, guard, validate_release_document, validate_science_pin
from prepare_initial import make


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--revision', required=True, choices=['r1','r2'])
    args=parser.parse_args()
    guard()
    release_raw=(ROOT/"outputs/lanes/c3/provenance/test60_release.json").read_bytes()
    release=validate_release_document(json.loads(release_raw))
    raw=(ROOT/"outputs/lanes/c3/provenance/test60_access.json").read_bytes();authority=json.loads(raw)
    assert authority["release_sha256"]==hashlib.sha256(release_raw).hexdigest()
    authority["authorization_sha256"]=hashlib.sha256(raw).hexdigest()
    context=dict(science_scope="released_test60_independent_verification",test60_authorization_sha256=authority["authorization_sha256"])
    pins={}
    def read(ref):
        raw=(ROOT/ref).read_bytes();sha=hashlib.sha256(raw).hexdigest()
        validate_science_pin(dict(ref=ref,sha256=sha),context,authority)
        if ref in authority["allowed_inputs"]:assert sha==authority["allowed_inputs"][ref]
        pins[ref]=sha
        return json.loads(raw)
    expected=read(release["aggregate_path"])
    manifest=read(str(Path(release["aggregate_path"]).parents[2]/"manifest.json"))
    cohort=read("outputs/v29/cohorts/test60.json")
    selection=read("outputs/v29/provenance/train_selection_residual_v29b.json")
    models=selection["selected_models"]
    calibration={r["separator"]:r["calibration_f_s"] for r in selection["candidates"] if r["separator"] in models}
    rows=[];sources=[]
    for pin in manifest["inputs"]:
        if "/v29-test-core-" not in pin["ref"] or not pin["ref"].endswith("/result.json"):continue
        result=read(pin["ref"])
        assert result["cohort_sha256"]==expected["cohort_sha256"] and result["evaluator_binding"]==expected["evaluator_binding"]
        assert result["residual_mode"] is True and result["test_outside_subset_accessed"] is False
        sources.extend(result["source_ids"])
        rows.extend({k:v for k,v in r.items() if k not in ["si_sdr","candidate_rms","reference_rms"]}
                    for r in result["rows"] if r["vocal_class"]=="vocal" and r["stem"]=="vocal"
                    and r["region"]=="whole" and r["contrast"] in ["A","B"])
    assert len(sources)==len(set(sources))==60 and set(sources)==set(cohort["source_ids"])
    payload=dict(cohort=[{k:r[k] for k in ("source_id","group","vocal_class")} for r in cohort["rows"]],
        expected={k:expected[k] for k in ["source_ids","selected_models","primary","gates","verdict","subreason"]},
        rows=rows,models=models,calibration=calibration)
    packed=gzip.compress(json.dumps(payload,separators=(",",":"),allow_nan=False).encode(),mtime=0)
    source="src/lanes/c3/verify_test60.py";code=(ROOT/source).read_text()+"\nimport gzip,base64\n"
    code+="payload_bytes=gzip.decompress(base64.b85decode("+repr(base64.b85encode(packed).decode())+"))\n"
    code+="assert hashlib.sha256(payload_bytes).hexdigest()=="+repr(hashlib.sha256(gzip.decompress(packed)).hexdigest())+"\n"
    code+="run_test60(json.loads(payload_bytes))\n";ast.parse(code)
    for ref in ["docs/v29/PREREG_LOCALISATION.md","docs/v29/LOCALISATION_IMPLEMENTATION.md","docs/lanes/c3/V4_PLAN.md"]:
        pins[ref]=hashlib.sha256((ROOT/ref).read_bytes()).hexdigest()
    name="c3-test60-primary-"+args.revision
    make(name,"vanthinhh",code,"c3-test60",inputs=sorted(pins),source_files=[source,"scripts/lanes/c3/prepare_test60.py"],priority=1)
    folder=ROOT/"outputs/lanes/c3/jobs"/name;m=json.loads((folder/"manifest.json").read_text())
    assert m["status"]=="PREPARED";m.update(context,task="Independent verification of released test60 primary only; no tuning")
    (folder/"manifest.json").write_text(json.dumps(m,indent=2)+"\n")
    (folder/"payload.json.gz").write_bytes(packed)
    (folder/"payload-provenance.json").write_text(json.dumps(dict(input_files=len(pins),source_ids=cohort["source_ids"],
        core_sources=len(sources),primary_rows=len(rows),compressed_sha256=hashlib.sha256(packed).hexdigest(),
        science_executed_locally=False,c1_analysis_read=False,**context),indent=2)+"\n")


if __name__=="__main__":
    main()
