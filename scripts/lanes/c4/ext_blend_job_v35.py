"""Prepare a private CPU development control or consume one released C1-163 shard."""
import argparse
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile

from dispatch_io import read_json, write_json
from ext_blend_v35 import DESIGN, FREEZE, LEVELS, OUT, check_release, checked_locator, retained_rows
from guards import ROOT, c4_guard, check_local, job_folder
from package_c4 import build_source, unpack


BASE = Path("outputs/lanes/c4")
JOBS = BASE / "jobs"
SCRATCH = Path(".qa/c4")
RECIPES = "docs/v34/EXT_FOCUS_RECIPES.csv"
FILES = ("scripts/lanes/c4/ext_blend_v35.py", "scripts/lanes/c4/sonicmaster_cli_worker.py",
         "scripts/lanes/c4/dispatch_io.py", "src/lanes/c4/baselines/v33_transforms.py")
DEV_ROW = "1184762_deg1"
DEV_REF = "vanthinhh/sc203-c3-v33-latent-fit4-r1"
DEV_EVIDENCE = "16ff8a219dceab81e292d5895d0d52d3ca37552e"
C3_VIEWERS = {"vanthinhh", "cementtttt"}  # Mix and v29 stem scoring in C3-v35-057.


def digest(data):
    return hashlib.sha256(data).hexdigest()


def recipes(shard):
    if not re.fullmatch(r"s00[1-8]", shard):
        raise ValueError(f"Unknown C1-163 shard {shard}")
    text = subprocess.check_output(["git", "show", f"{DESIGN}:{RECIPES}"], text=True)
    rows = list(csv.DictReader(io.StringIO(text)))
    sources = sorted({r["source_id"] for r in rows})
    if len(rows) != 160 or len(sources) != 40 or len({r["row_id"] for r in rows}) != 160:
        raise ValueError("Incomplete pinned C1-163 recipe table")
    offset = 5 * (int(shard[1:]) - 1)
    selected = {r["row_id"]: {key: r[key] for key in ("row_id", "source_id", "effect", "prompt")}
                for r in rows if r["source_id"] in sources[offset:offset+5]}
    if len(selected) != 20:
        raise ValueError(f"Incomplete pinned recipes for {shard}")
    return selected


def development():
    def frozen_record(path):
        return json.loads(subprocess.check_output(["git", "show", f"{DEV_EVIDENCE}:{path}"]))

    dev = BASE / "inputs/v33"
    row = next(r for r in frozen_record(dev / "devfit_p001.json")["rows"] if r["pair_id"] == DEV_ROW)
    release = frozen_record(dev / "devfit_p001_delivery.json")["releases"]["latent"]
    if release["ref"] != DEV_REF or release["version"] != 1:
        raise ValueError("Unexpected development input source")
    recipe = dict(row_id=DEV_ROW, source_id=row["source_id"], effect="DEV_FIT", prompt=row["prompt"])
    item = dict(recipe, status="READY", reason="")
    for arm in ("X", "S"):
        pin = row["inputs"][arm]
        item[arm.lower()] = dict(ref=DEV_REF, version=1, path=pin["path"], sha256=pin["sha256"])
    coarse = frozen_record(JOBS / "c4-v33-blend_m1-p001-r1/collected/c4-v33-fit/result.json")
    coarse_row = next(r for r in coarse["rows"] if r["pair_id"] == DEV_ROW)
    mid = frozen_record(JOBS / "c4-v34-blend-mid32-r1/collected/c4-v34/result.json")
    mid_row = next(r for r in mid["rows"] if r["row_id"] == DEV_ROW)
    pcm = {}
    for level in LEVELS:
        if level % 10 == 0:
            pin = coarse_row["outputs"][f"BLEND_{level//10:02}"]
        else:
            pin = mid_row["outputs"][f"BLEND_A{level:03}"]
        pcm[str(level)] = pin["pcm_float32_sha256"]
    legacy = dict(ref=DEV_REF, version=1, path="c3-v33-latents/result.json", sha256=release["result_sha256"])
    fixture = dict(design_commit=DESIGN, shard_id="dev", status="FINAL", rows=[item])
    return dict(split="DEV_FIT", shard_id="dev", expected={DEV_ROW: recipe}, input_manifest=legacy,
                dev_release=fixture, expected_pcm=pcm, manifest_sha256=release["result_sha256"]), fixture


def prior_manifests(shard, *, require_collected=False):
    """Earlier partial releases retain their waveform locators, including after a terminal worker error."""
    manifests = []
    for folder in sorted(JOBS.glob(f"c4-v35-ext-blend-{shard}-*")):
        job_path = folder / "manifest.json"
        if job_path.is_file():
            job = read_json(job_path)
            if job["authority"]["design_commit"] != DESIGN:
                continue
            if require_collected and not job.get("end_utc") and job["status"] != "SUBMISSION_REJECTED":
                raise ValueError(f"Reconcile {folder.name} before starting another release for {shard}")
        path = folder / "collected" / OUT / "manifest.json"
        if path.is_file():
            manifest = read_json(path)
            if manifest["design_commit"] == DESIGN:
                manifests.append((folder, manifest))
    return manifests


def source_versions(locator, rows):
    """The latent belongs to C2. Mount only the manifest and the audio actually needed here."""
    locators = [locator]
    for row in rows:
        if row["status"] == "READY":
            locators.extend([row["x"], row["s"]])
    versions = {}
    for loc in locators:
        checked_locator(loc)
        if versions.setdefault(loc["ref"], loc["version"]) != loc["version"]:
            raise ValueError(f"Two versions of the same mount requested for {loc['ref']}")
    return versions


def released_json(owner, locator):
    """Fetch only the small JSON at the exact published version. Signed URLs stay in memory."""
    import requests
    from kagglesdk.kernels.types.kernels_api_service import ApiDownloadKernelOutputRequest
    from account_pool_c4 import metadata
    from kaggle_access import authenticate
    checked_locator(locator)
    c4_guard(owner)
    if Path(locator["path"]).suffix != ".json":
        raise ValueError("The release locator must identify a JSON manifest")
    api = authenticate(owner)
    if not metadata(api, "kernel", locator["ref"])["private"]:
        raise ValueError("Expected a private release")
    request = ApiDownloadKernelOutputRequest()
    request.owner_slug, request.kernel_slug = locator["ref"].split("/")
    request.version_number, request.file_path = locator["version"], locator["path"]
    payload = bytearray()
    try:
        with api.build_kaggle_client() as client:
            with client.kernels.kernels_api_client.download_kernel_output(request) as response:
                response.raise_for_status()
                for chunk in response.iter_content(65536):
                    payload.extend(chunk)
                    if len(payload) >= 5_000_000:
                        raise ValueError("Release exceeds the project's small-metadata limit")
    except requests.RequestException as exc:
        raise RuntimeError(f"Unable to read the released JSON: {type(exc).__name__}") from None
    return bytes(payload)


def prepare(owner, *, release_path=None, locator=None, attempt=1, viewer="vanthinhh"):
    check_local(ROOT)
    if attempt < 1:
        raise ValueError("Attempt must be positive")
    if locator is None:
        if release_path is not None:
            raise ValueError("An EXT release needs its original locator")
        spec, release = development()
    else:
        checked_locator(locator)
        data = Path(release_path).read_bytes() if release_path is not None else released_json(owner, locator)
        release = json.loads(data)
        shard = release["shard_id"]
        if locator.get("sha256", digest(data)) != digest(data):
            raise ValueError("Local input manifest does not match its published digest")
        spec = dict(split="EXT", shard_id=shard, expected=recipes(shard), input_manifest=locator,
                    manifest_sha256=digest(data))
    shard = spec["shard_id"]
    inputs = check_release(release, DESIGN, shard, spec["expected"], development=shard == "dev")
    name = f"c4-v35-ext-blend-{shard}"
    if shard != "dev":
        release_key = (locator["ref"], locator["version"], locator["path"], spec["manifest_sha256"])
        name += "-" + digest(json.dumps(release_key).encode())[:12]
    folder = JOBS / f"{name}-r{attempt}"
    ref = owner + "/sc203-" + folder.name
    c4_guard(owner, ref)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with (SCRATCH / f"ext-blend-{shard}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if folder.exists():
            if not (folder / "manifest.json").is_file():
                published = read_json(folder / "collected" / OUT / "manifest.json")
                summary = read_json(folder / "collected" / OUT / "result.json")
                if published["input_manifest"] != spec["input_manifest"] or summary["kernel_ref"] != ref:
                    raise ValueError(f"Archived package differs at {folder}")
                return folder
            job = read_json(folder / "manifest.json")
            if job["kernel_ref"] != ref or job["input_manifest"] != spec["input_manifest"] or job["manifest_sha256"] != spec["manifest_sha256"]:
                raise ValueError(f"Conflicting prepared release at {folder}")
            return folder
        previous = [] if shard == "dev" else [m for _, m in prior_manifests(shard, require_collected=True)]
        done = retained_rows(previous, DESIGN, shard, spec["expected"])
        versions = source_versions(spec["input_manifest"], [r for rid, r in inputs.items() if rid not in done])
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        files = {path: subprocess.check_output(["git", "show", f"{revision}:{path}"], text=True) for path in FILES}
        if any(Path(p).read_text() != s for p, s in files.items()):
            raise ValueError("Commit the worker source before packaging this version")
        checkpoint = dict(design_commit=DESIGN, shard_id=shard, freeze_commit=FREEZE,
                          source_inputs={rid: pair for rid, (pair, _) in done.items()},
                          rows=[row for _, grid in done.values() for row in grid])
        spec.update(design_commit=DESIGN, freeze_commit=FREEZE, kernel_ref=ref, previous=[checkpoint] if done else [],
                    source_hashes={p: digest(s.encode()) for p, s in files.items()})
        script = build_source(files, spec, "ext_blend_v35")
        meta = dict(id=ref, title=ref.split("/")[1], code_file="run.py", language="python", kernel_type="script",
                    is_private=True, enable_gpu=False, enable_internet=False, kernel_sources=sorted(versions), dataset_sources=[])
        authority = dict(phase="v35-ext-blend", arm="BLEND16", split=spec["split"], design_commit=DESIGN, freeze_commit=FREEZE)
        job = dict(account=owner, kernel_ref=ref, status="PREPARED", study="C4", authority=authority,
                   code_commit=revision, script_sha256=digest(script.encode()), timeout_s=3600,
                   result_path=OUT+"/result.json", collect_roots=[OUT], collect_paths=[OUT+"/result.json", OUT+"/manifest.json"],
                   input_manifest=spec["input_manifest"], manifest_sha256=spec["manifest_sha256"], source_versions=versions,
                   start_utc=None, end_utc=None, shard_id=shard, claim_id="H-B", attempt=attempt, output_viewer=viewer,
                   created_utc=datetime.now(timezone.utc).isoformat(), new_test_compute=False)
        staging = Path(tempfile.mkdtemp(dir=SCRATCH, prefix=name+"-"))
        (staging / "run.py").write_text(script)
        write_json(staging / "kernel-metadata.json", meta)
        write_json(staging / "manifest.json", job)
        staging.rename(folder)
    return folder


def validate_job(folder, job, meta):
    spec = unpack(folder / "run.py")["spec"]
    if (job["authority"] != dict(phase="v35-ext-blend", arm="BLEND16", split=spec["split"],
                                 design_commit=DESIGN, freeze_commit=FREEZE)
            or spec["split"] not in ("EXT","DEV_FIT") or spec["design_commit"] != DESIGN
            or spec["freeze_commit"] != FREEZE or spec["kernel_ref"] != job["kernel_ref"]
            or spec["input_manifest"] != job["input_manifest"] or spec["manifest_sha256"] != job["manifest_sha256"]
            or not meta["is_private"] or meta["id"] != job["kernel_ref"] or meta["enable_gpu"]
            or meta["enable_internet"] or meta["dataset_sources"] or sorted(job["source_versions"]) != sorted(meta["kernel_sources"])):
        raise ValueError("Expected the frozen private C1-163 CPU blend package")
    if spec["split"] == "EXT" and spec["expected"] != recipes(spec["shard_id"]):
        raise ValueError("EXT membership differs from the frozen recipe table")
    if spec["split"] == "DEV_FIT" and spec["expected_pcm"] != development()[0]["expected_pcm"]:
        raise ValueError("Development control differs from the baseline evidence")


def verify_mounts(api, versions):
    from account_pool_c4 import metadata
    for ref, version in versions.items():
        info = metadata(api, "kernel", ref)
        if not info["private"] or info["version"] != version:
            raise ValueError(f"Expected private {ref} v{version}; reconcile the released mount")


def coverage():
    shards = []
    sources = set()
    totals = dict(new_waveforms=0, new_waveform_bytes=0, worker_s=0.0, cpu_s=0.0, gpu_h=0.0)
    for n in range(1, 9):
        shard = f"s{n:03}"
        expected = recipes(shard)
        collected = prior_manifests(shard)
        done = retained_rows([m for _, m in collected], DESIGN, shard, expected)
        sources.update(expected[rid]["source_id"] for rid in done)
        locators = []
        for folder, manifest in collected:
            ref = manifest.get("kernel_ref")
            result_path = folder / "collected" / OUT / "result.json"
            measured = read_json(result_path) if result_path.is_file() else None
            if not ref:
                ref = measured["kernel_ref"]
            cost = None
            if measured is not None:
                cost = dict(new_waveforms=measured["new_waveforms"], new_waveform_bytes=measured["new_waveform_bytes"],
                            worker_s=measured["wall_s"], cpu_s=measured["cpu_s"], gpu_h=measured["gpu_h"])
                for key in cost:
                    totals[key] += cost[key]
            manifest_file = result_path.with_name("manifest.json")
            locators.append(dict(ref=ref, version=1, path=OUT+"/manifest.json", sha256=digest(manifest_file.read_bytes()),
                                 status=manifest["status"], measured_cost=cost))
        shards.append(dict(shard_id=shard, expected_keys=320, ready_keys=16*len(done),
                           missing_row_ids=sorted(expected.keys()-done.keys()), manifests=locators))
    ready = sum(s["ready_keys"] for s in shards)
    n_rows = ready // len(LEVELS)
    return dict(design_commit=DESIGN, freeze_commit=FREEZE, expected_keys=2560, ready_keys=ready,
                ready_rows=n_rows, ready_sources=len(sources), ready_aliases=2*n_rows, interior_waveforms=14*n_rows,
                scoring_support=[0, 1320960], grid=[level/100 for level in LEVELS],
                summed_reported_cost=totals, shards=shards)


def save_coverage():
    with (SCRATCH / "ext-blend-coverage.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        index = coverage()
        write_json(BASE / "requests/v35_ext_blend.json", index)
    return index


def deliver(folder, job):
    """Record once and give C3 a locator for any collected production manifest."""
    from notify_lane import append
    from record_run import record
    folder = job_folder(ROOT, folder)
    if job["status"] != "COMPLETE":
        return False
    if job["version"] != 1:
        raise ValueError("This producer uses a fresh private ref for each attempt")
    result_path = folder / "collected" / OUT / "result.json"
    manifest_path = result_path.with_name("manifest.json")
    result, manifest = read_json(result_path), read_json(manifest_path)
    split, shard = job["authority"]["split"], job["shard_id"]
    expected = development()[0]["expected"] if split == "DEV_FIT" else recipes(shard)
    if (result["status"] != "COMPLETE_C4_BLEND_GRID" or not result["all_pass"]
            or result["kernel_ref"] != job["kernel_ref"] or result["shard_id"] != shard
            or result["design_commit"] != DESIGN or result["split"] != split or manifest["split"] != split
            or manifest["input_manifest"] != job["input_manifest"] or manifest["scoring_support"] != [0, 1320960]):
        raise ValueError("Collected render differs from its job or source manifest")
    grids = retained_rows([manifest], DESIGN, shard, expected)
    keys = {(r["row_id"], r["alpha"]) for r in manifest["rows"]}
    if (keys != {(rid, a/100) for rid in expected for a in LEVELS} or len(keys) != len(manifest["rows"])
            or result["n_ready_keys"] != len(grids)*16 or result["n_expected_keys"] != len(keys)
            or result["n_aliases"] != 2*len(grids) or result["new_waveforms"] != 14*result["n_new_rows"]):
        raise ValueError("Inconsistent row/alpha coverage")
    for row in manifest["rows"]:
        if row["status"] != "READY" and (
                row["status"] not in ("PENDING", "ERROR") or row["audio"] is not None or not row["reason"]):
            raise ValueError("Missing output without a reason")
    detail = (f"{result['n_ready_keys']}/{len(keys)} khóa READY, {result['n_aliases']} alias, "
              f"{result['new_waveforms']} WAV mới, {result['new_waveform_bytes']} byte, "
              f"{result['wall_s']:.3f} giây worker.")
    if split == "DEV_FIT":
        if result["dev_check"]["pcm_matches"] != 16 or result["dev_check"]["resume_new_bytes"] != 0:
            raise ValueError("Development control did not reproduce the grid and resume")
        detail += " Cả 16 hash PCM trên đoạn chấm khớp lưới cũ. Resume ghi thêm 0 byte."
    record(folder, "Đối chứng BLEND của SC203-20261122-C4", "C1-163, BLEND 16 mức, 14 FLOAT và hai alias",
           split, detail, claim_id="H-B", n_sources=result["n_sources"], gpu_hours=0, gpu_hours_basis="CPU")
    if split == "EXT":
        from account_pool_c4 import grant_inputs
        ref = job["kernel_ref"]
        output_refs = {r["audio"]["ref"] for r in manifest["rows"] if r["status"] == "READY" and r["alias_of"] is None}
        grant_inputs(C3_VIEWERS | {job["output_viewer"]}, kernels=sorted(output_refs | {ref}), output_release=True)
        pin = digest(manifest_path.read_bytes())
        reason_counts = {status: sum(r["status"] == status for r in manifest["rows"]) for status in ("PENDING", "ERROR")}
        append("C3", "C4-EXT-"+folder.name.removeprefix("c4-v35-ext-blend-"), "REQUEST",
               f"SC203-20261122-C4. BLEND {shard} {manifest['status']} theo C1-163 {DESIGN}. "
               f"Manifest private {ref} v1, path {OUT}/manifest.json, SHA256 {pin}. {detail} "
               f"PENDING {reason_counts['PENDING']}, ERROR {reason_counts['ERROR']}. "
               "Xin chấm các khóa READY trên cùng prefix [0,1320960) theo C1-163. "
               "Trường audio chứa ref/version/path của WAV hoặc locator gốc S/X ở hai đầu.")
        save_coverage()
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    dev = actions.add_parser("prepare-dev")
    dev.add_argument("owner")
    ext = actions.add_parser("prepare")
    ext.add_argument("owner")
    ext.add_argument("release", type=Path, nargs="?", help="Optional local copy of the C3 release JSON")
    ext.add_argument("--ref", required=True)
    ext.add_argument("--version", required=True, type=int)
    ext.add_argument("--path", required=True)
    ext.add_argument("--viewer", default="vanthinhh", help="C3 scoring account in the current lease")
    for sub in (dev, ext):
        sub.add_argument("--attempt", type=int, default=1)
    send = actions.add_parser("submit")
    send.add_argument("folder", type=Path)
    give = actions.add_parser("deliver")
    give.add_argument("folder", type=Path)
    coverage_cmd = actions.add_parser("coverage")
    coverage_cmd.add_argument("--save", action="store_true", help="Update the C4 shard index")
    args = parser.parse_args()
    check_local(ROOT)
    if args.action == "prepare-dev":
        print(prepare(args.owner, attempt=args.attempt))
    elif args.action == "prepare":
        loc = dict(ref=args.ref, version=args.version, path=args.path)
        print(prepare(args.owner, release_path=args.release, locator=loc, attempt=args.attempt, viewer=args.viewer))
    elif args.action == "submit":
        from launch_devfit_v34 import submit
        folder = job_folder(ROOT, args.folder)
        if not (folder / "manifest.json").exists() and (folder / "collected" / OUT / "result.json").is_file():
            print("Already collected", read_json(folder / "collected" / OUT / "result.json")["kernel_ref"])
        else:
            submit(folder)
    elif args.action == "deliver":
        folder = job_folder(ROOT, args.folder)
        print(deliver(folder, read_json(folder / "manifest.json")))
    else:
        print(json.dumps(save_coverage() if args.save else coverage(), indent=2))
