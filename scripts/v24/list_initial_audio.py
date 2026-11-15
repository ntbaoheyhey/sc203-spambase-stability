import sys,json
from pathlib import Path
from kaggle_access import authenticate
account=sys.argv[1]
api=authenticate(account)
rows=api.kernels_list(user=account,search="sonicmaster-1400",page_size=100)
r=[{"ref":x.ref,"title":x.title} for x in rows]
Path("outputs/v24/run7000_discovery",account+"_1400_kernels.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps(r))
