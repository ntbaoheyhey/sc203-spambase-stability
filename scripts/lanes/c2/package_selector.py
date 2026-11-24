"""Package the reserved paired selector or the separate frozen primary-only VAL evaluation."""
import argparse
import base64
import csv
from hashlib import sha256
import io
import json
from math import isclose, isfinite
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
EVAL_COMMIT = "3696f8f3b91fa6f845835fa2fc24acfa289d9786"
EVAL_FILE = "docs/v35/sonic_val/evaluation.jsonl"
EVAL_SHA = "62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37"
NATIVE_REF = "cementtttt/sc203-c3-v34-val-selector-stage24-r1"
NATIVE_SHA = "8320b6649132dd885a912b38e0f08c053f010ed45975a4fd4ef94f93496af662"
NATIVE_COMMIT = "cf3bdaa3af1fe3a742aa8d8eb45ce6cd9516f4cd"
NATIVE_PATH = "outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-stage24-r1/manifest.json"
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


def evaluation_variants(raw, selected):
    if sha256(raw).hexdigest() != EVAL_SHA:
        raise ValueError("Expected the C1-171 evaluation roster")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    group = {r["row_id"]:r for r in rows}
    tracks = {str(r["source_id"]) for r in rows}
    selector_tracks = {str(r["source_id"]) for r in selected.values()}
    if (len(group) != len(rows) or len(tracks) != 307 or tracks & selector_tracks
            or set(group) != {f"{sid}_deg{i}" for sid in tracks for i in range(1,8)}
            or any(r["design_role"] != "held_out_for_design" or r["inner_split"] != "val" for r in rows)):
        raise ValueError("Held-out evaluation and selection must be disjoint complete track roles")
    return group


def primary_targets(roster, source_ids=()):
    targets = {k:r for k,r in roster.items() if r["focus_union"]}
    tracks = {r["source_id"] for r in targets.values()}
    if len(targets) != 1580 or len(tracks) != 279:
        raise ValueError("Expected the registered C1-171 method panel")
    if source_ids:
        subset = set(source_ids)
        if len(subset) != len(source_ids) or not subset <= tracks:
            raise ValueError("A primary batch must use distinct registered FOCUS/vocal sources")
        targets = {k:r for k,r in targets.items() if r["source_id"] in subset}
    return targets


def original_selector_x(raw, roster):
    if sha256(raw).hexdigest() != NATIVE_SHA:
        raise ValueError("Expected the final released C3-VAL24-NATIVE-R1-C2 native manifest")
    d = json.loads(raw)
    if (d["design_commit"] != DESIGN or d["roster_sha256"] != ROW_ROSTER_SHA or d["role"] != "separator_selection"
            or d["revision"] != DATASET_REVISION or (d["ref"],d["version"],d["status"]) != (NATIVE_REF,1,"FINAL")):
        raise ValueError("Source-native release identity differs")
    native = {}
    for row in d["rows"]:
        key = row["row_id"]
        if key in native or key not in roster or str(row["source_id"]) != str(roster[key]["source_id"]) or row["status"] != "READY":
            raise ValueError("Source-native row does not match the selector roster: "+key)
        native[key] = locator(row["x"])
    if native.keys() != roster.keys():
        raise ValueError("Missing source-native selector rows")
    return native


def selector_release(raw, roster, source, *, primary=False, native=None, target_keys=None):
    manifest = json.loads(raw)
    if primary and target_keys is None:
        target_keys = primary_targets(roster).keys()
    role = "held_out_for_design" if primary else "separator_selection"
    split = "VAL_PRIMARY" if primary else "VAL_SELECTOR"
    allowed_designs = (DESIGN,EVAL_COMMIT) if primary else (DESIGN,)
    if (manifest.get("design_commit") not in allowed_designs or manifest.get("role") != role
            or manifest.get("status") not in ("FINAL","PARTIAL") or not manifest.get("rows")):
        raise ValueError("C3 PR5 header differs from the authorized VAL role")
    revision = manifest.get("revision",manifest.get("dataset_revision"))
    roster_pin = manifest.get("roster_sha256")
    expected_pin = EVAL_SHA if primary else ROW_ROSTER_SHA
    if ((revision is not None and revision != DATASET_REVISION)
            or (roster_pin is not None and roster_pin != expected_pin)
            or (roster_pin is None and (not primary or revision is None))):
        raise ValueError("Different VAL revision or roster")
    expected_header = dict(ref=source["ref"], version=source["version"], native_frames=1323000,
                           scoring_support=[0,1320960], sample_rate=44100, channels=2,
                           n_requested=len(manifest["rows"]))
    for field, expected in expected_header.items():
        if (not primary or field in manifest) and manifest.get(field) != expected:
            raise ValueError("C3 PR5 release differs in " + field)
    rows, missing, seen = [], [], set()
    versions = {source["ref"]:source["version"]}
    for item in manifest["rows"]:
        key, sid = item["row_id"], str(item["source_id"])
        if key in seen or key not in roster or str(roster[key]["source_id"]) != sid:
            raise ValueError("Duplicate or non-selector row: " + key)
        seen.add(key)
        if target_keys is not None and key not in target_keys:
            continue
        if item.get("split") not in (None, "val", "VAL", split, role):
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
        if item.get("reason","") != "":
            raise ValueError("READY row has an upstream failure reason: " + key)
        if not primary:
            for obj, name in ((x,"X.flac"),(latent,"latents.npz")):
                if (obj["path"] != f"selector_pr5/items/{key}/{name}" or not obj.get("sha256")
                        or obj["ref"] != item.get("timing_ref") or x["version"] != latent["version"]):
                    raise ValueError("Selector locator belongs to another row or producing ref: " + key)
        if native is not None and x["sha256"] != native[key]["sha256"]:
            raise ValueError("PR5 X differs from the registered native FLAC: " + key)
        time_keys=("input_io_s","pr5_inference_s","output_io_s","row_wall_s")
        values=[item.get(k) for k in time_keys]
        timing={"ref":item.get("timing_ref",latent["ref"]),"version":latent["version"]}
        if all(isinstance(v,(int,float)) and isfinite(v) and v>=0 for v in values) and isclose(
                sum(values[:3]),values[3],abs_tol=1e-6):
            timing.update(zip(time_keys,values))
        else:
            timing["reason"]="C3 row timing is missing or has incompatible stage boundaries"
        for obj in (x, latent):
            if versions.setdefault(obj["ref"],obj["version"]) != obj["version"]:
                raise ValueError("Conflicting versions of one mounted ref")
        rows.append(dict(row_id=key,source_id=sid,types=types,prompt=item["prompt"],
                         split=split,x=x,z_hat=latent,pr5_timing=timing,native_x=native[key] if native is not None else x,clip_start=roster[key]["clip_start"],
                         clip_end=roster[key]["clip_end"],metadata_row_sha256=roster[key]["metadata_row_sha256"]))
    if (not primary or "n_ready" in manifest) and manifest.get("n_ready") != sum(r["status"]=="READY" for r in manifest["rows"]):
        raise ValueError("C3 selector coverage differs from its READY keys")
    upstream = {k:manifest.get(k) for k in ("ref","version","recipe","n_requested","n_ready","n_reused",
                                               "n_new","hardware","setup_s","model_load_s","pr5_worker_wall_s")}
    return dict(split=split, rows=rows, unavailable=missing, release_status=manifest["status"],
                input_manifest=source, input_versions=versions, pr5_stage=upstream)


def validate_timing_release(spec, digest, image):
    source = spec["input_manifest"]
    stage = spec.get("pr5_stage") or {}
    hardware = stage.get("hardware") or {}
    devices = hardware.get("allocated_devices") or []
    if (source["sha256"] != digest or spec["split"] != "VAL_SELECTOR"
            or spec["release_status"] != "FINAL" or len(spec["rows"]) != 168 or spec["unavailable"]
            or (stage.get("ref"), stage.get("version")) != (source["ref"], source["version"])):
        raise ValueError("Timing requires the issued FINAL PR5 manifest for the 168 selector keys")
    settings = dict(image=image, timing_protocol="C4-v35-015", active_device="cuda:0",
                    batch_rows=1, precision="FP32", tf32=True, amp=False, warm_up_rows=0)
    if (len(devices) != 2 or any(name.split()[-1] != "T4" for name in devices)
            or hardware.get("matches_registered_hardware") is not True
            or any(hardware.get(k) != v for k,v in settings.items())
            or not hardware.get("torch_version") or not hardware.get("cuda_version")):
        raise ValueError("PR5 did not measure the registered two-T4 configuration and runtime")
    if any(row["pr5_timing"].get("row_wall_s") is None for row in spec["rows"]):
        raise ValueError("The issued PR5 timing manifest is missing a measured row")


def prepare(args):
    from job_c2 import IMAGE
    files, frozen = bundle_files(JOBS / RENDER_JOB)
    if (frozen["training"]["checkpoint_sha256"] != CHECKPOINT or frozen["round2_variant"] != "prompt-vocal"):
        raise ValueError("Wrong primary checkpoint")
    roster_bytes = at(DESIGN, ROSTER)
    row_bytes = args.roster.read_bytes() if args.roster else at(ROW_ROSTER_COMMIT, ROW_ROSTER)
    roster = registered_variants(row_bytes, roster_bytes)
    primary = bool(args.evaluation_manifest)
    timing_digest = getattr(args, "timing_manifest_sha256", None)
    if timing_digest and not args.manifest:
        raise ValueError("Supply a released selector PR5 manifest for the separate timing run")
    models = ("htdemucs",) if primary else MODELS
    if primary:
        roster = evaluation_variants(at(EVAL_COMMIT,EVAL_FILE),roster)
        target = primary_targets(roster, getattr(args,"source",None))
    else:
        if getattr(args,"source",None):
            raise ValueError("--source is for complete-track batches on C1-171 only")
        target = roster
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
        raw = (args.evaluation_manifest or args.manifest).read_bytes()
        source = pin(args.input_ref,args.input_version,args.input_path,sha256(raw).hexdigest())
        native = None
        if not primary:
            raw_native = args.native_manifest.read_bytes() if args.native_manifest else at(NATIVE_COMMIT,NATIVE_PATH)
            native = original_selector_x(raw_native,roster)
        spec = selector_release(raw,roster,source,primary=primary,native=native,target_keys=target.keys() if primary else None)
        if native:
            spec["native_manifest"] = pin(NATIVE_REF,1,"selector_stage/manifest.json",NATIVE_SHA)
            spec["native_stage_wall_s"] = json.loads(raw_native)["wall_s"]
    if not spec["rows"]:
        raise ValueError("The input release has no READY selector rows")
    if spec["split"] == "VAL_SELECTOR":
        spec["selector_purpose"] = "timing_only" if timing_digest else "quality"
        if timing_digest:
            validate_timing_release(spec, timing_digest, IMAGE)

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
        if not primary and name != "kaggle_runtime.py":
            packaged[name] = value
    assets = json.loads(at(DESIGN,c4+"separator_pins.json"))
    weights = {r["model"]:r["sha256"] for r in assets["assets"] if r["kind"]=="checkpoint"}
    weights["htdemucs"] = assets["demucs_checkpoints"][0]["sha256"]
    if set(weights) != set(MODELS) or tuple(assets["models"]) != MODELS:
        raise ValueError("Expected the registered three input separators")
    weights = {m:weights[m] for m in models}
    arm_names = {"htdemucs":ARM, "scnet_small":ARM+"__INPUT_SCNET_SMALL",
                 "melband_kj":ARM+"__INPUT_MELBAND_KJ"}
    arm_names={m:arm_names[m] for m in models}
    workers = ["gpu_preflight.py","k0_wheel_runtime.py","vocal_runtime_worker.py","ext_hc1_worker.py","selector_worker.py"]
    spec.update(design_commit=DESIGN,dataset_revision=DATASET_REVISION,roster_sha256=EVAL_SHA if primary else ROW_ROSTER_SHA, source_history_sha256=sha256(roster_bytes).hexdigest(),
                code_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                mode="frozen_primary_evaluation" if primary else "paired_input_separator",
                output_name="hc1_val" if primary else "selector", registered_keys=len(target)*len(models) if not args.fixture else len(spec["rows"])*3,
                population_keys=1580 if primary else (504 if not args.fixture else len(spec["rows"])*3),
                request=REQUEST, roster_commit=EVAL_COMMIT if primary else ROW_ROSTER_COMMIT, image=IMAGE,
                selection_release="C1-171" if primary else "C1-170",pipeline_sha256="a25ea338d54805197e2f9c19f12700b74ce0944c6d890853a79ef8e0ebb3cc2e",
                timing_protocol="C4-v35-015", timing_protocol_sha256="f2f4a62f8fc8fca09fb293bc3823a18075161e21b1d51be2a1a2902286a932fe", runtime=frozen["runtime"], separator=frozen["separator"],
                asset_stage_sha256=assets["stage_sha256"], assets=[] if primary else assets["assets"], models=models, arm_names=arm_names, weights=weights,
                system=dict(checkpoint_sha256=CHECKPOINT, w=0.5, freeze=C2_ROUND2_FREEZE,
                            numerical_code=frozen["code_commit"], separator_sources_sha256=source_bundle["payload_sha256"],
                            modules={k:sha256(v.encode()).hexdigest() for k,v in packaged.items()},
                            worker_sha256=sha256((ROOT/"scripts/lanes/c2/selector_worker.py").read_bytes()).hexdigest()))
    if args.resume_job:
        if Path(args.resume_job).name != args.resume_job:
            raise ValueError("Supply a C2 job ID for resume")
        prior = json.loads((JOBS/args.resume_job/"manifest.json").read_text())
        request_matches = (prior.get("primary_request") == "C1-171" if primary else
                           prior.get("selector_request") == REQUEST)
        if not request_matches or prior["data_scope"] != spec["split"]:
            raise ValueError("Previous job is from a different selector study")
        if spec["split"] == "VAL_SELECTOR" and (
                prior.get("selector_purpose", "quality") != spec["selector_purpose"]
                or (timing_digest and prior.get("input_manifest") != spec["input_manifest"])):
            raise ValueError("Timing reuse requires a timing attempt bound to the same PR5 manifest")
        spec["resume_ref"] = prior["kernel_ref"]
        # A reused waveform retains its generating locator, including on a second resume.
        for ref, version in {**prior["input_versions"],prior["kernel_ref"]:prior["version"]}.items():
            if spec["input_versions"].setdefault(ref,version) != version:
                raise ValueError("Cannot mount conflicting versions for resume")
    if not primary:
        spec["input_versions"][STAGE] = 1
    meta = json.loads((JOBS/RENDER_JOB/"kernel-metadata.json").read_text())
    mounts = [meta["kernel_sources"][0],frozen["training"]["kernel_ref"],
              "lquangnhtt/sc203-v25-t6-vocals-train198-r1",*spec["input_versions"]]
    folder = spec["output_name"]
    result = folder+"/result.json"
    collect = [result,folder+"/manifest.json",folder+"/timing.csv"]
    if spec.get("selector_purpose"):
        collect.append(folder+"/preflight.json")
    package_job(args,spec,packaged,workers,"main_val_primary" if primary else "main_selector",mounts,spec["split"],result,
                collect,datasets=meta["dataset_sources"])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture",action="store_true")
    mode.add_argument("--manifest",type=Path,help="C1-170 selector PR5 release")
    mode.add_argument("--evaluation-manifest",type=Path,help="C1-171 held-out PR5 release, original H-C1 only")
    parser.add_argument("--source",action="append",help="Optional whole-track batch within the C1-171 FOCUS/vocal panel")
    parser.add_argument("--native-manifest",type=Path,help="Pinned C3 native selector manifest")
    parser.add_argument("--roster",type=Path,help="Local copy of the pinned C3 selector24.json if supplied")
    parser.add_argument("--input-ref")
    parser.add_argument("--input-version",type=int)
    parser.add_argument("--input-path")
    parser.add_argument("--timing-manifest-sha256", help="Use the released two-T4 PR5 manifest with this SHA-256 for a timing-only replicate")
    parser.add_argument("--resume-job")
    parser.add_argument("--account",required=True)
    parser.add_argument("--job-id",required=True)
    parser.add_argument("--timeout",type=int,default=14400)
    args=parser.parse_args()
    args.claim_id="H-C1"
    prepare(args)
