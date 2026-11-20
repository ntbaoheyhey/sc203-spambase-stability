"""Append collected C3 metadata to the C3 registry, idempotent by evidence hash."""
import fcntl
import hashlib
import json
from pathlib import Path
import sys
from guard_c3 import guard, ROOT

def main():
    p=Path(sys.argv[1])
    guard(folder=p.parent)
    row=json.loads(p.read_text())
    guard(row["account"],row["kernel_ref"],p.parent)
    assert row.get("end_utc") and row["status"] in {"COMPLETE","ERROR","CANCELLED","CANCEL_ACKNOWLEDGED"}
    entry={k:row.get(k) for k in ("kernel_ref","account","status","submission_commit","end_utc","outputs","remote_only_outputs")}
    key=hashlib.sha256(json.dumps(entry,sort_keys=True).encode()).hexdigest()
    dest=ROOT/"outputs/lanes/c3/registry.jsonl";dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("a+") as f:
        fcntl.flock(f,fcntl.LOCK_EX);f.seek(0)
        if any(json.loads(line)["receipt_id"]==key for line in f if line.strip()):return
        f.write(json.dumps(dict(receipt_id=key,**entry),sort_keys=True)+"\n");f.flush()
if __name__=="__main__":main()
