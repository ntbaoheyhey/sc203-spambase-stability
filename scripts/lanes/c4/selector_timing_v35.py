"""Summarize measured C2 selector times and join comparable C3 PR5 stages by release."""
import argparse
import ast
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess

from ext_blend_v35 import (FULL, RATE, SUPPORT, VAL_DESIGN, VAL_REVISION, VAL_ROSTER_PIN,
                           checked_locator, identity)

SELECTOR_SHA = "b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee"
C3_PIN = "1fc77928aeee11f7ab9227d76db22e6bcad6de48"
ROSTER_PATH = "outputs/lanes/c3/sonic_val_v35/selector24.json"
NATIVE_COMMIT = "cf3bdaa3af1fe3a742aa8d8eb45ce6cd9516f4cd"
NATIVE_PATH = "outputs/lanes/c3/sonic_val_v35/sc203-c3-v34-val-selector-stage24-r1/manifest.json"
NATIVE_SHA = "8320b6649132dd885a912b38e0f08c053f010ed45975a4fd4ef94f93496af662"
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
    manifest = json.loads((where / "manifest.json").read_bytes())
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
                manifest=manifest, rows=rows, pr5_rows=result.get("pr5_rows", {}))


def load_pr5(path):
    raw = path.read_bytes()
    m = json.loads(raw)
    if (m["role"] != "separator_selection" or m["design_commit"] != VAL_DESIGN
            or m["roster_sha256"] != SELECTOR_SHA or m["native_frames"] != FULL
            or m["sample_rate"] != RATE or m["scoring_support"] != [0, SUPPORT]):
        raise ValueError("Unexpected C3 PR5 population or timing support")
    return dict(m, file_sha256=hashlib.sha256(raw).hexdigest())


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


def bound_pr5_rows(runs, stages):
    """Bind row timings to the exact upstream manifest consumed by each C2 run."""
    by_key = {(s["ref"], s["version"]): s for s in stages}
    bound = {}
    for run in runs:
        loc = checked_locator(run["manifest"]["input_manifest"])
        src = by_key.get((loc["ref"], loc["version"]))
        if src is None or loc["path"] != "selector_pr5/manifest.json":
            continue
        if loc.get("sha256") and loc["sha256"] != src["file_sha256"]:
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
        return None, None, "Chưa đủ thời gian PR5 và C2 trên cùng hàng"
    used = {identity(checked_locator(r["manifest"]["input_manifest"])) for r in runs}
    if any(path != "selector_pr5/manifest.json" for _, _, path in used):
        return None, None, "Cần đối chiếu đường dẫn manifest PR5 mà C2 đã dùng"
    by_key = {(s["ref"], s["version"]): s for s in stages}
    refs = {(ref, version) for ref, version, _ in used}
    if not refs <= by_key.keys():
        return None, None, "Thiếu manifest PR5 theo ref/version của C2"
    # C3 may re-release a row from an older run. Account for its original load and wall once.
    pending = list(refs)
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
        if stage["model_load_s"] is None or stage["setup_s"] is None:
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
        load += seconds(stage["model_load_s"])
    if not reused <= originals or by_key.keys() != visited:
        return None, None, "Cần xác định lượt PR5 gốc và chi phí của từng lượt cung cấp"
    if scheduled != ready or completed != ready:
        return None, None, "Phạm vi hàng của lượt đo PR5 và C2 khác nhau"
    return wall, load, ""


def tables(ids, runs, stages, *, transport=None):
    run_keys = {r["key"] for r in runs}
    if len(run_keys) != len(runs) or len({(s["ref"], s["version"]) for s in stages}) != len(stages):
        raise ValueError("Duplicate timing release")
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
            tracks.append(dict(separator=model, source_id=sid, ready_rows=len(have), planned_rows=len(expected),
                               audio_s=len(have)*FULL/RATE, **sums, paired_pr5_rows=len(upstream),
                               paired_pr5_audio_s=len(upstream)*FULL/RATE, paired_pr5_inference_s=pr5_infer,
                               paired_staged_inference_s=staged_infer,
                               pr5_timing_refs="|".join(sorted({t[1] for t in upstream.values()})),
                               missing_pr5_for_ready_rows="|".join(k for k in have if k not in upstream),
                               missing=json.dumps(missing, ensure_ascii=False)))
        same = len(configs[model]) == 1 and all(configs[other] == configs[model] for other in MODELS)
        hardware = [dict(zip(CONFIG_FIELDS, config)) for config in sorted(configs[model])]
        on_protocol = (same and "T4" in hardware[0]["gpu"] and hardware[0]["allocated_gpus"] == 2
                       and hardware[0]["used_gpus"] == hardware[0]["batch_size"] == 1
                       and hardware[0]["device"] == "cuda:0" and hardware[0]["warmup_calls"] == 0
                       and hardware[0]["dtype"] == "float32" and hardware[0]["amp"] is False
                       and hardware[0]["tf32_matmul"] and hardware[0]["tf32_cudnn"])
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
            pr5_refs="|".join(f"{s['ref']}@{s['version']}" for s in stages),
            time_note=reason or "PR5 và C2 đo ở hai worker, tổng nối tiếp gồm I/O trung gian"))
    comparable = (common == ids.keys() and all(row["full_staged_s"] is not None
                  and row["protocol_hardware_and_batch"] for row in summary))
    for row in summary:
        row["complete_comparable_pipeline_timing"] = comparable
        if transport is not None:
            row.update(transport)
    return summary, tracks


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--c2-job", type=Path, action="append", default=[], help="C2 job directory, include all attempts")
    p.add_argument("--pr5-manifest", type=Path, action="append", default=[], help="C3 selector_pr5/manifest.json")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    ids = selector_ids()
    summary, tracks = tables(ids, [load_c2(d) for d in args.c2_job], [load_pr5(d) for d in args.pr5_manifest],
                             transport=shared_native_stage(ids))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("selector_timing.csv", summary), ("selector_tracks.csv", tracks)):
        dest = args.output / name
        with dest.with_suffix(".tmp").open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        dest.with_suffix(".tmp").replace(dest)
