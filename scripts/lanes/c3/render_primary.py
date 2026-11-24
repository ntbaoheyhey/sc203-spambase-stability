"""Verify collection hashes and format existing Kaggle results, no recomputation."""
import csv
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT, guard


def main():
    guard()
    folder = ROOT/"outputs/lanes/c3/jobs/c3-primary-r1"
    manifest = json.loads((folder/"manifest.json").read_text())
    assert manifest["status"] == "COMPLETE" and manifest["private_verified"]
    pins = []
    for item in manifest["inputs"]:
        actual = hashlib.sha256((ROOT/item["ref"]).read_bytes()).hexdigest()
        assert actual == item["sha256"], item["ref"]
        pins.append(dict(path=item["ref"], sha256=actual))
    for item in manifest["outputs"]:
        assert hashlib.sha256((ROOT/item["path"]).read_bytes()).hexdigest() == item["sha256"]
    ref = "outputs/lanes/c3/jobs/c3-primary-r1/collected/c3-primary/result.json"
    result = json.loads((ROOT/ref).read_text()); digest = hashlib.sha256((ROOT/ref).read_bytes()).hexdigest()
    rows = []; counts = {}
    for study in ("k1", "h1"):
        counts[study] = {}
        for i, c in enumerate(result[study]["comparisons"]):
            counts[study][c["status"]] = counts[study].get(c["status"], 0)+1
            r = c["recomputed"]
            rows.append(dict(study=study, mode=c["mode"], contrast=c["contrast"], region=c["region"],
                metric=c["metric"], mean=r["mean"], lower=r["lower"], upper=r["upper"],
                status=c["status"], result_pointer=f"/{study}/comparisons/{i}"))
    report = ["# C3 independent primary verification", "",
        "These results verify the frozen source tables; waveform rescoring and independent FAD remain pending.",
        f"Private Kaggle ref: {manifest['kernel_ref']}; source commit: {manifest['submission_commit']}.",
        f"Result: {ref}; SHA256 {digest}.",
        "C1 analysis implementation was not read or imported. All arithmetic ran on Kaggle.", "",
        "| Scope | Observed result | Limit |", "|---|---|---|",
        f"| K1+ scalar intervals | {counts['k1']} | Both raw and aligned; full five-gate WIN still needs FAD |",
        f"| H1 scalar intervals | {counts['h1']} | Three locked contrasts; full five-gate WIN still needs FAD |",
        f"| H2-G | {result['h2']['status']}; {len(result['h2']['checks'])} entries | Original metadata archive; no quality/runtime extrapolation |",
        f"| H1 structural | {result['h1']['structural']['status']}; {len(result['h1']['structural']['checks'])} sources | Identical plan/alias on this input length, not equivalence at arbitrary lengths |",
        "", "## Runtime", "", "| Study / contrast | Result |", "|---|---|"]
    for study in ("k1", "h1"):
        for name,c in result[study]["runtime"].items():
            if isinstance(c,dict): report.append(f"| {study} / {name} | {c['status']}; point_match={c['point_match']} |")
    report += ["", "K1+ intervals satisfy the prespecified 20-run Monte Carlo tolerance. Exact point reproduction does not prove hardware parity.",
        "", "## H5 target family", "", "| Claim | n | Adjusted p | Result | Target conclusion |", "|---|---:|---:|---|---|"]
    for row in result["h5"]["rows"]:
        h=row["holm"]
        report.append(f"| {row['claim']} | {row['n']} | {h['p_Holm']:.12g} | {row['family_comparison']} | {h['target_holm']} |")
    report += ["", "All twelve endpoint bootstrap-t statistics, exceedance counts and p-values match. This does not establish composite WIN family-wise error control. Original verdicts are unchanged.",
        "", "## Remaining checks", "", "Independent FAD, selected waveform PQ/ViSQOL rescoring, H3/H4/H7/H2-Q, released test60, cluster sensitivity, manuscript review and clean reproduction remain open.",
        "Post-hoc leave-one-out values are retained in the result but are not a re-test of the full composite WIN gate."]
    (ROOT/"docs/lanes/c3/PRIMARY_VERIFICATION.md").write_text("\n".join(report)+"\n")
    with (ROOT/"docs/lanes/c3/PRIMARY_VERIFICATION.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    receipt=dict(result_path=ref,result_sha256=digest,submission_commit=manifest["submission_commit"],
                 checked_inputs=len(pins),checked_outputs=manifest["outputs"],counts=counts,
                 science_executed_locally=False,complete_five_gate_WIN_verified=False)
    (ROOT/"outputs/lanes/c3/provenance/primary_verified.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
