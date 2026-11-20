import json,random,platform,time
from pathlib import Path
start=time.monotonic()
assert Path.cwd().parts[:3]==("/","kaggle","working")
ids=COHORT_IDS
assert len(ids)==64 and len(set(ids))==64
sample=random.Random(20263203).sample(ids,8)
out=Path("c3-v3-sample");out.mkdir(exist_ok=True)
result={"status":"COMPLETE_C3_V3_SELECTION","source_ids":sample,"seed":20263203,
        "algorithm":"Python random.Random.sample, without replacement, original cohort order",
        "python":platform.python_version(),"cohort_sha256":"COHORT_SHA",
        "score_values_read":0,"wall_s":time.monotonic()-start}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"status":result["status"],"n":len(sample)}))
