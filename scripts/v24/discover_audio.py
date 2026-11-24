"""Đọc inventory và tải metadata run7000 nhỏ; không tải audio/model trên Mac."""
import hashlib,json,sys
from pathlib import Path
from datetime import datetime,timezone
from kaggle_access import authenticate,quota
account=sys.argv[1]
api=authenticate(account)
root=Path("outputs/v24/run7000_discovery")/account
root.mkdir(parents=True,exist_ok=True)
datasets=[]
page=1
while True:
    rows=api.dataset_list(user=account,search="sonicmaster",page=page)
    if not rows: break
    datasets.extend({"ref":r.ref,"title":r.title} for r in rows)
    page+=1
    if len(rows)<20: break
r={"utc":datetime.now(timezone.utc).isoformat(),"account":account,"quota":quota(api),"datasets":datasets}
(root/"inventory.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps(r),flush=True)
