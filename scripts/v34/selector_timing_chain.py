"""Bind a separately measured C1-170 timing chain to the scored selector experiment."""
import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
c4_scripts = str(ROOT / "scripts/lanes/c4")
sys.path.insert(0, c4_scripts)
try:
    from selector_timing_v35 import NATIVE_PATH, NATIVE_SHA, load_c2, load_pr5, tables
finally:
    sys.path.remove(c4_scripts)


def checked_stage(path, expected, native, pipeline_sha):
    stage = load_pr5(path)
    if (stage["version"] != 1 or stage["stage_ref"] != native["ref"]
            or stage["stage_sha256"] != NATIVE_SHA or stage["pipeline_sha256"] != pipeline_sha
            or stage["dataset_revision"] != native["revision"]):
        raise ValueError("PR5 observation belongs to another native release or pipeline")
    sources = {r["row_id"]: r["x"]["sha256"] for r in native["rows"] if r["status"] == "READY"}
    rows = {}
    for r in stage["rows"]:
        key = r["row_id"]
        if (key in rows or key not in expected
                or any(r[field] != expected[key][field] for field in ("source_id", "prompt", "types"))):
            raise ValueError(f"Different or duplicate registered PR5 input: {key}")
        if r["status"] == "READY" and r["x"]["sha256"] != sources[key]:
            raise ValueError(f"PR5 used a different original X: {key}")
        rows[key] = r
    if stage["n_requested"] != len(rows) or stage["n_ready"] != sum(r["status"] == "READY" for r in rows.values()):
        raise ValueError("Inconsistent PR5 coverage")
    return stage, rows


def verify_replication(quality_path, job_dirs, stage_paths, scored_c2, scored_pr5, roster, pipeline_sha, reported):
    raw = (ROOT / NATIVE_PATH).read_bytes()
    if hashlib.sha256(raw).hexdigest() != NATIVE_SHA:
        raise ValueError("Original native selector manifest differs")
    native = json.loads(raw)
    expected = {r["row_id"]: r for r in roster["rows"]}
    quality, quality_rows = checked_stage(quality_path, expected, native, pipeline_sha)
    if quality["ref"] != scored_pr5 or quality_rows.keys() != expected.keys() or quality["n_ready"] != len(expected):
        raise ValueError("Quality PR5 manifest does not identify the scored release")

    runs = [load_c2(folder) for folder in job_dirs]
    stages = []
    members = {}
    for path in stage_paths:
        stage, rows = checked_stage(path, expected, native, pipeline_sha)
        if stage["n_ready"]:
            for field in ("image", "active_gpu", "active_device", "batch_rows", "precision", "amp", "tf32",
                          "warm_up_rows", "torch_version", "cuda_version", "chunk_starts", "valid_samples"):
                if field not in quality["hardware"] or stage["hardware"].get(field) != quality["hardware"][field]:
                    raise ValueError(f"Quality and timing PR5 configurations differ in {field}")
        stages.append(stage)
        members[stage["ref"], stage["version"]] = (stage, rows)
    for run in runs:
        manifest = run["manifest"]
        loc = manifest["input_manifest"]
        upstream = members.get((loc["ref"], loc["version"]))
        if (type(run["key"][1]) is not int or run["key"][1] < 1
                or not upstream or loc["path"] != "selector_pr5/manifest.json"
                or loc.get("sha256") != upstream[0]["file_sha256"] or manifest["pipeline_sha256"] != pipeline_sha
                or manifest["selection_release"] != "C1-170"):
            raise ValueError("Timing render is not bound to its actual PR5 manifest")
        for row in manifest["rows"]:
            if row["status"] != "READY":
                continue
            key = row["row_id"]
            pr5 = upstream[1].get(key)
            if (not pr5 or pr5["status"] != "READY"
                    or any(row[f] != pr5[f] for f in ("source_id", "types", "prompt"))
                    or row["x_sha256"] != pr5["x"]["sha256"]
                    or row["latent_sha256"] != pr5["latent"]["sha256"]):
                raise ValueError(f"Timed output used a different conditioning row: {key}")

    ids = {key: r["source_id"] for key, r in expected.items()}
    rebuilt, _ = tables(ids, runs, stages)
    quality_locator = dict(ref=quality["ref"], version=quality["version"], path="selector_pr5/manifest.json",
                           sha256=quality["file_sha256"])
    for row in rebuilt:
        model = row["separator"]
        published = reported[model]
        quality_chain = json.loads(published["quality_chain"])
        quality_render = [r for r in quality_chain["c2"] if (r["ref"], r["version"]) == (scored_c2, 1)]
        if (len(quality_render) != 1
                or not all(quality_render[0]["input_manifest"].get(k) == v for k, v in quality_locator.items())
                or not any(all(r.get(k) == v for k, v in quality_locator.items()) for r in quality_chain["pr5"])):
            raise ValueError(f"C4 quality chain differs from the scored releases for {model}")
        measured = json.loads(published["measured_chain"])
        replay = json.loads(row["measured_chain"])
        # A local directory name can differ between checkouts. Ref, version, path and digests identify releases.
        for chain in (measured, replay):
            for item in chain["c2"]:
                item.pop("job_folder", None)
        if measured != replay:
            raise ValueError(f"C4 recorded different measured releases for {model}")
        for field in ("ready_rows", "paired_rows", "complete_tracks", "same_hardware_across_arms",
                      "protocol_hardware_and_batch", "shared_pr5_matches_registered_hardware", "weight_sha256"):
            value = "" if row[field] is None else str(row[field])
            if published[field] != value:
                raise ValueError(f"C4 {field} differs from the measured chain for {model}")
        for field in ("c2_refs", "pr5_refs"):
            if set(row[field].split("|")) != set(published[field].split("|")):
                raise ValueError(f"C4 {field} differs from the measured chain for {model}")
        if json.loads(row["hardware"]) != json.loads(published["hardware"]):
            raise ValueError(f"C4 hardware differs from the measured chain for {model}")
        for field in ("native_audio_s", "full_staged_s", "full_staged_s_per_audio_s"):
            value = row[field]
            if ((value is None) != (published[field] == "")
                    or value is not None and not math.isclose(value, float(published[field]), rel_tol=1e-12, abs_tol=0)):
                raise ValueError(f"C4 {field} differs from the measured chain for {model}")
        if row["full_staged_s"] is not None:
            if round(Decimal(published["full_staged_s"]) * 10**9) != round(Decimal(str(row["full_staged_s"])) * 10**9):
                raise ValueError(f"C4 whole-pipeline time differs at the worker clock precision for {model}")
    return {"c2": sorted(f"{r['key'][0]}@{r['key'][1]}" for r in runs),
            "pr5": sorted(f"{s['ref']}@{s['version']}" for s in stages)}
