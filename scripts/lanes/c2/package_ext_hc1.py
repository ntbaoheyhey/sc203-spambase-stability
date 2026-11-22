"""Package one C1-163 transfer shard or a four-effect DEV_FIT fixture on private Kaggle."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess

from package_v34 import C2_ROUND2_FREEZE, C3_PIN, JOBS, ROOT, bundle_files, package_job

RENDER_JOB = "c2-v34-r2-prompt-vocal-fit32-r1"
CHECKPOINT = "5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db"
DESIGN_PIN = "b869ec0ad0330e5d3a6e713b0846dfc15d08cb41"
ARM = "IAD_PLABELS_VSTEM_SONIC_w0500"
FIXTURE = ("1184762_deg3", "1492585_deg2", "1492585_deg3", "1683638_deg4")
EFFECTS = ("dark", "xband", "comp", "volume")


def at(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def pin(ref, version, path, digest=None):
    parts = Path(path)
    if (not re.fullmatch(r"[\w.-]+/[\w.-]+", ref) or any(s in (".","..") for s in ref.split("/"))
            or type(version) is not int or version < 1
            or not path or parts.is_absolute() or ".." in parts.parts or not parts.name):
        raise ValueError("Invalid private artifact locator")
    loc = {"ref": ref, "version": version, "path": path}
    if digest is not None:
        if not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Invalid locator SHA256")
        loc["sha256"] = digest
    return loc


def locator(value):
    return pin(value["ref"], value["version"], value["path"], value.get("sha256"))


def fixture_plan(frozen):
    folder = JOBS / RENDER_JOB
    prior = frozen["segments"][0]
    reference_ref = frozen["kernel_ref"]
    latent = prior["latent"]
    ref = latent["kernel_ref"]
    base = "outputs/lanes/c3/jobs/c3-v33-latent-fit4-r1/collected/c3-v33-latents/"
    header = at(C3_PIN, base + "result.json")
    if sha256(header).hexdigest() != latent["result_sha256"]:
        raise ValueError("Development latent release differs from the frozen render")
    index = {r["row_id"]: r for r in json.loads(header)["items"]}
    scored = json.loads((folder / "collected" / prior["name"] / "scoring_request.json").read_text())
    original = {r["row_id"]: r for r in scored["items"]}
    rows = []
    for key in FIXTURE:
        relative = "items/" + key + "/"
        raw = at(C3_PIN, base + relative + "record.json")
        if sha256(raw).hexdigest() != index[key]["record_sha256"]:
            raise ValueError("Development latent record changed")
        rec, earlier = json.loads(raw), original[key]
        if (any(rec[k] != earlier[k] for k in ("prompt", "source_id", "row_id", "types", "split"))
                or rec["split"] != "DEV_FIT" or rec["contract_sha256"] != latent["contract_sha256"]
                or rec["X_flac_sha256"] != earlier["arms"]["X"]["sha256"]):
            raise ValueError("Latent and frozen development render are for different inputs")
        artifacts = {f["name"]: pin(ref, 1, "c3-v33-latents/" + relative + f["name"], f["sha256"])
                     for f in rec["files"]}
        x = dict(artifacts["X.flac"], pcm_float32_sha256=rec["X_pcm_float32_sha256"])
        ref_wave = earlier["arms"][ARM]
        rows.append(dict(row_id=key, source_id=rec["source_id"], prompt=rec["prompt"], split="DEV_FIT",
                         effect=rec["types"][0], x=x, z_hat=artifacts["latents.npz"],
                         s_float=artifacts["S_FLOAT.wav"],
                         hc1_reference=pin(reference_ref, 1, ref_wave["path"], ref_wave["sha256"])))
    return dict(split="DEV_FIT", shard_id="dev-fit-four-effects", design_commit=DESIGN_PIN,
                recipe_sha256=latent["result_sha256"], release_status="FINAL", rows=rows, unavailable=[],
                input_manifest=pin(ref, 1, "c3-v33-latents/result.json", latent["result_sha256"]),
                input_versions={ref: 1, reference_ref: 1})


def parse_shard(body, design_commit, recipe_bytes, input_manifest):
    spec = json.loads(body)
    if (design_commit != DESIGN_PIN or spec["design_commit"] != design_commit
            or not re.fullmatch("s00[1-8]", spec["shard_id"]) or spec["status"] not in ("PARTIAL", "FINAL")):
        raise ValueError("Design commit, shard ID or status differs from C1-163")
    recipes = list(csv.DictReader(io.StringIO(recipe_bytes.decode("utf-8"))))
    sources = sorted({r["source_id"] for r in recipes})
    start = (int(spec["shard_id"][1:]) - 1) * 5
    expected = {r["row_id"]: r for r in recipes if r["source_id"] in sources[start:start+5]}
    keys = [r["row_id"] for r in spec["rows"]]
    if (len(sources) != 40 or len(recipes) != 160 or len(expected) != 20 or not keys
            or len(keys) != len(set(keys)) or not set(keys) <= expected.keys()
            or (spec["status"] == "FINAL" and set(keys) != expected.keys())):
        raise ValueError("Release membership differs from the registered five-source shard")
    ready, missing = [], []
    versions = {input_manifest["ref"]: input_manifest["version"]}
    for row in spec["rows"]:
        recipe = expected[row["row_id"]]
        if any(row[k] != recipe[k] for k in ("row_id", "source_id", "effect", "prompt")):
            raise ValueError("Row does not match its registered recipe: " + row["row_id"])
        if not isinstance(row["reason"], str):
            raise ValueError("C1-163 requires a string reason")
        if row["status"] != "READY":
            if (row["status"] not in ("ERROR", "PENDING") or not row["reason"].strip()
                    or (spec["status"] == "FINAL" and row["status"] == "PENDING")):
                raise ValueError("Unresolved row lacks a valid upstream status or reason")
            missing.append({k: row[k] for k in ("row_id","source_id","status","reason")})
            continue
        if row["reason"] or not row.get("s"):
            raise ValueError("READY row lacks the shared SonicMaster release")
        locator(row["s"])
        x, z = locator(row["x"]), locator(row["latent"])
        for item in (x, z):
            if versions.setdefault(item["ref"], item["version"]) != item["version"]:
                raise ValueError("Conflicting versions of one private mount")
        ready.append(dict(row_id=row["row_id"], source_id=row["source_id"], effect=row["effect"],
                          prompt=row["prompt"], split="EXT", x=x, z_hat=z))
    return dict(split="EXT", shard_id=spec["shard_id"], design_commit=design_commit,
                recipe_sha256=sha256(recipe_bytes).hexdigest(), release_status=spec["status"],
                input_manifest=input_manifest, input_versions=versions, rows=ready, unavailable=missing)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture", action="store_true")
    mode.add_argument("--shard-manifest", type=Path)
    p.add_argument("--input-ref")
    p.add_argument("--input-version", type=int)
    p.add_argument("--input-path")
    p.add_argument("--design-commit")
    p.add_argument("--resume-job")
    p.add_argument("--account", required=True)
    p.add_argument("--job-id", required=True)
    p.add_argument("--timeout", type=int, default=3600)
    args = p.parse_args()
    args.claim_id = "C3"
    numerical, frozen = bundle_files(JOBS / RENDER_JOB)
    if frozen["training"]["checkpoint_sha256"] != CHECKPOINT or frozen["round2_variant"] != "prompt-vocal":
        raise ValueError("Frozen H-C1 release required")
    files = {k: v for k,v in numerical.items() if k.startswith("iad/")}
    module = "src/lanes/c2/iad/ext_render.py"
    files["iad/ext_render.py"] = (ROOT / module).read_text()
    if args.fixture:
        if any((args.shard_manifest, args.input_ref, args.input_version, args.input_path, args.design_commit, args.resume_job)):
            p.error("The development fixture supplies its own inputs and interrupted row")
        spec = fixture_plan(frozen)
    else:
        if not all((args.input_ref, args.input_path, args.input_version, args.design_commit)):
            p.error("A transfer shard needs its private source locator and C1 design commit")
        raw = args.shard_manifest.read_bytes()
        source = pin(args.input_ref, args.input_version, args.input_path, sha256(raw).hexdigest())
        recipes = at(args.design_commit, "docs/v34/EXT_FOCUS_RECIPES.csv")
        spec = parse_shard(raw, args.design_commit, recipes, source)
        if not spec["rows"]:
            p.error("This release contains no READY inputs to render")
        if args.resume_job:
            if Path(args.resume_job).name != args.resume_job:
                p.error("Supply a C2 job ID for resume")
            previous = json.loads((JOBS / args.resume_job / "manifest.json").read_text())
            if previous["data_scope"] != "EXT":
                p.error("A transfer resume requires an EXT output")
            spec["resume_ref"] = previous["kernel_ref"]
            spec["input_versions"][previous["kernel_ref"]] = previous["version"]
    meta = json.loads((JOBS / RENDER_JOB / "kernel-metadata.json").read_text())
    mounts = [meta["kernel_sources"][0], frozen["training"]["kernel_ref"],
              "lquangnhtt/sc203-v25-t6-vocals-train198-r1", *spec["input_versions"]]
    workers = ["gpu_preflight.py", "k0_wheel_runtime.py", "vocal_runtime_worker.py", "ext_hc1_worker.py"]
    hashes = {k: sha256(v.encode()).hexdigest() for k,v in files.items()}
    implementation = {w: sha256((ROOT/"scripts/lanes/c2"/w).read_bytes()).hexdigest() for w in workers}
    spec.update(code_commit=subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT,text=True).strip(),
                runtime=frozen["runtime"], separator=frozen["separator"],
                system=dict(checkpoint_sha256=CHECKPOINT, w=0.5, freeze=C2_ROUND2_FREEZE,
                            numerical_code=frozen["code_commit"], modules=hashes, workers=implementation))
    entry = "main_ext_hc1"
    if spec.get("resume_ref"):
        # This hook changes only the handoff. Keep the pinned numerical identity used by earlier jobs.
        export_hook = "ext_resume_locator.py"
        spec["origin_export_sha256"] = sha256((ROOT/"scripts/lanes/c2"/export_hook).read_bytes()).hexdigest()
        workers.append(export_hook)
        entry = "main_ext_resume"
    package_job(args, spec, files, workers, entry, mounts, spec["split"], "hc1/result.json",
                ["hc1/result.json","hc1/manifest.json"], datasets=meta["dataset_sources"])


if __name__ == "__main__":
    main()
