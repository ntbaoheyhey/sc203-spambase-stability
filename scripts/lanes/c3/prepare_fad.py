"""Package lossless existing whole-source embeddings; no scientific arithmetic."""
import ast
import base64
import gzip
import hashlib
import json
import struct
from pathlib import Path
from guard_c3 import ROOT, guard
from prepare_initial import make
from prepare_primary import PINS, read, result


def build(study, job, mode):
    PINS.clear()
    expected, manifest = result(job)
    ids = expected["source_ids"]
    arms = ["C", "P5", "S_off"] if study == "h1" else ["C", "S_on", "S_off"]
    rows = {arm: {} for arm in arms}
    identity = []
    for pin in manifest["inputs"]:
        if "-score/result.json" not in pin["ref"]:
            continue
        score = json.loads(read(pin["ref"], pin["sha256"]))
        folder = str(Path(pin["ref"]).parent)
        for item in score["files"]:
            path = item["path"]
            if not path.startswith("embeddings/") or path.rsplit("-", 1)[-1] not in {a+".jsonl" for a in arms}:
                continue
            selected = []
            for line in read(folder+"/"+path, item["sha256"]).splitlines():
                row = json.loads(line)
                if row["region"] == "whole" and row["aligned"] == (mode == "aligned"):
                    selected.append(row)
            assert len(selected) == 1
            row = selected[0]; arm = row["arm"]; sid = row["source_id"]
            assert sid in ids and sid not in rows[arm]
            assert len(row["embedding"]) == 512
            rows[arm][sid] = row["embedding"]
            identity.append({k: v for k, v in row.items() if k != "embedding"})
    arrays = {}
    for arm in arms:
        assert set(rows[arm]) == set(ids)
        flat = [v for sid in ids for v in rows[arm][sid]]
        raw = struct.pack("<"+"d"*len(flat), *flat)
        assert list(struct.unpack("<"+"d"*len(flat), raw)) == flat, "Lossless float64 transport required"
        arrays[arm] = dict(dtype="<f8", shape=[64, 512], sha256=hashlib.sha256(raw).hexdigest(),
                           gzip_b85=base64.b85encode(gzip.compress(raw, mtime=0)).decode())
    contrasts = ({"S_on-S_off": ["S_on", "S_off"]} if study == "k1" else {
        "P5_minus_S_off": ["P5", "S_off"]})
    targets = ({"S_on-S_off": expected["fad"][mode]} if study == "k1" else expected["fad"][mode])
    source_payload = json.dumps(dict(identity=identity, arrays={a: v["sha256"] for a,v in arrays.items()}), sort_keys=True).encode()
    payload = dict(study=study, mode=mode, arrays=arrays, source_ids=ids, seed=expected["seed"],
                   contrasts=contrasts, expected=targets, source_payload_sha256=hashlib.sha256(source_payload).hexdigest())
    for ref in ["docs/lanes/c3/CLEAN_ROOM.md", "docs/v26/prereg/K1plus.md", "docs/v30/prereg/H1.md"]:
        read(ref)
    raw = json.dumps(payload, separators=(",", ":"), allow_nan=False).encode()
    packed = gzip.compress(raw, mtime=0)
    source_ref = "src/lanes/c3/independent_fad.py"
    code = (ROOT/source_ref).read_text()+"\nimport gzip\n"
    code += "payload_bytes=gzip.decompress(base64.b85decode("+repr(base64.b85encode(packed).decode())+"))\n"
    code += "assert hashlib.sha256(payload_bytes).hexdigest()=="+repr(hashlib.sha256(raw).hexdigest())+"\n"
    code += "run_fad(json.loads(payload_bytes))\n"
    ast.parse(code)
    name = "c3-fad-"+study+"-"+mode+"-r1"
    make(name, "vanthinhh", code, "c3-fad", inputs=sorted(PINS),
         source_files=[source_ref, "scripts/lanes/c3/prepare_fad.py"], priority=2)
    folder = ROOT/"outputs/lanes/c3/jobs"/name
    saved = json.loads((folder/"manifest.json").read_text())
    assert saved["status"] == "PREPARED" and (folder/"run.py").read_text() == code
    saved["source_hashes"]["scripts/lanes/c3/prepare_fad.py"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (folder/"manifest.json").write_text(json.dumps(saved, indent=2)+"\n")
    (folder/"payload.json.gz").write_bytes(packed)
    (folder/"payload-provenance.json").write_text(json.dumps(dict(
        payload_sha256=hashlib.sha256(raw).hexdigest(), compressed_sha256=hashlib.sha256(packed).hexdigest(),
        source_payload_sha256=payload["source_payload_sha256"], embedding_identity=identity,
        input_files=len(PINS), science_executed_locally=False, c1_analysis_read=False,
        transport="Lossless float64, every JSON scalar round-tripped before packaging"), indent=2)+"\n")


if __name__ == "__main__":
    guard()
    for study, job in [("k1", "v26-k1plus-owner-aggregate-r1"), ("h1", "v30-h1-aggregate-r1")]:
        for mode in ["raw", "aligned"]:
            build(study, job, mode)
