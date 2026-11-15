"""Thu metadata stage run1400 đã tồn tại; giới hạn 5 MB/file."""
import hashlib,json,sys,requests
from pathlib import Path
from kaggle_access import authenticate,output_pages
api=authenticate("aajayagh")
refs=json.loads(Path("outputs/v24/run7000_discovery/aajayagh_1400_kernels.json").read_text())
for row in refs:
    ref=row["ref"]
    if "/sonicmaster-1400-stage-" not in ref: continue
    dest=Path("outputs/v24/run7000_discovery")/ref.split("/")[1]
    dest.mkdir(exist_ok=True)
    inventory=[]
    for page in output_pages(api,ref):
        for f in page.files:
            name=f.file_name
            if not name.startswith("stage_next/") or not name.endswith(".json") or "/audio/" in name:
                continue
            response=requests.get(f.url,stream=True,timeout=45)
            if response.status_code!=200: raise RuntimeError(f"metadata HTTP {response.status_code}")
            raw=bytearray()
            for chunk in response.iter_content(65536):
                raw.extend(chunk)
                if len(raw)>5_000_000: raise RuntimeError("5 MB metadata cap")
            target=dest/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw)
            inventory.append({"path":name,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()})
    (dest/"inventory.json").write_text(json.dumps({"ref":ref,"files":inventory},indent=2)+"\n")
    print(ref, json.dumps(inventory),flush=True)
