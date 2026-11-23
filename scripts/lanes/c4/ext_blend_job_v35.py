"""Prepare a private CPU development control or consume one released C1-163 shard."""
import argparse
from contextlib import contextmanager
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
from ext_blend_v35 import (DESIGN, FREEZE, LEVELS, OUT, VAL_DESIGN, VAL_OUT, VAL_ROSTER_SHA, check_release,
                           checked_locator, retained_rows, same_file, val_release)
from guards import ROOT, c4_guard, check_local, job_folder
from package_c4 import build_source, unpack
from sonic_val_roster_v35 import (ANALYSIS_PATH, ANALYSIS_PIN, ANALYSIS_SHA, analysis_grid,
                                  analysis_primary_rows, annotate_val_coverage, registered_batches)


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
    created = {}
    is_val = shard.startswith("v")
    design, out = (VAL_DESIGN, VAL_OUT) if is_val else (DESIGN, OUT)
    family = "val" if is_val else "ext"
    for folder in sorted(JOBS.glob(f"c4-v35-{family}-blend-{shard}-*")):
        job_path = folder / "manifest.json"
        job = {}
        if job_path.is_file():
            job = read_json(job_path)
            if job["authority"]["design_commit"] != design:
                continue
            if require_collected and not job.get("end_utc") and job["status"] != "SUBMISSION_REJECTED":
                raise ValueError(f"Reconcile {folder.name} before starting another release for {shard}")
        path = folder / "collected" / out / "manifest.json"
        if path.is_file():
            manifest = read_json(path)
            if manifest["design_commit"] == design:
                manifests.append((folder, manifest))
                if job.get("created_utc"):
                    created[folder] = datetime.fromisoformat(job["created_utc"]).timestamp()
    if len(manifests) < 2:
        return manifests
    if len(created) == len(manifests):
        return sorted(manifests, key=lambda item: created[item[0]])

    # Collected JSONs survive a checkout. The run ledger keeps publication order
    # across checkouts and later updates to a run's metrics keep its original row.
    ledger = JOBS.parent / "RUNS.csv"
    published = {}
    if ledger.is_file():
        with ledger.open(newline="") as stream:
            fcntl.flock(stream, fcntl.LOCK_SH)
            published = {row["id"]: i for i, row in enumerate(csv.DictReader(stream))}
    if all(folder.name in published for folder, _ in manifests):
        return sorted(manifests, key=lambda item: published[item[0].name])

    def publication_position(folder):
        if folder.name in published:
            return published[folder.name], 0
        # A failure may have no ledger row, even when a later retry of the
        # very same input is already archived. Keep it on its side of that retry.
        stem, _, number = folder.name.rpartition("-r")
        if number.isdecimal():
            attempt = int(number)
            prefix = stem + "-r"
            siblings = [(int(name[len(prefix):]), position) for name, position in published.items()
                        if name.startswith(prefix) and name[len(prefix):].isdecimal()]
            if siblings:
                nearest, position = min(siblings, key=lambda item: abs(item[0] - attempt))
                return position, attempt - nearest
        # A locally issued checkpoint of a new input extends the archived history.
        return (len(published) if folder in created else -1), 0

    # Every continuation inherits all complete grids, including failed workers' grids.
    def progress(item):
        folder, manifest = item
        return (len(manifest["source_inputs"]), publication_position(folder), created.get(folder, 0),
                manifest["status"] == "FINAL", folder.name)

    return sorted(manifests, key=progress)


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


def handoff_id(folder):
    family = "val" if folder.name.startswith("c4-v35-val-blend-") else "ext"
    return f"C4-{family.upper()}-" + folder.name.removeprefix(f"c4-v35-{family}-blend-")


def delivered_grid(folder, manifest, result, sent_ids=()):
    if not result or result.get("status") != "COMPLETE_C4_BLEND_GRID" or result.get("all_pass") is not True:
        return False
    ref = result.get("kernel_ref", "")
    if ref.partition("/")[2] != "sc203-" + folder.name or manifest.get("kernel_ref") not in (None, ref):
        return False
    job = folder / "manifest.json"
    if not job.is_file():
        return True  # Archived releases keep the collected result and grid in Git.
    if handoff_id(folder) in sent_ids:
        return True  # The collector appends the pointer before it closes the local job.
    state = read_json(job)
    return state["status"] == "COMPLETE" and bool(state.get("end_utc"))


def covers_release(manifest, inputs, done, status):
    if (manifest["source_inputs"].keys() != done.keys()
            or (status == "FINAL" and manifest["status"] != "FINAL")):
        return False
    states = {r["row_id"]: (r["status"], r["reason"]) for r in manifest["rows"] if r["alpha"] == 0}
    return all(states.get(rid) == (r["status"], r["reason"]) for rid, r in inputs.items())


@contextmanager
def versioned_output(api, ref, version, path):
    from kagglesdk.kernels.types.kernels_api_service import ApiDownloadKernelOutputRequest
    request = ApiDownloadKernelOutputRequest()
    request.owner_slug, request.kernel_slug = ref.split("/")
    request.version_number, request.file_path = version, path
    with api.build_kaggle_client() as client:
        with client.kernels.kernels_api_client.download_kernel_output(request) as response:
            yield response


def released_json(owner, locator):
    """Fetch only the small JSON at the exact published version. Signed URLs stay in memory."""
    import requests
    from account_pool_c4 import metadata
    from kaggle_access import authenticate
    checked_locator(locator)
    c4_guard(owner)
    if Path(locator["path"]).suffix != ".json":
        raise ValueError("The release locator must identify a JSON manifest")
    api = authenticate(owner)
    if not metadata(api, "kernel", locator["ref"])["private"]:
        raise ValueError("Expected a private release")
    payload = bytearray()
    try:
        with versioned_output(api, locator["ref"], locator["version"], locator["path"]) as response:
            response.raise_for_status()
            for chunk in response.iter_content(65536):
                payload.extend(chunk)
                if len(payload) >= 5_000_000:
                    raise ValueError("Release exceeds the project's small-metadata limit")
    except requests.RequestException as exc:
        raise RuntimeError(f"Unable to read the released JSON: {type(exc).__name__}") from None
    return bytes(payload)


def prepare(owner, *, release_path=None, locator=None, attempt=1, viewer="vanthinhh", val_shard=None):
    check_local(ROOT)
    design, out = (VAL_DESIGN, VAL_OUT) if val_shard else (DESIGN, OUT)
    lease = c4_guard(owner)
    if attempt < 1:
        raise ValueError("Attempt must be positive")
    if locator is None:
        if release_path is not None or val_shard:
            raise ValueError("A production release needs its original locator")
        spec, release = development()
    else:
        checked_locator(locator)
        if locator["ref"].split("/")[0] not in lease["leases"]["C3"]:
            raise ValueError("Expected the private release issued by C3")
        data = Path(release_path).read_bytes() if release_path is not None else released_json(owner, locator)
        release = json.loads(data)
        if val_shard:
            expected = registered_batches()[val_shard]
            release = val_release(release, val_shard, expected)
        else:
            expected = recipes(release["shard_id"])
        if locator.get("sha256", digest(data)) != digest(data):
            raise ValueError("Local input manifest does not match its published digest")
        spec = dict(split="SONIC_VAL" if val_shard else "EXT", shard_id=release["shard_id"], expected=expected, input_manifest=locator,
                    manifest_sha256=digest(data))
    shard = spec["shard_id"]
    inputs = check_release(release, design, shard, spec["expected"], require_latent=spec["split"] == "EXT")
    family = "val" if val_shard else "ext"
    name = f"c4-v35-{family}-blend-{shard}"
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
                published = read_json(folder / "collected" / out / "manifest.json")
                summary = read_json(folder / "collected" / out / "result.json")
                if published["input_manifest"] != spec["input_manifest"] or summary["kernel_ref"] != ref:
                    raise ValueError(f"Archived package differs at {folder}")
                return folder
            job = read_json(folder / "manifest.json")
            if job["kernel_ref"] != ref or job["input_manifest"] != spec["input_manifest"] or job["manifest_sha256"] != spec["manifest_sha256"]:
                raise ValueError(f"Conflicting prepared release at {folder}")
            return folder
        collected = [] if shard == "dev" else prior_manifests(shard, require_collected=True)
        previous = [m for _, m in collected]
        done = retained_rows(previous, design, shard, spec["expected"])
        for rid in inputs.keys() & done.keys():
            if inputs[rid]["status"] != "READY" or any(
                    not same_file(inputs[rid][arm], done[rid][0][arm]) for arm in ("x", "s")):
                raise ValueError(f"C3 changed a previously rendered pair for {rid}")
        if collected:
            prior_folder, old = collected[-1]
            result_path = prior_folder / "collected" / out / "result.json"
            result = read_json(result_path) if result_path.is_file() else None
            if delivered_grid(prior_folder, old, result) and covers_release(old, inputs, done, release["status"]):
                return prior_folder
        versions = source_versions(spec["input_manifest"], [r for rid, r in inputs.items() if rid not in done])
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        files = {path: subprocess.check_output(["git", "show", f"{revision}:{path}"], text=True) for path in FILES}
        if any(Path(p).read_text() != s for p, s in files.items()):
            raise ValueError("Commit the worker source before packaging this version")
        checkpoint = dict(design_commit=design, shard_id=shard, freeze_commit=FREEZE,
                          issues={rid: issue for m in previous for rid, issue in m.get("issues", {}).items()},
                          source_inputs={rid: pair for rid, (pair, _) in done.items()},
                          rows=[row for _, grid in done.values() for row in grid])
        spec.update(design_commit=design, freeze_commit=FREEZE, kernel_ref=ref, previous=[checkpoint] if previous else [],
                    source_hashes={p: digest(s.encode()) for p, s in files.items()})
        script = build_source(files, spec, "ext_blend_v35")
        meta = dict(id=ref, title=ref.split("/")[1], code_file="run.py", language="python", kernel_type="script",
                    is_private=True, enable_gpu=False, enable_internet=False, kernel_sources=sorted(versions), dataset_sources=[])
        authority = dict(phase=f"v35-{family}-blend", arm="BLEND16", split=spec["split"], design_commit=design, freeze_commit=FREEZE)
        job = dict(account=owner, kernel_ref=ref, status="PREPARED", study="C4", authority=authority,
                   code_commit=revision, script_sha256=digest(script.encode()), timeout_s=3600,
                   result_path=out+"/result.json", collect_roots=[out], collect_paths=[out+"/result.json", out+"/manifest.json"],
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
    is_val = spec["split"] == "SONIC_VAL"
    design, phase = (VAL_DESIGN, "v35-val-blend") if is_val else (DESIGN, "v35-ext-blend")
    if (job["authority"] != dict(phase=phase, arm="BLEND16", split=spec["split"],
                                 design_commit=design, freeze_commit=FREEZE)
            or spec["split"] not in ("EXT","DEV_FIT","SONIC_VAL") or spec["design_commit"] != design
            or spec["freeze_commit"] != FREEZE or spec["kernel_ref"] != job["kernel_ref"]
            or spec["input_manifest"] != job["input_manifest"] or spec["manifest_sha256"] != job["manifest_sha256"]
            or not meta["is_private"] or meta["id"] != job["kernel_ref"] or meta["enable_gpu"]
            or meta["enable_internet"] or meta["dataset_sources"] or sorted(job["source_versions"]) != sorted(meta["kernel_sources"])):
        raise ValueError("Expected the frozen private C1-163 CPU blend package")
    if spec["split"] == "EXT" and spec["expected"] != recipes(spec["shard_id"]):
        raise ValueError("EXT membership differs from the frozen recipe table")
    if spec["split"] == "DEV_FIT" and spec["expected_pcm"] != development()[0]["expected_pcm"]:
        raise ValueError("Development control differs from the baseline evidence")
    if is_val and spec["expected"] != registered_batches()[spec["shard_id"]]:
        raise ValueError("VAL batch differs from the C1-165 registration")


def verify_mounts(api, versions):
    from account_pool_c4 import metadata
    for ref, version in versions.items():
        info = metadata(api, "kernel", ref)
        if not info["private"] or info["version"] != version:
            raise ValueError(f"Expected private {ref} v{version}; reconcile the released mount")


def coverage(split="EXT"):
    from notify_lane import inbox_ids
    is_val = split == "SONIC_VAL"
    design, out = (VAL_DESIGN, VAL_OUT) if is_val else (DESIGN, OUT)
    batches = registered_batches() if is_val else {f"s{n:03}": recipes(f"s{n:03}") for n in range(1, 9)}
    shards = []
    sources = set()
    totals = dict(new_waveforms=0, new_waveform_bytes=0, worker_s=0.0, cpu_s=0.0, gpu_h=0.0)
    sent = inbox_ids("C3")
    for shard, expected in batches.items():
        collected = prior_manifests(shard)
        locators, delivered, checkpoints = [], [], []
        reasons = {}
        for folder, manifest in collected:
            ref = manifest.get("kernel_ref")
            result_path = folder / "collected" / out / "result.json"
            measured = read_json(result_path) if result_path.is_file() else None
            if not ref and measured:
                ref = measured["kernel_ref"]
            cost = None
            if measured:
                reported = dict(new_waveforms=measured.get("new_waveforms"), new_waveform_bytes=measured.get("new_waveform_bytes"),
                                worker_s=measured.get("wall_s"), cpu_s=measured.get("cpu_s"), gpu_h=measured.get("gpu_h"))
                if any(value is not None for value in reported.values()):
                    cost = reported
                    for key, value in cost.items():
                        if value is not None:
                            totals[key] += value
            manifest_file = result_path.with_name("manifest.json")
            item = dict(ref=ref, version=1, path=out+"/manifest.json", sha256=digest(manifest_file.read_bytes()),
                        status=manifest["status"], measured_cost=cost)
            if delivered_grid(folder, manifest, measured, sent):
                delivered.append(manifest)
                locators.append(item)
            else:
                checkpoints.append(item)
                reasons.update({rid: "C4 đã ghi đủ lưới vào checkpoint, chưa giao manifest cho C3"
                                for rid in manifest["source_inputs"]})
            reasons.update({row["row_id"]: row["reason"] for row in manifest["rows"] if row["status"] != "READY"
                            and (not is_val or row["reason"] != "Awaiting input or completed render")})
        done = retained_rows(delivered, design, shard, expected)
        sources.update(expected[rid]["source_id"] for rid in done)
        missing = sorted(expected.keys() - done.keys())
        fallback = None if is_val else "C3 chưa phát hành X/S"
        entry = dict(shard_id=shard, expected_keys=len(LEVELS)*len(expected), ready_keys=len(LEVELS)*len(done),
                     missing_row_ids=missing, missing_reasons={rid: reasons.get(rid, fallback) for rid in missing},
                     manifests=locators)
        if checkpoints:
            entry["unreleased_checkpoints"] = checkpoints
        shards.append(entry)
    ready = sum(s["ready_keys"] for s in shards)
    n_rows = ready // len(LEVELS)
    index = dict(design_commit=design, freeze_commit=FREEZE, expected_keys=sum(s["expected_keys"] for s in shards),
                 ready_keys=ready, ready_rows=n_rows, ready_sources=len(sources), ready_aliases=2*n_rows,
                 interior_waveforms=14*n_rows, scoring_support=[0, 1320960], grid=[level/100 for level in LEVELS],
                 summed_reported_cost=totals)
    if is_val:
        annotate_val_coverage(index, batches, shards)
    index["shards"] = shards
    return index


def save_coverage(split="EXT"):
    family = "val" if split == "SONIC_VAL" else "ext"
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with (SCRATCH / f"{family}-blend-coverage.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        index = coverage(split)
        write_json(BASE / f"requests/v35_{family}_blend.json", index)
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
    split, shard = job["authority"]["split"], job["shard_id"]
    is_val = split == "SONIC_VAL"
    design, out = (VAL_DESIGN, VAL_OUT) if is_val else (DESIGN, OUT)
    result_path = folder / "collected" / out / "result.json"
    manifest_path = result_path.with_name("manifest.json")
    result, manifest = read_json(result_path), read_json(manifest_path)
    if split == "DEV_FIT":
        expected = development()[0]["expected"]
    else:
        expected = registered_batches()[shard] if is_val else recipes(shard)
    if (result["status"] != "COMPLETE_C4_BLEND_GRID" or not result["all_pass"]
            or result["kernel_ref"] != job["kernel_ref"] or manifest.get("kernel_ref", job["kernel_ref"]) != job["kernel_ref"]
            or result["shard_id"] != shard
            or result["design_commit"] != design or result["split"] != split or manifest["split"] != split
            or manifest["input_manifest"] != job["input_manifest"] or manifest["scoring_support"] != [0, 1320960]):
        raise ValueError("Collected render differs from its job or source manifest")
    grids = retained_rows([manifest], design, shard, expected)
    ready_sources = len({expected[rid]["source_id"] for rid in grids})
    keys = {(r["row_id"], r["alpha"]) for r in manifest["rows"]}
    if (keys != {(rid, a/100) for rid in expected for a in LEVELS} or len(keys) != len(manifest["rows"])
            or result["n_ready_keys"] != len(grids)*16 or result["n_expected_keys"] != len(keys)
            or result["n_sources"] != ready_sources or result.get("n_rows", len(grids)) != len(grids)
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
    design_id = "C1-165" if is_val else "C1-163"
    supplement = ""
    coverage_summary = ""
    if is_val:
        eligible = analysis_grid(analysis_primary_rows(), expected, grids)
        track_count = len({row["source_id"] for row in expected.values()})
        coverage_summary = (
            f"Theo C1-171, đã giao {result['n_sources']}/{track_count} bài, {len(grids)}/{len(expected)} biến thể, "
            f"{result['n_ready_keys']}/{len(keys)} khóa. "
            f"Theo C1-186, đã giao {eligible['ready_sources']}/{eligible['expected_sources']} bài, "
            f"{eligible['ready_rows']}/{eligible['expected_rows']} biến thể, "
            f"{eligible['ready_keys']}/{eligible['expected_keys']} khóa."
        )
        supplement = (f"Lưới chạy C1-171 của lô có {result['n_ready_keys']}/{len(keys)} khóa READY "
                      f"theo roster SHA-256 {VAL_ROSTER_SHA}. "
                      f"Trong quần thể phân tích C1-186 có {eligible['ready_keys']}/{eligible['expected_keys']} "
                      f"khóa READY trên {eligible['ready_rows']}/{eligible['expected_rows']} hàng hợp lệ. "
                      f"C3 dùng row_id của {ANALYSIS_PIN}:{ANALYSIS_PATH}, SHA-256 {ANALYSIS_SHA}, trước khi ghép và tổng hợp.")
        if eligible["excluded_row_ids"]:
            supplement += " Các row_id của lô nằm ngoài quần thể phân tích gồm " + ", ".join(eligible["excluded_row_ids"]) + "."
    record(folder, "Đối chứng BLEND của SC203-20261122-C4", f"{design_id}, BLEND 16 mức, 14 FLOAT và hai alias",
           split, detail, claim_id="H-B", n_sources=result["n_sources"], gpu_hours=0, gpu_hours_basis="CPU",
           preserve_result_details=True)
    if split in ("EXT", "SONIC_VAL"):
        from account_pool_c4 import grant_inputs
        ref = job["kernel_ref"]
        output_refs = {r["audio"]["ref"] for r in manifest["rows"] if r["status"] == "READY" and r["alias_of"] is None}
        grant_inputs(C3_VIEWERS | {job["output_viewer"]}, kernels=sorted(output_refs | {ref}), output_release=True)
        pin = digest(manifest_path.read_bytes())
        reason_counts = {status: sum(r["status"] == status for r in manifest["rows"]) for status in ("PENDING", "ERROR")}
        family = "val" if is_val else "ext"
        append("C3", handoff_id(folder), "REQUEST",
               f"SC203-20261122-FILEONLY-R1-C4. BLEND {shard} {manifest['status']} theo {design_id} {design}. "
               f"Manifest private {ref} v1, path {out}/manifest.json, SHA256 {pin}. {detail} "
               f"{result['n_sources']} bài, {len(grids)} hàng READY, {len(grids)-result['n_new_rows']} hàng tái dùng. "
               f"CPU {result['cpu_s']:.3f} giây, GPU {result['gpu_h']} giờ. "
               f"PENDING {reason_counts['PENDING']}, ERROR {reason_counts['ERROR']}. "
               f"Độ phủ tích lũy ở outputs/lanes/c4/requests/v35_{family}_blend.json. "
               f"Xin chấm các khóa READY trên cùng prefix [0,1320960) theo {design_id}. "
               "Trường audio chứa ref/version/path của WAV hoặc locator gốc S/X ở hai đầu.",
               initial_supplement=supplement, coverage_summary=coverage_summary)
        save_coverage(split)
    return True


def deliver_collected(folder):
    from job_c4 import job_manifest, run_job
    folder = job_folder(ROOT, folder)
    with job_manifest(folder) as job:
        if job['status'] == 'COMPLETE' and (job.get('version') is None or not job.get('end_utc')):
            run_job('collect', ROOT, folder, job)
            return job['status'] == 'COMPLETE'
        return deliver(folder, job)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    dev = actions.add_parser("prepare-dev")
    dev.add_argument("owner")
    ext = actions.add_parser("prepare")
    val = actions.add_parser("prepare-val")
    val.add_argument("--shard", required=True, help="C4 batch of registered VAL rows, e.g. v001")
    for sub in (ext, val):
        sub.add_argument("owner")
        sub.add_argument("release", type=Path, nargs="?", help="Optional local copy of the C3 release JSON")
        sub.add_argument("--ref", required=True)
        sub.add_argument("--version", required=True, type=int)
        sub.add_argument("--path", required=True)
        sub.add_argument("--viewer", default="vanthinhh", help="C3 scoring account in the current lease")
    for sub in (dev, ext, val):
        sub.add_argument("--attempt", type=int, default=1)
    send = actions.add_parser("submit")
    send.add_argument("folder", type=Path)
    give = actions.add_parser("deliver")
    give.add_argument("folder", type=Path)
    coverage_cmd = actions.add_parser("coverage")
    coverage_cmd.add_argument("--save", action="store_true", help="Update the C4 shard index")
    coverage_cmd.add_argument("--val", action="store_true", help="Use the registered VAL method denominator")
    args = parser.parse_args()
    check_local(ROOT)
    if args.action == "prepare-dev":
        print(prepare(args.owner, attempt=args.attempt))
    elif args.action in ("prepare", "prepare-val"):
        loc = dict(ref=args.ref, version=args.version, path=args.path)
        print(prepare(args.owner, release_path=args.release, locator=loc, attempt=args.attempt, viewer=args.viewer,
                      val_shard=getattr(args, "shard", None)))
    elif args.action == "submit":
        from launch_devfit_v34 import submit
        folder = job_folder(ROOT, args.folder)
        out = VAL_OUT if folder.name.startswith("c4-v35-val-blend-") else OUT
        if not (folder / "manifest.json").exists() and (folder / "collected" / out / "result.json").is_file():
            print("Already collected", read_json(folder / "collected" / out / "result.json")["kernel_ref"])
        else:
            submit(folder)
    elif args.action == "deliver":
        print(deliver_collected(args.folder))
    else:
        split = "SONIC_VAL" if args.val else "EXT"
        print(json.dumps(save_coverage(split) if args.save else coverage(split), indent=2))
