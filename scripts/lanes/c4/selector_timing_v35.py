"""Summarize measured C2 selector times and join comparable C3 PR5 stages by release."""
import argparse
import ast
from collections import defaultdict
import csv
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ext_blend_v35 import (FULL, RATE, SUPPORT, VAL_DESIGN, VAL_REVISION, VAL_ROSTER_PIN,
                           checked_locator, identity)

SELECTOR_SHA = "b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee"
C3_PIN = "1fc77928aeee11f7ab9227d76db22e6bcad6de48"
ROSTER_PATH = "outputs/lanes/c3/sonic_val_v35/selector24.json"
NATIVE_COMMIT = "cf3bdaa3af1fe3a742aa8d8eb45ce6cd9516f4cd"
NATIVE_PATH = "outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-stage24-r1/manifest.json"
NATIVE_SHA = "8320b6649132dd885a912b38e0f08c053f010ed45975a4fd4ef94f93496af662"
PR5_BLOB = "4b2e3512c3149fbd1d295225755c08990277efe4"
PR5_SHA = "9bfd7570b122376d89734e2a3ffddc77b3cb2e7c3a0bf1681cca46dac0845b74"
PR5_PATH = "outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r1/manifest.json"
CHECK_REF = "cementtttt/sc203-c3-v34-val-selector-pr5-24-r2"
CHECK_PIN = "6fced0ae5fd8d542d3211bc81c9527b78f002338"
CHECK_PATH = "outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-pr5-24-r2/hardware_check.json"
CHECK_SHA = "0c13e0df9553125eedbd3d44e30155ca0236658de1e4490b8b6ea8a8b7d15f32"
PR5_HISTORY = "selector_pr5_attempts.json"
CHECKPOINT = "5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db"
MODELS = ("htdemucs", "scnet_small", "melband_kj")
FIELDS = ("read_s", "separator_s", "decoder_s", "inference_s", "write_readback_s", "row_wall_s")
CONFIG_FIELDS = ("image", "gpu", "allocated_gpus", "used_gpus", "torch", "cuda", "device", "batch_size",
                 "dtype", "tf32_matmul", "amp", "warmup_calls", "tf32_cudnn")


def seconds(value):
    n = float(value)
    if n < 0 or not math.isfinite(n):
        raise ValueError("Expected a finite nonnegative duration")
    return n


def selector_ids():
    raw = subprocess.check_output(["git", "show", f"{C3_PIN}:{ROSTER_PATH}"])
    if hashlib.sha256(raw).hexdigest() != SELECTOR_SHA:
        raise ValueError("Selector roster differs from the C3 release")
    data = json.loads(raw)
    if data["role"] != "separator_selection" or data["design_commit"] != VAL_DESIGN or data["revision"] != VAL_REVISION:
        raise ValueError("Wrong design or role for selector timings")
    return {r["row_id"]: r["source_id"] for r in data["rows"]}


def shared_native_stage(ids):
    raw = subprocess.check_output(["git", "show", f"{NATIVE_COMMIT}:{NATIVE_PATH}"])
    if hashlib.sha256(raw).hexdigest() != NATIVE_SHA:
        raise ValueError("Native input manifest differs from C3-VAL24-NATIVE-R1-C4")
    m = json.loads(raw)
    inputs = {r["row_id"]: r["source_id"] for r in m["rows"] if r["status"] == "READY"}
    if inputs != ids or m["roster_sha256"] != SELECTOR_SHA or m["role"] != "separator_selection":
        raise ValueError("Wrong native transport population")
    return dict(shared_native_stage_ref=f"{m['ref']}@{m['version']}/selector_stage/manifest.json",
                shared_native_ready_tracks=len(set(inputs.values())), shared_native_ready_rows=len(inputs),
                shared_native_audio_s=len(inputs)*m["frames"]/m["sample_rate"],
                shared_native_transport_wall_s=seconds(m["wall_s"]))


def load_c2(folder):
    job = json.loads((folder / "manifest.json").read_bytes())
    where = folder / "collected/selector"
    manifest_bytes = (where / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    result = json.loads((where / "result.json").read_bytes())
    with (where / "timing.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if (result["split"] != "VAL_SELECTOR" or manifest["role"] != result["split"]
            or manifest["design_commit"] != VAL_DESIGN or manifest["roster_sha256"] != SELECTOR_SHA
            or manifest["native_frames"] != FULL or manifest["sample_rate"] != RATE
            or manifest["scoring_support"] != [0, SUPPORT] or manifest["w"] != 0.5
            or manifest["checkpoint_sha256"] != CHECKPOINT):
        raise ValueError("Expected C2 selector outputs under the frozen design")
    protocol = json.loads(subprocess.check_output(["git", "show", f"{VAL_ROSTER_PIN}:docs/v35/sonic_val/pipeline.json"]))
    weights = protocol["separator_set"]["weight_sha256"]
    arms = protocol["selection"]["input_separator_arm_ids"]
    if manifest["freeze"] != protocol["primary_method"]["freeze"] or manifest["weights"] != weights:
        raise ValueError("Wrong H-C1 freeze or selector weights")
    for row in manifest["rows"]:
        model = row["separator"]
        if (row["arm"] != arms[model] or row["w"] != 0.5
                or row["status"] == "READY" and row["weight_sha256"] != weights[model]):
            raise ValueError(f"Wrong input-separator arm for {row['row_id']}")
    orders = {tuple(r["row_id"] for r in manifest["rows"] if r["separator"] == model) for model in MODELS}
    if len(orders) != 1:
        raise ValueError("Selector arms have different row schedules")
    # C2's submission fixes the image and its collector verifies the remote pin.
    code = subprocess.check_output(["git", "show", f"{job['code_commit']}:scripts/lanes/c2/job_c2.py"])
    image, = [ast.literal_eval(s.value) for s in ast.parse(code).body if isinstance(s, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "IMAGE" for t in s.targets)]
    if result.get("image") not in (None, image):
        raise ValueError("C2 reports a different image from its submitted job")
    return dict(key=(job["kernel_ref"], job["version"]), image=image, summary=result["arms"],
                job_folder=folder.name, manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
                manifest=manifest, rows=rows, pr5_rows=result.get("pr5_rows", {}))


def load_pr5(path=None):
    if path is None:
        # The release may reach the inbox before C3 has pushed its Git copy.
        blob = subprocess.run(["git", "cat-file", "blob", PR5_BLOB], capture_output=True)
        if blob.returncode == 0:
            raw = blob.stdout
        else:
            copy = Path(__file__).resolve().parents[3].parent / "lane-c3-verify" / PR5_PATH
            if not copy.is_file():
                raise FileNotFoundError("Supply C3's published v1 JSON with --quality-pr5-manifest")
            raw = copy.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PR5_SHA:
            raise ValueError("PR5 manifest differs from C3-VAL24-PR5-R1-C4")
    else:
        raw = path.read_bytes()
    return decode_pr5_manifest(raw)


def decode_pr5_manifest(raw):
    m = json.loads(raw)
    if (m["role"] != "separator_selection" or m["design_commit"] != VAL_DESIGN
            or m["roster_sha256"] != SELECTOR_SHA or m["native_frames"] != FULL
            or m["sample_rate"] != RATE or m["scoring_support"] != [0, SUPPORT]):
        raise ValueError("Unexpected C3 PR5 population or timing support")
    return dict(m, file_sha256=hashlib.sha256(raw).hexdigest())


def load_pr5_check(path=None):
    """Read the hardware observation made before the C3 PR5 worker clock starts."""
    raw = (subprocess.check_output(["git", "show", f"{CHECK_PIN}:{CHECK_PATH}"])
           if path is None else path.read_bytes())
    check = json.loads(raw)
    sha = hashlib.sha256(raw).hexdigest()
    if (path is None or (check["ref"], check["version"]) == (CHECK_REF, 1)) and sha != CHECK_SHA:
        raise ValueError("PR5 hardware check differs from the C1-189 pin")
    checked_locator(dict(ref=check["ref"], version=check["version"], path="selector_pr5/hardware_check.json"))
    if (check["role"] != "separator_selection" or check["protocol"] != "C4-v35-015"
            or check["active_device"] != "cuda:0" or check["batch_rows"] != 1
            or check["status"] not in ("ELIGIBLE", "ALLOCATION_MISMATCH", "UNVERIFIED")
            or check["started_pr5"] is not (check["status"] == "ELIGIBLE")):
        raise ValueError("Unexpected selector hardware observation")
    if not check["started_pr5"] and (check.get("n_rendered") != 0 or not check["reason"]):
        raise ValueError("Stopped PR5 preflight must identify its reason and zero rendered rows")
    driver, cuda = check["driver_devices"], check["cuda_devices"]
    t4_names = {"t4", "tesla t4", "nvidia t4", "nvidia tesla t4"}
    two_t4 = len(driver) == len(cuda) == 2 and all(name.casefold() in t4_names for name in [*driver, *cuda])
    if check["status"] != "UNVERIFIED" and check["started_pr5"] != two_t4:
        raise ValueError("Reported PR5 allocation differs from the observed devices")
    seconds(check["allocation_check_s"])
    if check["allocation_check_gpu_hours"] is not None:
        seconds(check["allocation_check_gpu_hours"])
    return dict(check, file_sha256=sha)


def pr5_sibling_files(path, check):
    """Read small reports once and check the original digests when a collector inventory is present."""
    folder = path.parent.resolve()
    names = ("manifest.json", "device_pair.json", "gate_child.json", "gate_spawn.json", "gate_parent.json")
    files = {name: (folder / name).read_bytes() for name in names if (folder / name).is_file()}
    if folder.parts[-2:] != ("collected", "selector_pr5"):
        return files
    inventory_path = folder.parent.parent / "manifest.json"
    if not inventory_path.is_file():
        return files
    job = json.loads(inventory_path.read_bytes())
    required = []
    report_names = {*names, "hardware_check.json"}
    for output in job.get("outputs") or ():
        recorded = Path(output["path"])
        if recorded.parent.parts[-2:] == ("collected", "selector_pr5") and recorded.name in report_names:
            required.append((recorded.name, output["sha256"]))
    if not required:
        return files
    if (job.get("kernel_ref"), job.get("version")) != (check["ref"], check["version"]):
        raise ValueError("C2 collection and PR5 hardware check identify different releases")

    digests = {name: hashlib.sha256(raw).hexdigest() for name, raw in files.items()}
    digests["hardware_check.json"] = check["file_sha256"]
    problems = [f"{name} (SHA-256 {digest})" for name, digest in required if digests.get(name) != digest]
    if problems:
        raise ValueError(f"Missing or changed original PR5 evidence for {check['ref']} v{check['version']}: "
                         + ", ".join(problems))
    return files


def adjacent_pr5_evidence(path, check, files=None):
    """Read a C1-203 report and any co-released zero-row manifest beside the issued gate."""
    if files is None:
        files = pr5_sibling_files(path, check)
    key = check["ref"], check["version"]
    pair = None
    if "device_pair.json" in files:
        raw = files["device_pair.json"]
        pair = dict(json.loads(raw), file_sha256=hashlib.sha256(raw).hexdigest())
        if (pair["ref"], pair["version"]) != key:
            raise ValueError("Device-pair report and adjacent hardware check identify different releases")
    if check["started_pr5"] or "manifest.json" not in files:
        return pair, None
    raw = files["manifest.json"]
    if pair and not pair["original_outputs"]["manifest.json"]["bound"]:
        if hashlib.sha256(raw).hexdigest() != pair["original_outputs"]["manifest.json"]["issued_sha256"]:
            raise ValueError("Unbound manifest differs from the bytes observed by the device-pair worker")
        previous = json.loads(raw)
        if ((previous.get("ref"), previous.get("version")) != key
                or previous.get("attempt_id") is not None or previous.get("n_ready") != 0):
            return pair, None  # Retain the digest without attributing another attempt's rows or time.
    pending = decode_pr5_manifest(raw)
    if (pending["ref"], pending["version"]) != key:
        raise ValueError("Pending PR5 manifest and adjacent hardware check identify different releases")
    return pair, pending


def machine(run, arm):
    s = arm["settings"]
    return (run["image"], arm["gpu"], arm["allocated_gpus"], arm["used_gpus"], arm["torch"], arm["cuda"],
            s["device"], s["batch_size"], s["dtype"], s["tf32"], s["amp"], arm["warmup_calls"], s["tf32_cudnn"])


def pr5_machine(h):
    devices = h.get("allocated_devices", [])
    if not h.get("active_gpu") or not devices or any(gpu != h["active_gpu"] for gpu in devices):
        return None
    return (h["image"], h["active_gpu"], len(devices), 1, h["torch_version"], h["cuda_version"],
            h["active_device"], h["batch_rows"], h["precision"].lower().replace("fp32", "float32"),
            h["tf32"], h["amp"], h["warm_up_rows"], h["tf32"])


def registered_machine(config):
    if config is None:
        return False
    h = dict(zip(CONFIG_FIELDS, config))
    return ("T4" in h["gpu"] and h["allocated_gpus"] == 2 and h["used_gpus"] == h["batch_size"] == 1
            and h["device"] == "cuda:0" and h["warmup_calls"] == 0 and h["dtype"] == "float32"
            and h["amp"] is False and h["tf32_matmul"] is True and h["tf32_cudnn"] is True)


def render_attempt(stage, n_ready):
    h = stage["hardware"]
    return dict(ref=stage["ref"], version=stage["version"], path="selector_pr5/manifest.json",
                sha256=stage["file_sha256"], requested=len(stage["rows"]), ready=n_ready,
                new_rows=stage.get("n_new"), reused_rows=stage.get("n_reused"), new_audio_s=stage.get("new_audio_seconds"),
                worker_wall_s=stage.get("pr5_worker_wall_s"), setup_s=stage.get("setup_s"),
                model_load_s=stage.get("model_load_s"), gpu_hours=stage.get("gpu_hours"), hardware=h,
                matches_protocol=registered_machine(pr5_machine(h)) and h.get("matches_registered_hardware", True),
                timing_boundary=stage.get("timing_boundary"))


def by_version(items):
    indexed = {}
    for item in items:
        key = item["ref"], item["version"]
        prior = indexed.setdefault(key, item)
        if prior["file_sha256"] != item["file_sha256"]:
            raise ValueError(f"Conflicting evidence for {key}")
    return indexed


def pending_pr5_record(stage, check, ids):
    """Keep a co-released PARTIAL manifest without attributing its clock to the stopped worker."""
    rows = stage["rows"]
    expected = check["requested_rows"]
    if (check["started_pr5"] or stage["status"] != "PARTIAL"
            or stage["hardware"]["image"] != check["image"]
            or len(rows) != expected or stage["n_requested"] != expected
            or len({row["row_id"] for row in rows}) != expected
            or any(row["status"] != "PENDING" or ids.get(row["row_id"]) != row["source_id"]
                   or row.get("s") is not None or row.get("latent") is not None for row in rows)
            or any(stage[field] != 0 for field in ("n_ready", "n_new", "n_reused", "new_audio_seconds"))
            or stage["setup_s"] is not None or stage["model_load_s"] is not None):
        raise ValueError("Pending PR5 manifest conflicts with the stopped hardware check")
    return dict(path="selector_pr5/manifest.json", sha256=stage["file_sha256"], status=stage["status"],
                pending_rows=expected, new_rows=0, reused_rows=0, new_audio_s=0,
                setup_s=None, model_load_s=None, reported_pr5_worker_wall_s=seconds(stage["pr5_worker_wall_s"]),
                clock_process_attribution="UNVERIFIED")


def device_pair_record(pair, check, render, pending):
    """Join the C1-203 diagnostic to issued bytes without adding its cost to a rendering clock."""
    attempt = pair["attempt_id"]
    attempt_key = (check["ref"], check["version"], check.get("attempt_id"))
    outputs = pair["original_outputs"]
    if (not attempt or (pair["ref"], pair["version"], attempt) != attempt_key
            or not outputs["hardware_check.json"]["bound"]
            or (render is not None and not outputs["manifest.json"]["bound"])
            or (outputs["manifest.json"]["bound"] and not check["started_pr5"])):
        raise ValueError("Device-pair report is not bound to the issued PR5 attempt")
    for name, artifact in (("hardware_check.json", check), ("manifest.json", render or pending)):
        if artifact is None:
            continue
        binding = outputs[name]
        if (binding["issued_sha256"] != artifact["file_sha256"]
                or binding["bound"] and artifact.get("attempt_id") != attempt):
            raise ValueError(f"Device-pair report identifies different issued {name}")

    observation = dict(attempt_id=attempt, path="selector_pr5/device_pair.json", sha256=pair["file_sha256"],
                       frozen_source_sha256=pair["frozen_source_sha256"], original_outputs=outputs,
                       child_error=pair.get("child_error"), pr5_exit_code=pair.get("pr5_exit_code"))
    for name in ("diagnostic_wall_s", "diagnostic_gpu_hours"):
        value = pair.get(name)
        observation[name] = None if value is None else seconds(value)
    for role in ("launcher", "parent", "child", "pr5_entry"):
        proc = pair.get(role)
        if proc is not None:
            if (proc["ref"], proc["version"], proc["attempt_id"]) != attempt_key:
                raise ValueError(f"Device-pair {role} belongs to a different attempt")
            observation[role] = {k: proc[k] for k in ("pid", "ppid", "cuda_visible_devices_at_entry", "nvidia_visible_devices_at_entry",
                "torch_imported_at_entry", "driver_devices", "cuda_devices", "torch_version", "cuda_version", "errors")
                if k in proc}
    parent, child, entry = (pair.get(role) for role in ("parent", "child", "pr5_entry"))
    if parent and child and child["ppid"] != parent["pid"]:
        raise ValueError("Device-pair child belongs to a different parent")
    if parent and entry and (entry["pid"], entry["ppid"]) != (parent["pid"], parent["ppid"]):
        raise ValueError("PR5 entry differs from the observed parent after exec")
    return observation


def gate_child_record(trace, pair, check):
    """Identify the Torch child whose execution time is already inside the PR5 hardware check."""
    entry = pair.get("pr5_entry")
    if (not entry or trace["attempt_id"] != check["attempt_id"]
            or trace["ppid"] != entry["pid"] or trace["pid"] == entry["pid"]
            or trace["gate_names"] != check["cuda_devices"]):
        raise ValueError("Gate child does not match the PR5 entry and hardware check")
    fields = ("attempt_id", "pid", "ppid", "torch_imported_at_entry", "cuda_visible_devices_at_entry",
              "nvidia_visible_devices_at_entry", "cuda_visible_devices_after_import", "torch_version", "cuda_version",
              "gate_names", "cuda_uuids", "cuda_runtime_count_after_gate", "started_unix_ns", "ended_unix_ns", "errors",
              "initial_exec_mask", "mask_at_python_entry", "started_perf_ns", "ended_perf_ns")
    return dict(path="selector_pr5/gate_child.json", sha256=trace["file_sha256"],
                timing_scope="INCLUDED_IN_ALLOCATION_CHECK", **{key: trace[key] for key in fields if key in trace})


def require_ordered_ns(*values):
    if any(type(value) is not int for value in values) or list(values) != sorted(values):
        raise ValueError("PR5 monotonic timestamps are missing or out of order")


def gate_spawn_record(spawn, child, *, clocked=False):
    """Keep the parent-side observation of this child call within the original gate clock."""
    if (spawn["attempt_id"] != child["attempt_id"] or spawn["pid"] != child["ppid"]
            or spawn["env_argument"] != "inherited"):
        raise ValueError("Parent spawn trace identifies a different gate child")
    fields = ("attempt_id", "pid", "ppid", "env_argument", "mask", "before_call_unix_ns", "after_call_unix_ns")
    if clocked or "call_start" in spawn or "call_end" in spawn:
        start, end = spawn["call_start"], spawn["call_end"]
        require_ordered_ns(start["perf_ns"], child["started_perf_ns"], child["ended_perf_ns"], end["perf_ns"])
        if (start["unix_ns"], end["unix_ns"]) != (spawn["before_call_unix_ns"], spawn["after_call_unix_ns"]):
            raise ValueError("PR5 call timestamps differ from their recorded clock pairs")
        fields += ("call_start", "call_end")
    elif not spawn["before_call_unix_ns"] <= child["started_unix_ns"] <= child["ended_unix_ns"] <= spawn["after_call_unix_ns"]:
        raise ValueError("Parent spawn trace does not enclose the registered gate child")
    return dict(path="selector_pr5/gate_spawn.json", sha256=spawn["file_sha256"],
                timing_scope="INCLUDED_IN_ALLOCATION_CHECK", **{k: spawn[k] for k in fields})


def shared_gate_sample(parent, before_spawn, spawn, check):
    """Bind the original parent sample and allocation stopwatch on the same monotonic axis."""
    captured = before_spawn["shared"]
    sample = captured["sample"]
    raw = json.dumps(sample, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    digest = hashlib.sha256(raw).hexdigest()
    if captured != spawn["shared"] or digest != captured["sha256"]:
        raise ValueError("PR5 parent and spawn must contain the same original sample and SHA-256")
    start, end = sample["read_start"], sample["read_end"]
    gate = check["gate_clock"]
    identity = ("ref", "version", "attempt_id", "pid")
    expected_id = f"{parent['attempt_id']}/{parent['pid']}/before_spawn/{start['perf_ns']}"
    if (any(sample[key] != parent[key] for key in identity) or sample["sample_id"] != expected_id
            or before_spawn["mask"] != sample["mask"] or spawn["mask"] != sample["mask"]
            or any(before_spawn[k] != end[k] for k in ("unix_ns", "perf_ns"))):
        raise ValueError("PR5 shared sample differs from the original attempt or parent observation")
    gate_start, gate_end = gate["start"], gate["end"]
    clocks = (gate_start, start, end, spawn["call_start"], spawn["call_end"], gate_end)
    if any(type(clock["unix_ns"]) is not int for clock in clocks):
        raise ValueError("Missing PR5 wall-clock observation")
    require_ordered_ns(*(clock["perf_ns"] for clock in clocks))
    require_ordered_ns(end["perf_ns"], parent["trace_stop_perf_ns"], spawn["call_start"]["perf_ns"])
    elapsed = gate_end["perf_ns"] - gate_start["perf_ns"]
    if gate_start["perf_ns"] != parent["allocation_start_perf_ns"] or elapsed != round(check["allocation_check_s"] * 1e9):
        raise ValueError("PR5 shared sample belongs to a different allocation stopwatch")
    return dict(sample_id=expected_id, sha256=digest, read_elapsed_ns=end["perf_ns"] - start["perf_ns"],
                gate_elapsed_ns=elapsed, gate_wall_minus_elapsed_ns=gate_end["unix_ns"] - gate_start["unix_ns"] - elapsed)


def gate_parent_record(parent, spawn, check):
    """Bind the pre-check cost and keep wall-clock comparisons separate from elapsed time."""
    identity_fields = ("attempt_id", "pid", "ppid")
    if any(parent[k] != spawn[k] for k in identity_fields):
        raise ValueError("Parent timing and spawn records identify different processes or attempts")
    elapsed = seconds(parent["before_allocation_check_s"])
    duration_ns = parent["allocation_start_perf_ns"] - parent["trace_start_perf_ns"]
    if duration_ns < 0 or not math.isclose(elapsed, duration_ns / 1e9, rel_tol=0, abs_tol=1e-9):
        raise ValueError("Parent pre-check duration differs from its monotonic timestamps")

    boundaries = {}
    for sample in parent["samples"]:
        stage = sample["stage"]
        if stage in ("allocation_start", "before_spawn"):
            if stage in boundaries:
                raise ValueError(f"Duplicate parent timing boundary {stage}")
            boundaries[stage] = sample
    if len(boundaries) != 2:
        raise ValueError("Missing parent timing boundary")
    allocation_ns = boundaries["allocation_start"]["unix_ns"]
    before_spawn = boundaries["before_spawn"]
    clock_info = {}
    if "gate_clock" in check or "shared" in before_spawn or "shared" in spawn:
        clock_info["shared_sample"] = shared_gate_sample(parent, before_spawn, spawn, check)
    mask = {key: before_spawn["mask"][key] for key in ("python", "libc")}
    physical_devices = len(check["driver_devices"])
    return dict(path="selector_pr5/gate_parent.json", sha256=parent["file_sha256"],
                **{k: parent[k] for k in identity_fields},
                trace_start_perf_ns=parent["trace_start_perf_ns"],
                allocation_start_perf_ns=parent["allocation_start_perf_ns"],
                before_allocation_check_s=elapsed,
                before_allocation_gpu_hours=elapsed * physical_devices / 3600 if physical_devices else None,
                allocation_sample_unix_ns=allocation_ns, trace_stop_unix_ns=parent["trace_stop_unix_ns"],
                pre_spawn_sample_unix_ns=before_spawn["unix_ns"], pre_spawn_sample_mask=mask,
                parent_stop_to_call_unix_s=(spawn["before_call_unix_ns"] - parent["trace_stop_unix_ns"]) / 1e9,
                allocation_sample_to_call_end_unix_s=(spawn["after_call_unix_ns"] - allocation_ns) / 1e9,
                pre_spawn_observations_agree=all(value == spawn["mask"][key] for key, value in mask.items()),
                **clock_info)


def pr5_attempt_history(ids, quality_stages, measured_stages, hardware_checks, *, initial_manifests=(),
                        device_pairs=(), gate_children=(), gate_spawns=(), gate_parents=()):
    """One record per shared kernel version, including preflights that never entered model loading."""
    quality = by_version(quality_stages)
    renders = by_version([*quality_stages, *measured_stages])
    checks = by_version(hardware_checks)
    pending_manifests = by_version(initial_manifests)
    pairs = by_version(device_pairs)
    traces = by_version(gate_children)
    spawns = by_version(gate_spawns)
    parents = by_version(gate_parents)
    if not parents.keys() <= spawns.keys():
        raise ValueError("Supply the matching spawn record for each parent timing record")
    if not spawns.keys() <= traces.keys():
        raise ValueError("Supply the registered gate child for each parent spawn trace")
    if not traces.keys() <= pairs.keys():
        raise ValueError("Supply the device-pair report for each traced PR5 gate child")
    if not pairs.keys() <= checks.keys():
        raise ValueError("Supply the issued PR5 hardware check for each device-pair report")
    if not pending_manifests.keys() <= checks.keys():
        raise ValueError("Pending PR5 manifest needs its own versioned hardware check")
    attempts = []
    for key in sorted(renders.keys() | checks.keys()):
        stage, check = renders.get(key), checks.get(key)
        observation = None
        render = None
        ready = None
        from_load = None
        rate = None
        if check is not None:
            requested = check["requested_rows"]
            if not 0 < requested <= len(ids):
                raise ValueError("Hardware check exceeds the selector population")
            observation = {k: v for k, v in check.items() if k not in ("ref", "version", "file_sha256")}
            observation.update(path="selector_pr5/hardware_check.json", sha256=check["file_sha256"])
            if not check["started_pr5"]:
                ready = 0
        if stage is not None:
            rows = stage["rows"]
            requested = len(rows)
            if (len({r["row_id"] for r in rows}) != requested
                    or any(ids.get(r["row_id"]) != r["source_id"] for r in rows)):
                raise ValueError("PR5 attempt contains duplicate or unregistered rows")
            if check is not None and (not check["started_pr5"] or check["requested_rows"] != requested
                    or check["image"] != stage["hardware"]["image"]
                    or check["cuda_devices"] != stage["hardware"].get("allocated_devices")):
                raise ValueError("PR5 render conflicts with its hardware check")
            ready = sum(r["status"] == "READY" for r in rows)
            render = render_attempt(stage, ready)
            del render["ref"], render["version"]
            render.update(status=stage.get("status"), native_stage_ref=stage.get("stage_ref"),
                          native_stage_sha256=stage.get("stage_sha256"), pipeline_sha256=stage.get("pipeline_sha256"))
            if stage.get("n_requested", requested) != requested or stage.get("n_ready", ready) != ready:
                raise ValueError("PR5 attempt coverage differs from its manifest rows")
            if render["new_audio_s"] is not None and render["new_rows"] is not None:
                if seconds(render["new_audio_s"]) != render["new_rows"] * FULL / RATE:
                    raise ValueError("PR5 fresh audio denominator differs from the newly rendered rows")
            if render["worker_wall_s"] is not None and render["setup_s"] is not None:
                from_load = seconds(seconds(render["worker_wall_s"]) - seconds(render["setup_s"]))
                if render["new_audio_s"]:
                    rate = from_load / seconds(render["new_audio_s"])
        attempts.append(dict(ref=key[0], version=key[1], quality_input=key in quality, requested_rows=requested,
                             ready_rows=ready, successful_native_audio_s=ready * FULL / RATE if ready is not None else None,
                             allocation_check=observation, pr5_manifest=render,
                             pr5_wall_from_load_s=from_load, pr5_s_per_new_audio_s=rate))
        if key in pending_manifests:
            attempts[-1]["pending_manifest"] = pending_pr5_record(pending_manifests[key], check, ids)
        if key in pairs:
            attempts[-1]["device_pair"] = device_pair_record(pairs[key], check, stage, pending_manifests.get(key))
        if key in traces:
            attempts[-1]["gate_child"] = gate_child_record(traces[key], pairs[key], check)
        if key in spawns:
            attempts[-1]["gate_spawn"] = gate_spawn_record(spawns[key], traces[key], clocked="gate_clock" in check)
        if key in parents:
            attempts[-1]["gate_parent"] = gate_parent_record(parents[key], spawns[key], check)
    return dict(protocol="C4-v35-015", selector_roster_sha256=SELECTOR_SHA, attempts=attempts)


def shared_pr5_measurements(stages, ids):
    """Preserve each upstream attempt and its observed hardware even before C2 supplies a row."""
    attempts, ready_ids = [], set()
    clocks = defaultdict(dict)
    for stage in sorted(stages, key=lambda s: (s["ref"], s["version"])):
        ready = [row for row in stage["rows"] if row["status"] == "READY"]
        if any(ids.get(row["row_id"]) != row["source_id"] for row in stage["rows"]):
            raise ValueError("Shared PR5 timings contain an unregistered source")
        ready_ids.update(row["row_id"] for row in ready)
        for row in ready:
            if row.get("pr5_inference_s") is None:
                continue
            origin = checked_locator(row["latent"])
            if row["timing_ref"] != origin["ref"]:
                raise ValueError("Wrong PR5 timing origin")
            key = (row["row_id"], origin["ref"], origin["version"])
            value = seconds(row["pr5_inference_s"])
            if clocks[row["source_id"]].setdefault(key, value) != value:
                raise ValueError(f"Conflicting PR5 inference clock for {key}")
        attempts.append(render_attempt(stage, len(ready)))

    def supplied_total(field):
        if attempts and all(a[field] is not None for a in attempts):
            return math.fsum(seconds(a[field]) for a in attempts)
        return None

    wall, setup = supplied_total("worker_wall_s"), supplied_total("setup_s")
    summary = dict(shared_pr5_ready_rows=len(ready_ids), shared_pr5_ready_tracks=len({ids[r] for r in ready_ids}),
                   shared_pr5_native_audio_s=len(ready_ids)*FULL/RATE, shared_pr5_worker_wall_s=wall,
                   shared_pr5_setup_s=setup, shared_pr5_model_load_s=supplied_total("model_load_s"),
                   shared_pr5_wall_from_load_s=seconds(wall-setup) if wall is not None and setup is not None else None,
                   shared_pr5_matches_registered_hardware=all(a["matches_protocol"] for a in attempts) if attempts else None,
                   shared_pr5_attempts=json.dumps(attempts, sort_keys=True, ensure_ascii=False))
    return summary, clocks


def bound_pr5_rows(runs, stages):
    """Bind row timings to the exact upstream manifest consumed by each C2 run."""
    by_key = {(s["ref"], s["version"]): s for s in stages}
    bound = {}
    for run in runs:
        loc = checked_locator(run["manifest"]["input_manifest"])
        src = by_key.get((loc["ref"], loc["version"]))
        if src is None or loc["path"] != "selector_pr5/manifest.json" or "sha256" not in loc:
            continue
        if loc["sha256"] != src["file_sha256"]:
            raise ValueError("C2 and C3 used different PR5 manifest bytes")
        available = {r["row_id"]: r for r in src["rows"] if r["status"] == "READY"}
        ready = {r["row_id"]: r["source_id"] for r in run["manifest"]["rows"] if r["status"] == "READY"}
        if not ready.keys() <= available.keys():
            raise ValueError("C2 measured a row absent from its own PR5 release")
        config = pr5_machine(src["hardware"])
        for rid in ready:
            row = available[rid]
            if row["source_id"] != ready[rid]:
                raise ValueError(f"PR5 source differs for {rid}")
            fields = ("input_io_s", "pr5_inference_s", "output_io_s", "row_wall_s")
            if any(row.get(f) is None for f in fields):
                continue
            read, inference, write, wall = (seconds(row[f]) for f in fields)
            if not math.isclose(read + inference + write, wall, abs_tol=1e-6):
                raise ValueError(f"PR5 timing components differ for {rid}")
            origin = checked_locator(row["latent"])
            if origin["ref"] != row["timing_ref"]:
                raise ValueError(f"PR5 timing and latent originate from different runs for {rid}")
            attached = run.get("pr5_rows", {}).get(rid)
            if attached and attached.get("pr5_inference_s") is not None:
                if ((attached["ref"], attached["version"]) != (origin["ref"], origin["version"])
                        or any(not math.isclose(seconds(attached[f]), seconds(row[f]), abs_tol=1e-6) for f in fields)):
                    raise ValueError(f"C2 timing does not match its C3 release for {rid}")
            bound[run["key"], rid] = (inference, f"{origin['ref']}@{origin['version']}", config)
    return bound


def paired_pr5(runs, stages, ready, machine_keys, ids):
    if not runs or not ready or not stages:
        if stages and (not runs or not ready):
            return None, None, "Chưa có hàng phục hồi C2 để ghép với PR5 đã đo"
        return None, None, "Chưa đủ thời gian PR5 và C2 trên cùng hàng"
    by_key = {(s["ref"], s["version"]): s for s in stages}
    refs = set()
    for run in runs:
        loc = checked_locator(run["manifest"]["input_manifest"])
        if loc["path"] != "selector_pr5/manifest.json":
            return None, None, "Cần đối chiếu đường dẫn manifest PR5 mà C2 đã dùng"
        key = loc["ref"], loc["version"]
        if key not in by_key:
            return None, None, "Thiếu manifest PR5 theo ref/version của C2"
        if "sha256" not in loc or loc["sha256"] != by_key[key]["file_sha256"]:
            return None, None, "Cần SHA-256 khớp manifest PR5 cho từng lượt C2"
        refs.add(key)
    # C3 may re-release a row from an older run. Account for its original load and wall once.
    # Explicitly supplied partial render attempts incurred model-to-export work even when
    # a retry regenerated every row. Allocation-only evidence never enters this collection.
    def native_input(stage):
        return tuple(stage.get(f) for f in ("stage_ref", "stage_sha256", "pipeline_sha256", "roster_sha256", "dataset_revision"))

    inputs = {native_input(by_key[key]) for key in refs}
    identified = {source for source in inputs if all(source)}
    partials = {key for key, stage in by_key.items() if stage.get("status") == "PARTIAL"
                and native_input(stage) in identified and any(row["status"] != "READY" for row in stage["rows"])}
    pending = list(refs | partials)
    visited = set()
    scheduled, completed, reused, originals = set(), set(), set(), set()
    wall = load = 0.0
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        if key not in by_key:
            return None, None, "Thiếu lượt PR5 gốc của hàng tái dùng"
        visited.add(key)
        stage = by_key[key]
        h = stage["hardware"]
        if stage.get("setup_s") is None or stage.get("pr5_worker_wall_s") is None:
            return None, None, "Thiếu thời gian nạp hoặc cấu hình PR5"
        if machine_keys != {pr5_machine(h)}:
            return None, None, "Phần cứng, runtime hoặc chính sách PR5/C2 khác nhau"
        for row in stage["rows"]:
            rid = row["row_id"]
            if ids.get(rid) != row["source_id"]:
                raise ValueError("PR5 includes an unregistered selector row")
            scheduled.add(rid)
            if row["status"] != "READY":
                continue
            completed.add(rid)
            if row["timing_ref"] != key[0]:
                original = (row["timing_ref"], row["latent"]["version"])
                reused.add((original, rid))
                pending.append(original)
            else:
                originals.add((key, rid))
        wall += seconds(seconds(stage["pr5_worker_wall_s"]) - seconds(stage["setup_s"]))
        if stage.get("model_load_s") is None:
            if key not in partials or any(row["status"] == "READY" for row in stage["rows"]):
                return None, None, "Thiếu thời gian nạp mô hình PR5"
            load = None
        elif load is not None:
            load += seconds(stage["model_load_s"])
    if not reused <= originals or by_key.keys() != visited:
        return None, None, "Cần xác định lượt PR5 gốc và chi phí của từng lượt cung cấp"
    if scheduled != ready or completed != ready:
        return None, None, "Phạm vi hàng của lượt đo PR5 và C2 khác nhau"
    return wall, load, ""


def chain_sources(runs, stages):
    """Identify only the supplied releases and the actual upstream input of each render."""
    stage_refs = {(s["ref"], s["version"]): s for s in stages}
    if len(stage_refs) != len(stages) or len({r["key"] for r in runs}) != len(runs):
        raise ValueError("Duplicate release in the supplied chain")
    pr5 = [dict(ref=s["ref"], version=s["version"], path="selector_pr5/manifest.json",
                sha256=s["file_sha256"], native_stage_ref=s.get("stage_ref"), native_stage_sha256=s.get("stage_sha256"),
                ready_rows=sum(r["status"] == "READY" for r in s["rows"]),
                worker_wall_s=s.get("pr5_worker_wall_s"), setup_s=s.get("setup_s"), model_load_s=s.get("model_load_s"),
                allocated_devices=s["hardware"].get("allocated_devices", []))
           for s in sorted(stages, key=lambda s: (s["ref"], s["version"]))]
    renders = []
    for run in sorted(runs, key=lambda r: r["key"]):
        loc = checked_locator(run["manifest"]["input_manifest"])
        source = stage_refs.get((loc["ref"], loc["version"]))
        if source is not None and (loc["path"] != "selector_pr5/manifest.json"
                                   or ("sha256" in loc and loc["sha256"] != source["file_sha256"])):
            raise ValueError("Render provenance differs from the supplied PR5 release")
        renders.append(dict(ref=run["key"][0], version=run["key"][1], path="selector/manifest.json",
                            sha256=run.get("manifest_sha256"), job_folder=run.get("job_folder"), input_manifest=loc))
    return dict(pr5=pr5, c2=renders)


def tables(ids, runs, stages, *, transport=None, quality_runs=None, quality_stages=None):
    run_keys = {r["key"] for r in runs}
    if len(run_keys) != len(runs) or len({(s["ref"], s["version"]) for s in stages}) != len(stages):
        raise ValueError("Duplicate timing release")
    quality_stages = stages if quality_stages is None else quality_stages
    quality_upstreams = {(s["ref"], s["version"]) for s in quality_stages}
    if quality_runs is None:
        quality_runs = [r for r in runs if identity(r["manifest"]["input_manifest"])[:2] in quality_upstreams]
    if any(identity(r["manifest"]["input_manifest"])[:2] not in quality_upstreams for r in quality_runs):
        raise ValueError("Supply the actual upstream version for each quality render")
    quality_sources = chain_sources(quality_runs, quality_stages)
    measured_sources = chain_sources(runs, stages)
    shared_pr5, source_clocks = shared_pr5_measurements(stages, ids)
    pr5_rows = bound_pr5_rows(runs, stages)
    measurements = defaultdict(dict)
    failures = defaultdict(list)
    timings = {m: [] for m in MODELS}
    reused = defaultdict(int)
    failure_counts = defaultdict(int)
    failed_child_wall = defaultdict(list)
    unknown_cost = defaultdict(bool)
    fresh_keys = set()
    for run in runs:
        m = run["manifest"]
        manifest_rows = {(r["separator"], r["row_id"]): r for r in m["rows"]}
        keys = set()
        for r in run["rows"]:
            model, rid = r["separator"], r["row_id"]
            k = (model, rid)
            entry = manifest_rows[k]
            if (model not in MODELS or ids.get(rid) != r["source_id"] or k in keys
                    or any(r[f] != entry[f] for f in ("source_id", "arm", "status", "reason"))):
                raise ValueError(f"Invalid timing key or inconsistent output for {k}")
            keys.add(k)
            if r["status"] != "READY":
                if r["status"] not in ("ERROR", "PENDING") or not r["reason"]:
                    raise ValueError(f"Missing failure reason for {k}")
                failures[k].append(r["reason"])
                failure_counts[model] += int(r["status"] == "ERROR")
                continue
            original = (r["measurement_ref"], int(r["measurement_version"]))
            if (original != (entry["measurement_ref"], entry["measurement_version"])
                    or (int(r["frames"]), int(r["sample_rate"])) != (FULL, RATE)):
                raise ValueError(f"Wrong native duration or measurement ref for {k}")
            if not entry["reused"]:
                if original != run["key"]:
                    raise ValueError(f"New row points to a different timing run for {k}")
                fresh_keys.add((original, model, rid))
            times = {name: seconds(r[name]) for name in FIELDS}
            if not math.isclose(times["inference_s"], times["separator_s"] + times["decoder_s"], abs_tol=1e-6):
                raise ValueError(f"Inference components differ for {k}")
            rec = (entry["audio"]["sha256"], original, times)
            saved = measurements[model].get(rid)
            if saved and (saved[0] != rec[0] or saved[1] == original and saved[2] != times):
                raise ValueError(f"Conflicting restored output or original timing for {k}")
            if not saved:
                measurements[model][rid] = rec
            reused[model] += int(entry["reused"])
        if keys != manifest_rows.keys() or len(m["rows"]) != len(keys):
            raise ValueError("Timing CSV and manifest cover different rows")
        for model in MODELS:
            arm = run["summary"].get(model, {})
            if arm.get("post_pr5_wall_s") is None:
                unknown_cost[model] = True
                if arm.get("failed_child_wall_s") is not None:
                    failed_child_wall[model].append(seconds(arm["failed_child_wall_s"]))
            else:
                timings[model].append((run, arm))

    summary, tracks = [], []
    configs = {model: {machine(run, arm) for run, arm in timings[model]} for model in MODELS}
    common = set.intersection(*(set(measurements[m]) for m in MODELS))
    for model in MODELS:
        observed = measurements[model]
        audio = len(observed) * FULL / RATE
        batches = timings[model]
        measured = bool(batches) and not unknown_cost[model] and all(
            (row[1], model, rid) in fresh_keys for rid, row in observed.items())
        post = sum(seconds(a["post_pr5_wall_s"]) for _, a in batches) if measured else None
        pr5, pr5_load, reason = paired_pr5(runs, stages, set(observed), configs[model], ids)
        if observed and not measured:
            reason = "Thiếu thời gian của lượt gốc hoặc lượt lỗi"
        joint = post + pr5 if post is not None and pr5 is not None else None
        complete = 0
        for sid in sorted(set(ids.values())):
            expected = [k for k in ids if ids[k] == sid]
            have = [k for k in expected if k in observed]
            complete += int(len(have) == len(expected))
            missing = {k: failures[model, k] or ["Chưa có đầu ra C2"] for k in expected if k not in observed}
            sums = {f: sum(observed[k][2][f] for k in have) if have else None for f in FIELDS}
            upstream = {k: pr5_rows[(observed[k][1], k)] for k in have if (observed[k][1], k) in pr5_rows}
            pr5_infer = sum(t[0] for t in upstream.values()) if upstream else None
            staged_infer = None
            if upstream and all(t[2] is not None and configs[model] == {t[2]} for t in upstream.values()):
                staged_infer = pr5_infer + sum(observed[k][2]["inference_s"] for k in upstream)
            shared_times = source_clocks.get(sid, {})
            shared_keys = {key[0] for key in shared_times}
            tracks.append(dict(separator=model, source_id=sid, ready_rows=len(have), planned_rows=len(expected),
                               audio_s=len(have)*FULL/RATE, **sums, paired_pr5_rows=len(upstream),
                               paired_pr5_audio_s=len(upstream)*FULL/RATE, paired_pr5_inference_s=pr5_infer,
                               paired_staged_inference_s=staged_infer,
                               shared_pr5_timed_rows=len(shared_keys), shared_pr5_timed_observations=len(shared_times),
                               shared_pr5_timed_audio_s=len(shared_keys)*FULL/RATE,
                               shared_pr5_inference_s=math.fsum(shared_times.values()) if shared_times else None,
                               pr5_timing_refs="|".join(sorted({t[1] for t in upstream.values()})),
                               missing_pr5_for_ready_rows="|".join(k for k in have if k not in upstream),
                               missing=json.dumps(missing, ensure_ascii=False)))
        same = len(configs[model]) == 1 and all(configs[other] == configs[model] for other in MODELS)
        hardware = [dict(zip(CONFIG_FIELDS, config)) for config in sorted(configs[model])]
        on_protocol = same and all(registered_machine(c) for c in configs[model])
        arm_settings = sorted({json.dumps(a["settings"], sort_keys=True) for _, a in batches})
        summary.append(dict(separator=model, planned_tracks=len(set(ids.values())), complete_tracks=complete,
            planned_rows=len(ids), ready_rows=len(observed), paired_rows=len(common), missing_rows=len(ids)-len(observed),
            error_observations=failure_counts[model], reused_observations=reused[model], native_audio_s=audio,
            failed_child_wall_s=sum(failed_child_wall[model]) if failed_child_wall[model] else None,
            separator_load_s=sum(seconds(a["separator_load_s"]) for _, a in batches) if measured else None,
            decoder_load_s=sum(seconds(a["decoder_load_s"]) for _, a in batches) if measured else None,
            post_pr5_wall_s=post, post_pr5_s_per_audio_s=post/audio if post is not None and audio else None,
            pr5_load_s=pr5_load, pr5_wall_from_load_s=pr5, full_direct_s=None,
            full_direct_s_per_audio_s=None, full_staged_s=joint,
            full_staged_s_per_audio_s=joint/audio if joint is not None and audio else None,
            same_hardware_across_arms=same if observed else None,
            protocol_hardware_and_batch=on_protocol if observed else None,
            hardware=json.dumps(hardware), separator_settings="|".join(arm_settings),
            weight_sha256="|".join(sorted({a["weight_sha256"] for _, a in batches})),
            c2_refs="|".join(f"{r}@{v}" for r,v in sorted(run_keys)),
            pr5_refs="|".join(sorted(f"{s['ref']}@{s['version']}" for s in stages)),
            time_note=reason or "Tổng thời gian hai chặng PR5 và phục hồi, gồm I/O trung gian"))
    comparable = (shared_pr5["shared_pr5_matches_registered_hardware"] is True and common == ids.keys()
                  and all(row["full_staged_s"] is not None
                  and row["protocol_hardware_and_batch"] for row in summary))
    for row in summary:
        row["complete_comparable_pipeline_timing"] = comparable
        row["quality_chain"] = json.dumps(quality_sources, sort_keys=True)
        row["measured_chain"] = json.dumps(measured_sources, sort_keys=True)
        row.update(shared_pr5)
        if shared_pr5["shared_pr5_matches_registered_hardware"] is False:
            row["time_note"] += ". Cấu hình PR5 thực tế khác cấu hình đăng ký."
        if transport is not None:
            row.update(transport)
    return summary, tracks


def write_timing(output, summary, tracks, history):
    history_bytes = (json.dumps(history, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    history_sha = hashlib.sha256(history_bytes).hexdigest()
    for row in summary:
        row["shared_pr5_cost_history"] = PR5_HISTORY
        row["shared_pr5_cost_history_sha256"] = history_sha
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        staged = Path(temp)
        (staged / PR5_HISTORY).write_bytes(history_bytes)
        for name, rows in (("selector_tracks.csv", tracks), ("selector_timing.csv", summary)):
            with (staged / name).open("w", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
        # Preserve issued evidence across retries. The arm table identifying the history is published last.
        directory = os.open(output, os.O_RDONLY)
        try:
            fcntl.flock(directory, fcntl.LOCK_EX)
            prior = output / PR5_HISTORY
            if prior.is_file():
                current = {(a["ref"], a["version"]): a for a in history["attempts"]}
                for old in json.loads(prior.read_bytes())["attempts"]:
                    key = old["ref"], old["version"]
                    for field in ("allocation_check", "pr5_manifest", "pending_manifest", "initial_manifest",
                                  "device_pair", "gate_child", "gate_spawn", "gate_parent"):
                        proof = old.get(field)
                        # Earlier exports called the same pinned bytes an initial manifest.
                        published_field = "pending_manifest" if field == "initial_manifest" else field
                        new = current.get(key, {}).get(published_field)
                        if proof and (not new or new["sha256"] != proof["sha256"]):
                            raise ValueError(f"Include previously published {key} {proof['path']} ({proof['sha256']})")
            arm_path = output / "selector_timing.csv"
            if arm_path.is_file():
                with arm_path.open(newline="") as stream:
                    previous_row = next(csv.DictReader(stream), {})
                previous_quality = json.loads(previous_row.get("quality_chain") or "{}").get("c2", [])
                current_quality = json.loads(summary[0].get("quality_chain") or "{}").get("c2", [])
                current_digests = {(job["ref"], job["version"]): job.get("sha256") for job in current_quality}
                for job in previous_quality:
                    key = job["ref"], job["version"]
                    if job.get("sha256") and current_digests.get(key) != job["sha256"]:
                        raise ValueError(f"Include previously published C2 quality render {key} ({job['sha256']})")
            for name in (PR5_HISTORY, "selector_tracks.csv", "selector_timing.csv"):
                (staged / name).replace(output / name)
        finally:
            os.close(directory)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--c2-job", type=Path, action="append", default=[], help="Measured C2 job directory, include all attempts")
    p.add_argument("--pr5-manifest", type=Path, action="append", help="C3 selector_pr5/manifest.json; default is the published v1")
    p.add_argument("--quality-c2-job", type=Path, action="append", help="C2 job used for quality if separate from timing")
    p.add_argument("--quality-pr5-manifest", type=Path, action="append", help="Actual quality upstream if different from the published v1")
    p.add_argument("--pr5-hardware-check", type=Path, action="append", default=[],
                   help="Additional shared selector_pr5/hardware_check.json; the C1-189 observation is included by default")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    ids = selector_ids()
    quality_stages = [load_pr5(d) for d in args.quality_pr5_manifest] if args.quality_pr5_manifest else [load_pr5()]
    stages = [load_pr5(d) for d in args.pr5_manifest] if args.pr5_manifest else quality_stages
    quality_runs = [load_c2(d) for d in args.quality_c2_job] if args.quality_c2_job else None
    runs = [load_c2(d) for d in args.c2_job]
    if not runs and not args.pr5_manifest and quality_runs:
        runs = quality_runs
    summary, tracks = tables(ids, runs, stages,
                             transport=shared_native_stage(ids), quality_runs=quality_runs, quality_stages=quality_stages)
    check_paths = set(args.pr5_hardware_check)
    for path in (args.pr5_manifest or []) + (args.quality_pr5_manifest or []):
        sibling = path.with_name("hardware_check.json")
        if sibling.is_file():
            check_paths.add(sibling)
    checks = [load_pr5_check()]
    pending_manifests = []
    device_pairs = []
    gate_children = []
    gate_spawns = []
    gate_parents = []
    for path in sorted(check_paths):
        check = load_pr5_check(path)
        checks.append(check)
        files = pr5_sibling_files(path, check)
        pair, pending = adjacent_pr5_evidence(path, check, files)
        if pair is not None:
            device_pairs.append(pair)
        if pending is not None:
            pending_manifests.append(pending)
        for name, records in (("gate_child.json", gate_children), ("gate_spawn.json", gate_spawns),
                              ("gate_parent.json", gate_parents)):
            if name in files:
                raw = files[name]
                trace = json.loads(raw)
                if (trace["ref"], trace["version"]) != (check["ref"], check["version"]):
                    raise ValueError(f"{name} and adjacent hardware check identify different releases")
                records.append(dict(trace, file_sha256=hashlib.sha256(raw).hexdigest()))
    history = pr5_attempt_history(ids, quality_stages, stages, checks, initial_manifests=pending_manifests,
                                  device_pairs=device_pairs, gate_children=gate_children, gate_spawns=gate_spawns,
                                  gate_parents=gate_parents)
    write_timing(args.output, summary, tracks, history)
