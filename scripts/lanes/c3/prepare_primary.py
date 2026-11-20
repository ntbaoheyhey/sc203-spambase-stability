"""Hash, select and serialize existing TRAIN records; no numerical work on Mac."""
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT, guard
from prepare_initial import make

PINS = {}
METRICS = ("pq", "visqol", "kl", "mel_ssim")
IDENTITY = ("source_id", "item_id", "domain", "group", "input_group", "arm",
            "aligned", "region", "kind", "start", "stop", "support", "support_id")


def read(ref, expected=None):
    assert ref.startswith(("outputs/v25/", "outputs/v26/", "outputs/lanes/c3/", "docs/"))
    assert "test60" not in ref.lower() and "/v29-test-" not in ref
    raw = (ROOT/ref).read_bytes(); sha = hashlib.sha256(raw).hexdigest()
    if expected:
        assert sha == expected, "Hash mismatch: "+ref
    if ref in PINS:
        assert PINS[ref] == sha
    PINS[ref] = sha
    return raw


def result(job):
    folder = "outputs/v25/jobs/"+job
    m = json.loads(read(folder+"/manifest.json"))
    ref = folder+"/collected/"+m["result_path"]
    hashes = {o["path"]: o["sha256"] for o in m["outputs"]}
    return json.loads(read(ref, hashes[ref])), m


def select_rows(ref, sha, arms, regions, ids=None, raw_only=False):
    rows = []
    for line in read(ref, sha).splitlines():
        row = json.loads(line)
        if row["arm"] not in arms or row["region"] not in regions:
            continue
        if ids is not None and row["source_id"] not in ids:
            continue
        if raw_only and row["aligned"]:
            continue
        rows.append({k: row[k] for k in (*IDENTITY, *METRICS) if k in row})
    return rows


def slim_expected(r, study):
    keys = ["source_ids", "seed", "bootstrap_draws", "runtime",
            "primary_scalars" if study == "K1+" else "contrasts"]
    return {k: r[k] for k in keys}


def main():
    guard()
    h5, hm = result("v30-h5-holm-r1")
    k1, km = result("v26-k1plus-owner-aggregate-r1")
    h1, am = result("v30-h1-aggregate-r1")
    cohort_ref = "outputs/v26/cohorts/k1plus_train64.json"
    cohort = json.loads(read(cohort_ref))
    assert k1["source_ids"] == h1["source_ids"] == cohort["source_ids"]
    row_pins = [i for i in hm["inputs"] if "/rows/" in i["ref"]]
    originals = {}
    for item in hm["inputs"]:
        if "owner-aggregate/result.json" in item["ref"]:
            r = json.loads(read(item["ref"], item["sha256"]))
            originals[item["sha256"]] = {
                k: r[k] for k in ["source_ids", "all_source_ids", "selection_source_ids",
                                  "n_sources", "chosen", "baseline", "cohort_sha256"] if k in r}
    families = {}
    family_paths = {"K1+": "/v26-k1plus-score-", "K2": "/v26-k2-score-",
                    "K3": "/v26-k3-score-", "K5": "/v26-k5-score-",
                    "K7a": "/v26-k7-score-", "K7b": "/v26-k7-latent-score-"}
    for claim in h5["rows"]:
        label = claim["label"]; rows = []
        regions = {"blend_%02d" % i for i in range(9)} if label.startswith("K7") else {claim["target"]}
        for item in row_pins:
            if family_paths[label] in item["ref"]:
                rows.extend(select_rows(item["ref"], item["sha256"],
                            {claim["chosen"], claim["baseline"]}, regions,
                            set(claim["source_ids"]), raw_only=True))
        families[label] = dict(expected=claim, rows=rows,
                              original=originals[claim["source_result_sha256"]])
    krows = []
    for item in row_pins:
        if family_paths["K1+"] in item["ref"]:
            krows.extend(select_rows(item["ref"], item["sha256"],
                         {"S_on", "S_off"}, {"tail", "whole"}))
    hrows = []
    for item in am["inputs"]:
        if "/h1-score/result.json" not in item["ref"]:
            continue
        sr = json.loads(read(item["ref"], item["sha256"]))
        folder = str(Path(item["ref"]).parent)
        for f in sr["files"]:
            if not f["path"].startswith("rows/") or not f["path"].endswith(".jsonl"):
                continue
            if f["path"].rsplit("-", 1)[-1] not in {"P5.jsonl", "S_on.jsonl", "S_off.jsonl"}:
                continue
            hrows.extend(select_rows(folder+"/"+f["path"], f["sha256"],
                         {"P5", "S_on", "S_off"}, {"head", "tail", "whole"}))
    old_inference = {}
    for item in km["inputs"]:
        if "/k1plus-inference/result.json" not in item["ref"]:
            continue
        r = json.loads(read(item["ref"], item["sha256"]))
        for source in r["rows"]:
            sid = source["source_id"]; assert sid not in old_inference
            old_inference[sid] = source
    new_inference = {}
    for item in am["inputs"]:
        if "/h1-inference/result.json" not in item["ref"]:
            continue
        r = json.loads(read(item["ref"], item["sha256"]))
        assert r["new_execution_arms"] == ["P5"] and r["aliases"] == {"P5K1": "P5"}
        for source in r["rows"]:
            sid = source["source_id"]; assert sid not in new_inference
            new_inference[sid] = dict(source, arms={**old_inference[sid]["arms"], **source["arms"]})
    assert set(old_inference) == set(new_inference) == set(cohort["source_ids"])
    c3_h2 = "outputs/lanes/c3/jobs/c3-h2g-r1/collected/c3-h2g/result.json"
    h2, _ = result("v30-h2-geometry-r1")
    payload = dict(h2=dict(independent=json.loads(read(c3_h2)), expected=h2),
                   k1=dict(expected=slim_expected(k1, "K1+"), cohort=cohort, rows=krows,
                           inference_rows=list(old_inference.values())),
                   h1=dict(expected=slim_expected(h1, "H1"), cohort=cohort, rows=hrows,
                           inference_rows=list(new_inference.values())), h5=families)
    for ref in ["docs/v26/prereg/K1plus.md", "docs/v26/prereg/K1PLUS_SCALE_IMPLEMENTATION.md",
                "docs/v30/prereg/H1.md", "docs/v30/prereg/H2.md", "docs/v30/prereg/H5.md",
                "docs/lanes/c3/CLEAN_ROOM.md", "docs/lanes/c3/V3_SELECTION.md"]:
        read(ref)
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()
    packed = gzip.compress(raw, mtime=0)
    sources = ["src/lanes/c3/independent_stats.py", "src/lanes/c3/verify_primary.py"]
    code = "\n".join((ROOT/p).read_text() for p in sources)
    code += "\nimport gzip,base64\n"
    code += "payload_bytes=gzip.decompress(base64.b85decode("+repr(base64.b85encode(packed).decode())+"))\n"
    code += "assert hashlib.sha256(payload_bytes).hexdigest()=="+repr(hashlib.sha256(raw).hexdigest())+"\n"
    code += "run_verification(json.loads(payload_bytes))\n"
    ast.parse(code)
    make("c3-primary-r1", "vanthinhh", code, "c3-primary",
         inputs=sorted(PINS), source_files=sources, priority=1)
    folder = ROOT/"outputs/lanes/c3/jobs/c3-primary-r1"
    (folder/"payload.json.gz").write_bytes(packed)
    (folder/"payload-provenance.json").write_text(json.dumps({
        "payload_sha256": hashlib.sha256(raw).hexdigest(),
        "compressed_sha256": hashlib.sha256(packed).hexdigest(),
        "factory": "scripts/lanes/c3/prepare_primary.py", "science_executed_locally": False,
        "input_files": len(PINS), "row_counts": {
            "k1": len(krows), "h1": len(hrows), **{k: len(v["rows"]) for k, v in families.items()}},
        "clean_room_analysis_read": False}, indent=2)+"\n")
    print(json.dumps(dict(package_bytes=len(code.encode()), compressed_bytes=len(packed), inputs=len(PINS))))


if __name__ == "__main__":
    main()
