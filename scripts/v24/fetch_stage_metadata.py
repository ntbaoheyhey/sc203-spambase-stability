"""Tải metadata của input riêng tư có sẵn, không tải waveform."""
import hashlib,json,sys,contextlib,io
from pathlib import Path
from kaggle_access import authenticate
account=sys.argv[1]
api=authenticate(account)
root=Path("outputs/v24/run7000_discovery")/account
root.mkdir(exist_ok=True)
inv=root/"inventory.json"
if inv.exists():
    datasets=json.loads(inv.read_text())["datasets"]
else:
    datasets=json.loads(Path("outputs/v24/run7000_discovery/aajayagh_20261114.json").read_text())["datasets"]
result=[]
for row in datasets:
    ref=row["ref"]
    if "7000" not in ref or "inputs" not in ref or "benchmark" in ref:
        continue
    dest=root/ref.split("/")[1]
    dest.mkdir(exist_ok=True)
    for name in ["stage_manifest.json","cases.json"]:
        path=dest/name
        if not path.exists():
            with contextlib.redirect_stdout(io.StringIO()):
                api.dataset_download_file(ref,"stage/run7000_stage/"+name,path=str(dest),quiet=True)
        assert path.exists() and path.stat().st_size<5_000_000
    stage=json.loads((dest/"stage_manifest.json").read_text())
    cases=json.loads((dest/"cases.json").read_text())
    result.append({"ref":ref,"samples":len(cases),"sources":len({c["source_id"] for c in cases}),"metadata_sha256":hashlib.sha256((dest/"stage_manifest.json").read_bytes()).hexdigest(),"cases_sha256":hashlib.sha256((dest/"cases.json").read_bytes()).hexdigest()})
(root/"stages.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result),flush=True)
