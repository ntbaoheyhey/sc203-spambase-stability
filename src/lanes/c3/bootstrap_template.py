import hashlib,json,platform,time
from pathlib import Path
start=time.monotonic()
assert Path.cwd().parts[:3]==("/","kaggle","working")
wheels=sorted((Path.cwd().parent/"input").rglob("*.whl"))
assert wheels,"Pinned wheel mount missing"
sample=wheels[0];h=hashlib.sha256()
with sample.open("rb") as f:
 for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
out=Path("c3-bootstrap");out.mkdir(exist_ok=True)
result={"status":"COMPLETE_C3_CPU_BOOTSTRAP","bootstrap_pass":True,
        "account":"ACCOUNT_NAME","cpu_only":True,"python":platform.python_version(),
        "wheel_count":len(wheels),"sample_wheel":sample.name,
        "sample_sha256":h.hexdigest(),"wall_s":time.monotonic()-start}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"status":result["status"],"account":result["account"]}))
