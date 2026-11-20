"""V1 metadata/hash tracing only. Never executes source or loads test60 scores."""
import csv
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[3]
JOBS=("v26-k1plus-owner-aggregate-r1","v30-h1-aggregate-r1",
      "v30-h2-geometry-r1","v30-h2-length-aggregate-r1","v30-h3-summary-r1",
      "v30-h4-aggregate-r1","v30-h5-holm-r1","v30-h7-aggregate-r1")
DOCS=sorted(set([*ROOT.glob("docs/v29/PAPER_*.md"),*ROOT.glob("docs/v30/PAPER_*.md"),
                 *ROOT.glob("docs/v30/H*_REPORT.md"),*ROOT.glob("docs/v27/K*VERDICT.md"),
                 *ROOT.glob("docs/v28/K*VERDICT.md"),*ROOT.glob("docs/v29/K*VERDICT.md")]))
ALLOW_RELEASED_TEST60=False


def safe(ref):
    normalized=ref.lower().replace("_","-")
    if any(s in normalized for s in ("official-test","official/test","officialtest")):
        raise ValueError("F8 not granted: "+ref)
    if "test60" in normalized or "/v29-test-" in normalized:
        if not ALLOW_RELEASED_TEST60:raise ValueError("Test60 requires explicit released audit scope: "+ref)
        from guard_c3 import load_test60_authority,validate_science_pin
        authority=load_test60_authority()
        validate_science_pin(dict(ref=ref,sha256=authority["allowed_inputs"].get(ref)),
            dict(science_scope="released_test60_independent_verification",
                 test60_authorization_sha256=authority["authorization_sha256"]),authority)
        if ref not in authority["allowed_inputs"]:raise ValueError("Not in released aggregate provenance")
    p=(ROOT/ref).resolve()
    if not p.is_relative_to(ROOT):raise ValueError("Outside repo")
    return p


def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()


def check_file(ref,expected,commit=None):
    if ALLOW_RELEASED_TEST60 and ref == 'outputs/v25/jobs/v29-test-aggregate-r1/run.py':
        # The release authorizes metadata audit of its aggregate source, while
        # the science-input allowlist deliberately excludes analysis code.
        from guard_c3 import load_test60_authority
        authority=load_test60_authority()
        pinned=subprocess.check_output(['git','show',authority['source_commit']+':outputs/v25/jobs/v29-test-aggregate-r1/manifest.json'],cwd=ROOT)
        assert json.loads(pinned)['script_sha256']==expected
        p=ROOT/ref
    else:
        p=safe(ref)
    actual=digest(p) if p.is_file() else None
    row={"path":ref,"expected_sha256":expected,"actual_sha256":actual,
         "status":"PROVENANCE_OK" if actual==expected else "HASH_MISMATCH" if actual else "MISSING_EVIDENCE"}
    if row["status"]!="PROVENANCE_OK" and commit:
        old=subprocess.run(["git","show",commit+":"+ref],cwd=ROOT,capture_output=True)
        if old.returncode==0 and hashlib.sha256(old.stdout).hexdigest()==expected:
            row.update(status="PROVENANCE_OK",resolution="Exact hash at pinned submission commit",historical_commit=commit)
    return row


def flat_numbers(value,pointer=""):
    if isinstance(value,dict):
        for k,v in value.items():yield from flat_numbers(v,pointer+"/"+str(k))
    elif isinstance(value,list):
        for k,v in enumerate(value):yield from flat_numbers(v,pointer+"/"+str(k))
    elif isinstance(value,(int,float)) and not isinstance(value,bool):
        yield pointer,value


def main():
    global ALLOW_RELEASED_TEST60
    parser=argparse.ArgumentParser();parser.add_argument("--released-test60",action="store_true")
    args=parser.parse_args();ALLOW_RELEASED_TEST60=args.released_test60
    stamp=datetime.now(timezone.utc).isoformat()
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    audit=[];documents={};artifact_values={};known_hashes={}
    jobs=JOBS+(("v29-test-aggregate-r1",) if ALLOW_RELEASED_TEST60 else ())
    for name in jobs:
        folder=ROOT/"outputs/v25/jobs"/name;mp=folder/"manifest.json"
        if not mp.exists():
            audit.append({"job":name,"status":"MISSING_EVIDENCE","path":mp.relative_to(ROOT).as_posix()});continue
        m=json.loads(mp.read_text());commit=m.get("submission_commit")
        checks=[]
        for item in m.get("outputs",[]):
            checks.append(check_file(item["path"],item["sha256"],commit))
            known_hashes[item["path"]]=item["sha256"]
        for item in m.get("inputs",[]):
            checks.append(check_file(item["ref"],item["sha256"],commit))
            known_hashes[item["ref"]]=item["sha256"]
        checks.append(check_file((folder/"run.py").relative_to(ROOT).as_posix(),m["script_sha256"],commit))
        result=folder/"collected"/m.get("result_path","result.json")
        r=json.loads(result.read_text()) if result.is_file() else {}
        rpath=result.relative_to(ROOT).as_posix()
        known_hashes[rpath]=digest(result) if result.is_file() else ""
        artifact_values[rpath]=list(flat_numbers(r))
        ids=r.get("source_ids")
        identity={"status":m.get("status"),"kernel_ref":m.get("kernel_ref"),"submission_commit":commit,
                  "result_status":r.get("status"),"result_path":rpath,
                  "declared_n":r.get("n_sources",r.get("n"))}
        if isinstance(ids,list):
            identity.update(source_id_count=len(ids),unique_source_id_count=len(set(map(str,ids))))
        identity["scientific_values_recomputed"]=False
        audit.append(dict(job=name,identity=identity,checks=checks,
                          status="PROVENANCE_OK" if all(c["status"]=="PROVENANCE_OK" for c in checks) else "REVIEW_REQUIRED"))
    rows=[];coverage=[]
    number=re.compile(r"[-+−]?\d+(?:[.,]\d+)*%?")
    documents_to_audit=DOCS+([ROOT/"docs/v29/LOCALISATION_REPORT.md"] if ALLOW_RELEASED_TEST60 else [])
    for doc in documents_to_audit:
        ref=doc.relative_to(ROOT).as_posix();text=doc.read_text()
        # Only explicit linked result files establish document evidence candidates.
        links=[]
        for target in re.findall(r"\]\(([^)]+)\)",text):
            if "://" in target:continue
            resolved=(doc.parent/target.split("#")[0]).resolve()
            if resolved.is_relative_to(ROOT):
                r=resolved.relative_to(ROOT).as_posix()
                if r in artifact_values and r not in links:links.append(r)
        if "K1PLUS" in doc.name:
            r="outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/collected/owner-aggregate/result.json"
            if r in artifact_values and r not in links:links.append(r)
        count=0
        for lineno,line in enumerate(text.splitlines(),1):
            if line.startswith("#"):continue
            visible=re.sub(r"\]\([^)]+\)","]",line)
            visible=re.sub(r"`[^`]*`",lambda m:"" if ("/" in m[0] or len(m[0])>34) else m[0],visible)
            visible=re.sub(r"\b[0-9a-f]{40,64}\b","",visible)
            visible=re.sub(r"https?://\S+","",visible)
            visible=re.sub(r"\b(?:v|H|K|PR|F|G|S|P)\d+[A-Za-z+]*","",visible)
            for pos,match in enumerate(number.finditer(visible),1):
                value=match.group();count+=1
                row={"claim_id":f"C3-{ref.replace('/','_')}-L{lineno}-N{pos}",
                     "value":value,"source_file":ref,"source_line":lineno,
                     "evidence_file":"","expected_sha256":"","status":"NOT_TRACEABLE",
                     "claim_type":"numeric_occurrence_pending_semantic_review",
                     "notes":"Full text: "+line,"evidence_pointer":""}
                normalized=value.replace("−","-").lstrip("+")
                if re.fullmatch(r"-?\d+[.,]\d{3,}",normalized) and not normalized.startswith(("10.000","10,000")):
                    normalized=normalized.replace(",",".");precision=len(normalized.split(".")[1]);matches=[]
                    for artifact in links:
                        for pointer,actual in artifact_values[artifact]:
                            if format(actual,f".{precision}f")==normalized:
                                matches.append((artifact,pointer))
                    if len(matches)==1:
                        artifact,pointer=matches[0]
                        row.update(evidence_file=artifact,expected_sha256=known_hashes[artifact],
                                   status="PROVENANCE_OK",evidence_pointer=pointer,
                                   claim_type="report_decimal",
                                   notes="Unique rounded scalar match in explicitly linked result; numerical reproduction still pending. "+line)
                rows.append(row)
        coverage.append({"source_file":ref,"source_sha256":digest(doc),"numeric_occurrences":count,"linked_primary_results":links})
    out=ROOT/"outputs/lanes/c3/provenance";out.mkdir(parents=True,exist_ok=True)
    result={"utc":stamp,"source_head":head,"scope":"TRAIN and explicitly released test60" if ALLOW_RELEASED_TEST60 else "TRAIN K1+ and H aggregates only",
            "scientific_recomputation":False,"test60_opened":ALLOW_RELEASED_TEST60,"jobs":audit,"documents":coverage}
    (out/"v1_initial_audit.json").write_text(json.dumps(result,indent=2)+"\n")
    dest=ROOT/"docs/lanes/c3/CLAIMS_LEDGER.csv"
    fields=["claim_id","value","source_file","source_line","evidence_file","expected_sha256","status","claim_type","notes","evidence_pointer"]
    with dest.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    print(json.dumps({"job_statuses":{r["job"]:r["status"] for r in audit},
                      "documents":len(coverage),"numeric_occurrences":len(rows),
                      "provenance_mapped":sum(r["status"]=="PROVENANCE_OK" for r in rows)}))

if __name__=="__main__":main()
