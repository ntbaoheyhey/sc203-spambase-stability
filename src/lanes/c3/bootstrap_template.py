import hashlib,json,platform,time,zipfile,tarfile
from pathlib import Path
start=time.monotonic()
assert Path.cwd().parts[:3]==("/","kaggle","working")
bundles=sorted((Path.cwd().parent/"input").rglob("offline-wheels.bin"))
assert len(bundles)==1,"Pinned offline-wheels.bin mount missing or ambiguous"
sample=bundles[0];h=hashlib.sha256()
with sample.open("rb") as f:
 for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
if zipfile.is_zipfile(sample):
 with zipfile.ZipFile(sample) as archive:
  wheels=sorted(n for n in archive.namelist() if n.endswith(".whl"))
  assert wheels
  wheel_sha=hashlib.sha256(archive.read(wheels[0])).hexdigest()
elif tarfile.is_tarfile(sample):
 with tarfile.open(sample) as archive:
  wheels=sorted(m.name for m in archive.getmembers() if m.isfile() and m.name.endswith(".whl"))
  assert wheels
  wheel_sha=hashlib.sha256(archive.extractfile(wheels[0]).read()).hexdigest()
else:
 raise AssertionError("Unknown pinned wheel bundle format")
out=Path("c3-bootstrap");out.mkdir(exist_ok=True)
result={"status":"COMPLETE_C3_CPU_BOOTSTRAP","bootstrap_pass":True,
        "account":"ACCOUNT_NAME","cpu_only":True,"python":platform.python_version(),
        "wheel_count":len(wheels),"sample_wheel":wheels[0],
        "bundle_sha256":h.hexdigest(),"sample_sha256":wheel_sha,
        "wall_s":time.monotonic()-start}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"status":result["status"],"account":result["account"]}))
