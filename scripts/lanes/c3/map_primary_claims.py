"""Map reviewed report table semantics to already-computed Kaggle comparisons."""
import csv
import hashlib
import json
from pathlib import Path
import re
from guard_c3 import ROOT, guard


def main():
    guard()
    result_ref = "outputs/lanes/c3/jobs/c3-primary-r1/collected/c3-primary/result.json"
    result = json.loads((ROOT/result_ref).read_text())
    digest = hashlib.sha256((ROOT/result_ref).read_bytes()).hexdigest()
    ledger = ROOT/"docs/lanes/c3/CLAIMS_LEDGER.csv"
    with ledger.open() as f:
        reader = csv.DictReader(f); fields = reader.fieldnames; records = list(reader)
    by_line = {}
    for row in records:
        by_line.setdefault((row["source_file"], int(row["source_line"])), []).append(row)
    updated = []
    def bind(source, line, bindings):
        occurrences = by_line[(source, line)]
        assert len(occurrences) == len(bindings), (source, line, len(occurrences), len(bindings))
        for row, (value, pointer, status) in zip(occurrences, bindings):
            text = row["value"].replace("−", "-").lstrip("+").replace(",", ".")
            precision = len(text.split(".")[1]) if "." in text else 0
            assert format(value, f".{precision}f") == text, (source, line, text, value)
            row.update(status=status, evidence_file=result_ref, expected_sha256=digest,
                       evidence_pointer=pointer, claim_type="semantic_report_row_independently_verified",
                       notes="Reviewed study/contrast/region/metric/mode and reported rounding; no scientific recomputation on Mac.")
            updated.append(row["claim_id"])
    def interval(study, contrast, region, metric):
        bindings = []
        for mode in ("raw", "aligned"):
            found = [(i,c) for i,c in enumerate(result[study]["comparisons"])
                     if (c["contrast"], c["region"], c["metric"], c["mode"]) == (contrast,region,metric,mode)]
            assert len(found) == 1
            i,c = found[0]
            for key,value in [("mean",c["expected"]["mean"]),("ci95/0",c["expected"]["ci95"][0]),("ci95/1",c["expected"]["ci95"][1])]:
                bindings.append((value,f"/{study}/comparisons/{i}/expected/{key}",c["status"]))
        return bindings
    source = "docs/v28/K1PLUS_SCALE_VERDICT.md"
    for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
        match = re.match(r"\| (tail|whole) / (pq|visqol|mel_ssim|kl) \|", text)
        if match: bind(source,line,interval("k1","S_on-S_off",*match.groups()))
    source = "docs/v30/H1_REPORT.md"; section = ""
    metrics = {"PQ":"pq","ViSQOL":"visqol","Mel-SSIM":"mel_ssim","raw-unit KL":"kl"}
    for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
        if text.startswith("## "): section=text
        match=re.match(r"\| (Tail|Whole) (PQ|ViSQOL|Mel-SSIM|raw-unit KL) \|",text)
        if match:
            contrast = "S_on_minus_P5" if "K1+ nominal" in section else "P5_minus_S_off"
            region,metric=match.groups()
            bind(source,line,interval("h1",contrast,region.lower(),metrics[metric]))
        if text.startswith("| PR5−baseline |") or text.startswith("| K1+ nominal−PR5 |"):
            contrast="P5_minus_S_off" if text.startswith("| PR5") else "S_on_minus_P5"
            c=result["h1"]["runtime"][contrast]
            bind(source,line,[(v,f"/h1/runtime/{contrast}/expected/{p}",c["status"]) for p,v in
                [("mean",c["expected"]["mean"]),("ci95/0",c["expected"]["ci95"][0]),("ci95/1",c["expected"]["ci95"][1])]])
    source="docs/v30/H5_REPORT.md"
    for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
        match=re.match(r"\| (K1\+|K2|K3|K5|K7a|K7b) \|",text)
        if not match: continue
        i,row=next((i,r) for i,r in enumerate(result["h5"]["rows"]) if r["claim"]==match.group(1))
        bindings=[(row["n"],f"/h5/rows/{i}/n",row["family_comparison"])]
        for key in ["p_PQ","p_ViSQOL","p_claim","p_Holm"]:
            bindings.append((row["holm"][key],f"/h5/rows/{i}/holm/{key}",row["family_comparison"]))
        bind(source,line,bindings)
    with ledger.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(records)
    receipt=dict(result_path=result_ref,result_sha256=digest,reviewed_claim_ids=updated,
                 source_documents={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest()
                    for s in ["docs/v28/K1PLUS_SCALE_VERDICT.md","docs/v30/H1_REPORT.md","docs/v30/H5_REPORT.md"]},
                 mapping_basis="Explicit semantic table rows; other numeric occurrences remain unreviewed",
                 scientific_recomputation=False)
    (ROOT/"outputs/lanes/c3/provenance/primary_semantic_claims.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(dict(semantic_claims_updated=len(updated))))


if __name__ == "__main__":
    main()
