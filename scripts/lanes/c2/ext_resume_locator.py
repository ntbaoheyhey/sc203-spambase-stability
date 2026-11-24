"""Keep original C3-facing waveform locations for rows restored by the frozen EXT runner."""
import hashlib
import json
from pathlib import Path


def retained_locators(spec, current, result, prior_dir):
    previous_path = prior_dir / "manifest.json"
    previous = json.loads(previous_path.read_text()) if previous_path.is_file() else None
    if previous and (previous["design_commit"], previous["shard_id"]) != (current["design_commit"],current["shard_id"]):
        raise ValueError("Different original EXT design or shard")
    index = {(r["row_id"],r["arm"]):r for r in previous["rows"]} if previous else {}
    if previous and len(index)!=len(previous["rows"]):
        raise ValueError("Conflicting prior EXT keys")
    candidates = {(r["row_id"],r["arm"]):r for r in result["details"] if r["reused"]}
    for row in current["rows"]:
        key = (row["row_id"],row["arm"])
        detail = candidates.get(key)
        row["reused"] = detail is not None
        if not detail or row["status"]!="READY":
            continue
        meta = prior_dir/"items"/key[0]/"row.json"
        if not meta.is_file():
            continue  # This row was recovered from the current working directory.
        record = json.loads(meta.read_text())
        if record.get("input_identity")!=detail["input_identity"] or record.get("sha256")!=detail["sha256"]:
            continue
        previous_row = index.get(key)
        if previous_row and previous_row["status"] == "READY":
            original = previous_row["audio"]
            if (previous_row["source_id"]!=row["source_id"] or original["sha256"]!=detail["sha256"]
                    or not original["ref"] or not original["path"] or original["version"]<1):
                raise ValueError("Prior published locator disagrees with restored row " + key[0])
            row["audio"] = original
        else:
            # After a worker interruption there may be only a complete per-row record and WAV.
            prior_wav = prior_dir/detail["path"]
            if not prior_wav.is_file() or hashlib.sha256(prior_wav.read_bytes()).hexdigest()!=detail["sha256"]:
                raise ValueError("Incomplete original EXT row " + key[0])
            ref = spec["resume_ref"]
            row["audio"] = dict(ref=ref,version=spec["input_versions"][ref],path="hc1/"+detail["path"],
                                sha256=detail["sha256"])
        detail["origin_audio"] = row["audio"]


def main_ext_resume(spec, files):
    main_ext_hc1(spec,files)
    out=Path.cwd()/"hc1"
    manifest=json.loads((out/"manifest.json").read_text())
    result=json.loads((out/"result.json").read_text())
    prior=ext_mount(Path.cwd().parent/"input",spec["resume_ref"])/"hc1"
    try:
        retained_locators(spec,manifest,result,prior)
    except Exception as exc:
        # A conflicting locator must never be consumed as a completed handoff.
        (out/"manifest.json").unlink(missing_ok=True)
        result.update(status="ERROR_EXT_RESUME_LOCATOR",error=repr(exc))
        (out/"result.json").write_text(json.dumps(result,indent=2))
        raise
    for name,data in (("manifest",manifest),("result",result)):
        temp=out/(name+".tmp")
        temp.write_text(json.dumps(data,indent=2))
        temp.replace(out/(name+".json"))
