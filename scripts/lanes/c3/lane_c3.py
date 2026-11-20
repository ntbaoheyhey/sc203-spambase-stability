"""C3 status/inbox metadata only; no remote messages."""
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import subprocess
from guard_c3 import ROOT, LANES, lease_record

def send(to,message_id,kind,body):
    assert to in {"C1","C2","C4"} and len(body.splitlines())<=15
    assert kind in {"INFO","FINDING","CHANGE_REQUEST","LEASE_REQUEST","MERGE_READY","ACK","REJECT","FREEZE"}
    with (LANES/("INBOX_"+to+".md")).open("a+") as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        marker=f"FROM C3 TO {to} ID {message_id} TYPE {kind}"
        if marker in f.read():return False
        f.write(f"\n## {datetime.now(timezone.utc).isoformat()} {marker}\n{body.rstrip()}\n")
        f.flush()
    return True

def update_status(pushed_head,work,need="none"):
    active=[]
    for p in (ROOT/"outputs/lanes/c3/jobs").glob("*/manifest.json"):
        r=json.loads(p.read_text())
        if r["status"] in {"RUNNING","QUEUED","SUBMITTED","SUBMITTING"}:active.append(r["kernel_ref"])
    lines=[datetime.now(timezone.utc).isoformat(),"HEAD_PUSHED "+pushed_head,
           "BRANCH lane/c3-verify; lease version "+str(lease_record()["version"]),
           work,"KAGGLE "+(",".join(active) or "none"),"NEEDS "+need,
           "AUTOMATION sc203-c3-t-th-c / 15min","Test60 released by C1-006 for verification only; official test closed."]
    (LANES/"STATUS_C3.md").write_text("\n".join(lines)+"\n")
