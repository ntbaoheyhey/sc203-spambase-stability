"""Package the three H-C1 input-separator arms for development or the reserved SonicMaster VAL roster."""
import argparse
import base64
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import zlib

from package_ext_hc1 import ARM, CHECKPOINT, RENDER_JOB, at, fixture_plan, locator, pin
from package_v34 import C2_ROUND2_FREEZE, JOBS, ROOT, bundle_files, package_job

DESIGN = "e86c43c5171c26214ea84aa6e76497b2f732548b"
ROSTER = "outputs/lanes/c3/sonic_val_v35/source_history.csv"
ROW_ROSTER = "outputs/lanes/c3/sonic_val_v35/selector24.json"
ROW_ROSTER_COMMIT = "1fc77928aeee11f7ab9227d76db22e6bcad6de48"
ROW_ROSTER_SHA = "b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee"
DATASET_REVISION = "04cc0dd51ff748b41373308d9ee152796c840233"
REQUEST = "SC203-20261122-FILEONLY-R1-C2"
STAGE = "lquangnhtt/sc203-v29-train-stage-r1"
MODELS = ("htdemucs", "scnet_small", "melband_kj")
TYPES = set("xband mic bright dark airy boom clarity mud warm vocal comp punch small big mix real clip volume stereo".split())


def selector_roster(raw):
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    if len({r["source_id"] for r in rows}) != len(rows):
        raise ValueError("Repeated source in the C3 role table")
    selected = [r for r in rows if r["design_role"] == "separator_selection"]
    if (len(selected) != 24 or any(r["vocal"] != "True" or r["outside_known_lists"] != "True"
            or r["historical_groups"] or int(r["n_variants"]) != 7 for r in selected)):
        raise ValueError("Expected 24 eligible vocal sources with seven registered variants")
    return {f"{r['source_id']}_deg{n}": r["source_id"] for r in selected for n in range(1,8)}


def registered_variants(raw, role_bytes):
    if sha256(raw).hexdigest() != ROW_ROSTER_SHA:
        raise ValueError("The variant roster differs from C3-VAL24-ROSTER-R1-C2")
    spec = json.loads(raw)
    ids = selector_roster(role_bytes)
    if (spec["design_commit"] != DESIGN or spec["role"] != "separator_selection"
            or spec["revision"] != DATASET_REVISION or spec["source_history_sha256"] != sha256(role_bytes).hexdigest()
            or spec["native_frames"] != 1323000 or spec["scoring_support"] != [0,1320960]):
        raise ValueError("Wrong selector role, release or support")
    rows = {r["row_id"]: r for r in spec["rows"]}
    if len(rows) != len(spec["rows"]) or set(rows) != set(ids) or any(
            str(row["source_id"]) != ids[key] or row["inner_split"] != "val" for key,row in rows.items()):
        raise ValueError("Variant roster differs from its 24 reserved tracks")
    return rows


def selector_release(raw, roster, source):
    manifest = json.loads(raw)
    if (manifest.get("design_commit", DESIGN) != DESIGN or manifest.get("dataset_revision", DATASET_REVISION) != DATASET_REVISION
            or manifest.get("status") not in ("FINAL", "PARTIAL") or not manifest.get("rows")):
        raise ValueError("Expected a C3 selector input release under the registered design")
    rows, missing, seen = [], [], set()
    versions = {source["ref"]:source["version"]}
    for item in manifest["rows"]:
        key, sid = item["row_id"], str(item["source_id"])
        if key in seen or key not in roster or str(roster[key]["source_id"]) != sid:
            raise ValueError("Duplicate or non-selector row: " + key)
        seen.add(key)
        if item.get("split") not in (None, "val", "VAL", "VAL_SELECTOR", "separator_selection"):
            raise ValueError("Wrong split for selector input: " + key)
        if item["status"] != "READY":
            if (item["status"] not in ("PENDING","ERROR") or not (item.get("reason") or "").strip()
                    or (manifest["status"] == "FINAL" and item["status"] == "PENDING")):
                raise ValueError("Unavailable input requires its reason: " + key)
            missing.append(dict(row_id=key,source_id=sid,status=item["status"],reason=item["reason"]))
            continue
        types = item["types"]
        if (not isinstance(types,list) or not types or len(set(types)) != len(types)
                or not set(types) <= TYPES or not item["prompt"].strip()):
            raise ValueError("Expected the source's complete labels and prompt: " + key)
        if types != roster[key]["types"] or item["prompt"] != roster[key]["prompt"]:
            raise ValueError("C3 labels or prompt differ from the registered variant: " + key)
        x, latent = locator(item["x"]), locator(item["latent"])
        for obj in (x, latent):
            if versions.setdefault(obj["ref"],obj["version"]) != obj["version"]:
                raise ValueError("Conflicting versions of one mounted ref")
        rows.append(dict(row_id=key,source_id=sid,types=types,prompt=item["prompt"],
                         split="VAL_SELECTOR",x=x,z_hat=latent,clip_start=roster[key]["clip_start"],
                         clip_end=roster[key]["clip_end"],metadata_row_sha256=roster[key]["metadata_row_sha256"]))
    return dict(split="VAL_SELECTOR", rows=rows, unavailable=missing, release_status=manifest["status"],
                input_manifest=source, input_versions=versions)


def prepare(args):
    files, frozen = bundle_files(JOBS / RENDER_JOB)
    if (frozen["training"]["checkpoint_sha256"] != CHECKPOINT or frozen["round2_variant"] != "prompt-vocal"):
        raise ValueError("Wrong primary checkpoint")
    roster_bytes = at(DESIGN, ROSTER)
    row_bytes = args.roster.read_bytes() if args.roster else at(ROW_ROSTER_COMMIT, ROW_ROSTER)
    roster = registered_variants(row_bytes, roster_bytes)
    if args.fixture:
        if args.resume_job or any((args.input_ref,args.input_version,args.input_path)):
            raise ValueError("Fixture inputs and their versions are fixed")
        dev = fixture_plan(frozen)
        spec = {key:dev[key] for key in ("split","release_status","input_manifest","input_versions","unavailable")}
        spec["rows"] = [dict(row_id=r["row_id"],source_id=r["source_id"],prompt=r["prompt"],types=[r["effect"]],
                             split="DEV_FIT",x=r["x"],z_hat=r["z_hat"],hc1_reference=r["hc1_reference"])
                        for r in dev["rows"]]
    else:
        if not all((args.input_ref,args.input_version,args.input_path)):
            raise ValueError("Supply the private manifest ref, version and relative path")
        raw = args.manifest.read_bytes()
        source = pin(args.input_ref,args.input_version,args.input_path,sha256(raw).hexdigest())
        spec = selector_release(raw, roster, source)
    if not spec["rows"]:
        raise ValueError("The input release has no READY selector rows")

    packaged = {k:v for k,v in files.items() if k.startswith("iad/")}
    packaged["iad/ext_render.py"] = (ROOT/"src/lanes/c2/iad/ext_render.py").read_text()
    packaged["iad/selector.py"] = (ROOT/"src/lanes/c2/iad/selector.py").read_text()
    c4 = "src/lanes/c4/eval/"
    source_bundle = json.loads(at(DESIGN,c4+"separator_sources.json"))
    payload = zlib.decompress(base64.b64decode(source_bundle["payload"]))
    if sha256(payload).hexdigest() != source_bundle["payload_sha256"]:
        raise ValueError("C4 separator source bundle changed")
    for name, value in json.loads(payload).items():
        if sha256(value.encode()).hexdigest() != source_bundle["files_sha256"][name]:
            raise ValueError("C4 extractor module changed: " + name)
        if name != "kaggle_runtime.py":
            packaged[name] = value
    assets = json.loads(at(DESIGN,c4+"separator_pins.json"))
    weights = {r["model"]:r["sha256"] for r in assets["assets"] if r["kind"]=="checkpoint"}
    weights["htdemucs"] = assets["demucs_checkpoints"][0]["sha256"]
    if set(weights) != set(MODELS) or tuple(assets["models"]) != MODELS:
        raise ValueError("Expected the registered three input separators")
    arm_names = {"htdemucs":ARM, "scnet_small":ARM+"__INPUT_SCNET_SMALL",
                 "melband_kj":ARM+"__INPUT_MELBAND_KJ"}
    workers = ["gpu_preflight.py","k0_wheel_runtime.py","vocal_runtime_worker.py","ext_hc1_worker.py","selector_worker.py"]
    spec.update(design_commit=DESIGN,dataset_revision=DATASET_REVISION,roster_sha256=ROW_ROSTER_SHA, source_history_sha256=sha256(roster_bytes).hexdigest(),
                code_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                mode="paired_input_separator", request=REQUEST, roster_commit=ROW_ROSTER_COMMIT,
                timing_protocol="C4-v35-015", timing_protocol_sha256="f2f4a62f8fc8fca09fb293bc3823a18075161e21b1d51be2a1a2902286a932fe", runtime=frozen["runtime"], separator=frozen["separator"],
                asset_stage_sha256=assets["stage_sha256"], assets=assets["assets"], models=MODELS, arm_names=arm_names, weights=weights,
                system=dict(checkpoint_sha256=CHECKPOINT, w=0.5, freeze=C2_ROUND2_FREEZE,
                            numerical_code=frozen["code_commit"], separator_sources_sha256=source_bundle["payload_sha256"],
                            modules={k:sha256(v.encode()).hexdigest() for k,v in packaged.items()},
                            worker_sha256=sha256((ROOT/"scripts/lanes/c2/selector_worker.py").read_bytes()).hexdigest()))
    if args.resume_job:
        if Path(args.resume_job).name != args.resume_job:
            raise ValueError("Supply a C2 job ID for resume")
        prior = json.loads((JOBS/args.resume_job/"manifest.json").read_text())
        if prior.get("selector_request") != REQUEST or prior["data_scope"] != spec["split"]:
            raise ValueError("Previous job is from a different selector study")
        spec["resume_ref"] = prior["kernel_ref"]
        # A reused waveform retains its generating locator, including on a second resume.
        for ref, version in {**prior["input_versions"],prior["kernel_ref"]:prior["version"]}.items():
            if spec["input_versions"].setdefault(ref,version) != version:
                raise ValueError("Cannot mount conflicting versions for resume")
    spec["input_versions"][STAGE] = 1
    meta = json.loads((JOBS/RENDER_JOB/"kernel-metadata.json").read_text())
    mounts = [meta["kernel_sources"][0],frozen["training"]["kernel_ref"],
              "lquangnhtt/sc203-v25-t6-vocals-train198-r1",*spec["input_versions"]]
    package_job(args,spec,packaged,workers,"main_selector",mounts,spec["split"],"selector/result.json",
                ["selector/result.json","selector/manifest.json","selector/timing.csv"],datasets=meta["dataset_sources"])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture",action="store_true")
    mode.add_argument("--manifest",type=Path)
    parser.add_argument("--roster",type=Path,help="Local copy of the pinned C3 selector24.json if supplied")
    parser.add_argument("--input-ref")
    parser.add_argument("--input-version",type=int)
    parser.add_argument("--input-path")
    parser.add_argument("--resume-job")
    parser.add_argument("--account",required=True)
    parser.add_argument("--job-id",required=True)
    parser.add_argument("--timeout",type=int,default=14400)
    args=parser.parse_args()
    args.claim_id="H-C1"
    prepare(args)
