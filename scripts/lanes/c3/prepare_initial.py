"""Metadata-only package factory; never executes scientific functions on the Mac."""
import ast
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from guard_c3 import guard,ROOT
CLEAN_ROOM="acee90574a40fba0bfebd1ddcae15524f1118bc3"
WHEELS="lquangnhtt/sc203-v21-pinned-metric-wheels-20261110"

def pin(path):
    return {"ref":path,"sha256":hashlib.sha256((ROOT/path).read_bytes()).hexdigest()}

def make(name,account,source,entry,inputs=(),source_files=(),datasets=(),internet=False,bootstrap=False,priority=10):
    guard(account,account+"/sc203-"+name)
    dest=ROOT/"outputs/lanes/c3/jobs"/name
    if dest.exists():return
    ast.parse(source);assert len(source.encode())<=1_000_000
    dest.mkdir(parents=True);(dest/"run.py").write_text(source)
    ref=account+"/sc203-"+name
    meta={"id":ref,"title":"SC203 "+name,"code_file":"run.py","language":"python",
          "kernel_type":"script","is_private":True,"enable_gpu":False,"enable_internet":internet,
          "dataset_sources":list(datasets),"kernel_sources":[]}
    (dest/"kernel-metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
    m={"job":name,"account":account,"kernel_ref":ref,"status":"PREPARED",
       "created_utc":datetime.now(timezone.utc).isoformat(),"timeout_s":3600,
       "script_sha256":hashlib.sha256(source.encode()).hexdigest(),"private_verified":False,
       "inputs":[pin(p) for p in inputs],"source_hashes":{p:pin(p)["sha256"] for p in source_files},
       "clean_room_commit":CLEAN_ROOM,"bootstrap":bootstrap,"priority":priority,
       "collect_roots":[entry],"result_path":entry+"/result.json",
       "task":"C3 independent verification; TRAIN/metadata only"}
    (dest/"manifest.json").write_text(json.dumps(m,indent=2)+"\n")
    print(json.dumps({"prepared":name,"account":account,"script_bytes":len(source.encode())}))

def main():
    guard()
    make("c3-h2g-r1","vanthinhh",(ROOT/"src/lanes/c3/h2_geometry.py").read_text(),"c3-h2g",
         inputs=["docs/v30/prereg/H2.md","docs/lanes/c3/CLEAN_ROOM.md"],
         source_files=["src/lanes/c3/h2_geometry.py"],internet=True,priority=2)
    cohort="outputs/v26/cohorts/k1plus_train64.json"
    ids=json.loads((ROOT/cohort).read_text())["source_ids"]
    source=(ROOT/"src/lanes/c3/v3_sample_template.py").read_text().replace("COHORT_IDS",repr(ids)).replace("COHORT_SHA",pin(cohort)["sha256"])
    make("c3-v3-sample-r1","vanthinhh",source,"c3-v3-sample",
         inputs=[cohort,"docs/lanes/c3/CLEAN_ROOM.md"],
         source_files=["src/lanes/c3/v3_sample_template.py"],priority=0)
    shared=json.loads((ROOT/"outputs/account-onboarding/20261119/pool.json").read_text())["accounts"]
    for account in guard()["leases"]["C3"]:
        if account in shared:continue
        receipt=ROOT/"outputs/lanes/c3/accounts"/(account+".json")
        if not receipt.exists() or json.loads(receipt.read_text())["status"]!="INPUT_ACCESS_VERIFIED":continue
        source=(ROOT/"src/lanes/c3/bootstrap_template.py").read_text().replace("ACCOUNT_NAME",account)
        make("c3-bootstrap-"+account+"-r1",account,source,"c3-bootstrap",
             inputs=[receipt.relative_to(ROOT).as_posix()],
             source_files=["src/lanes/c3/bootstrap_template.py"],datasets=[WHEELS],bootstrap=True,priority=0)

if __name__=="__main__":main()
