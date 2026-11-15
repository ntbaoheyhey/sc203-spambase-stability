"""Lắp metadata có sẵn thành 1000 nguồn và job WP2, không chạy model."""
import csv,hashlib,json
from pathlib import Path

ROOT=Path("outputs/v24/run7000_discovery")
OUT=Path("outputs/v24")
REV="04cc0dd51ff748b41373308d9ee152796c840233"
GROUPS={**dict.fromkeys(["clarity","boom","airy","bright","dark","mud","warm","vocal","mic","xband"],"EQ"),
        **dict.fromkeys(["comp","punch"],"Dynamics"),
        **dict.fromkeys(["small","big","mix","real"],"Reverb"),
        **dict.fromkeys(["clip","volume"],"Amplitude"),"stereo":"Stereo"}
sources={}
items={}
jobs={}
def add_source(row,job):
    sid=row["source_id"]
    if sid in sources: assert sources[sid]["sha256"]==row["sha256"]
    else:
        sources[sid]=row
        jobs[job]["sources"].append(row)
def add_item(case,ref,asset):
    sid=case.get("sample_id",case.get("id"))
    attrs=case.get("degradations_specifics",case.get("attributes"))
    row={"sample_id":sid,"source_id":str(case["source_id"]),"variant":sid.rsplit("_",1)[1],
         "degradation_types":";".join(attrs),"input_group":GROUPS[attrs[0]]+"-single" if len(attrs)==1 else "Multi",
         "prompt":case["prompt"],"input_ref":ref,"input_file":asset["file"],"input_sha256":asset["sha256"]}
    if sid in items: assert items[sid]==row
    items[sid]=row

for account in ["aajayagh","lquangnhtt","mnhcutephoomaique","tietietie"]:
    key="vocals-"+account
    jobs[key]={"account":account,"sources":[],"datasets":[],"kernels":[]}
    for p in sorted((ROOT/account).glob("*/stage_manifest.json")):
        stage=json.loads(p.read_text());assert stage["dataset_revision"]==REV
        ref=account+"/"+p.parent.name
        jobs[key]["datasets"].append(ref)
        for a in stage["assets"]:
            if a["branch"]=="clean":
                add_source({"source_id":a["sample_id"],"file":a["file"],"sha256":a["sha256"],
                            "bytes":a["bytes"],"ref":ref,"metadata_sha256":hashlib.sha256(p.read_bytes()).hexdigest()},key)
        lookup={a["sample_id"]:a for a in stage["assets"] if a["branch"]=="input"}
        for case in json.loads((p.parent/"cases.json").read_text()):
            assert case["split"]=="test"
            add_item(case,ref,lookup[case["sample_id"]])

# The two benchmark sources were excluded from production shard 01.
b=ROOT/"aajayagh/sonicmaster-7000-benchmark-inputs"
ref="aajayagh/sonicmaster-7000-benchmark-inputs"
key="vocals-aajayagh"
jobs[key]["datasets"].append(ref)
prov=json.loads((b/"audio_provenance.json").read_text())
if isinstance(prov,dict): prov=prov["assets"]
lookup={}
for a in prov:
    file=a.get("file",f"audio/{a['sample_id']}_{a['branch']}.wav")
    row={"file":file,"sha256":a.get("wav_sha256",a.get("sha256"))}
    if a["branch"]=="clean":
        add_source({"source_id":a["sample_id"].split("_")[0],"file":file,"sha256":row["sha256"],
                    "bytes":5292044,"ref":ref,"metadata_sha256":hashlib.sha256((b/"audio_provenance.json").read_bytes()).hexdigest()},key)
    elif a["branch"]=="input": lookup[a["sample_id"]]=row
for case in json.loads((b/"cases.json").read_text()):
    assert case["split"]=="test"
    add_item(case,ref,lookup[case["sample_id"]])

key="vocals-initial200"
jobs[key]={"account":"aajayagh","sources":[],"datasets":[],"kernels":[]}
prior=json.loads(Path("outputs/v16_20261108T162135Z/official-execution-preflight-v2/test_manifest.json").read_text())["rows"]
cases={r["sample_id"]:r for r in prior}
for p in sorted(ROOT.glob("sonicmaster-1400-stage-*/stage_next/audio_provenance.json")):
    ref="aajayagh/"+p.parent.parent.name
    assert json.loads((p.parent/"status.json").read_text())["dataset_revision"]==REV
    jobs[key]["kernels"].append(ref)
    for a in json.loads(p.read_text()):
        sid=a["sample_id"]
        case=cases[sid]
        assert case["official_split"]=="test" and case["audio"][a["branch"]]["sha256"]==a["wav_sha256"]
        file=f"audio/{sid}_{a['branch']}.wav"
        if a["branch"]=="clean":
            add_source({"source_id":case["source_id"],"file":file,"sha256":a["wav_sha256"],
                        "bytes":case["audio"]["clean"]["bytes"],"ref":ref,
                        "metadata_sha256":hashlib.sha256(p.read_bytes()).hexdigest()},key)
        else:
            add_item(case,ref,{"file":file,"sha256":a["wav_sha256"]})
assert len(sources)==1000 and len(items)==7000,(len(sources),len(items))
assert all(sum(r["source_id"]==sid for r in items.values())==7 for sid in sources)
(OUT/"source_audio_1000.json").write_text(json.dumps({"dataset_revision":REV,"sources":list(sources.values())},indent=2)+"\n")
with (OUT/"test_items_7000.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(next(iter(items.values()))))
    writer.writeheader();writer.writerows(sorted(items.values(),key=lambda r:r["sample_id"]))
template=Path("src/v24/vocal_worker.py").read_text()
for key,job in jobs.items():
    dest=OUT/"jobs"/key
    dest.mkdir(parents=True,exist_ok=True)
    job["sources"].sort(key=lambda r:r["source_id"])
    config={"dataset_revision":REV,"require_gpu":True,"sources":job["sources"]}
    (dest/"run.py").write_text("CONFIG="+repr(config)+"\n"+template)
    short={"vocals-aajayagh":"a","vocals-lquangnhtt":"l","vocals-mnhcutephoomaique":"m",
           "vocals-tietietie":"t","vocals-initial200":"initial"}[key]
    title="SC203 v24 vocals "+short
    ref=job["account"]+"/sc203-v24-vocals-"+short
    metadata={"id":ref,"title":title,"code_file":"run.py","language":"python","kernel_type":"script",
              "is_private":True,"enable_gpu":True,"enable_internet":True,
              "dataset_sources":job["datasets"],"kernel_sources":job["kernels"]}
    (dest/"kernel-metadata.json").write_text(json.dumps(metadata,indent=2)+"\n")
    manifest={"account":job["account"],"kernel_ref":ref,"code_commit":None,
              "inputs":[{"path":str(dest/"run.py"),"sha256":hashlib.sha256((dest/"run.py").read_bytes()).hexdigest()},
                        {"path":"docs/v24/VOCAL_LABELS.md","sha256":hashlib.sha256(Path("docs/v24/VOCAL_LABELS.md").read_bytes()).hexdigest()}],
              "audio_inputs":job["sources"],"outputs":[],"start_utc":None,"end_utc":None,
              "gpu_hours":None,"cpu_hours":None,"status":"PREPARED","attempts":[]}
    (dest/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(json.dumps({"sources":len(sources),"items":len(items),"jobs":{k:len(v["sources"]) for k,v in jobs.items()}},indent=2))
