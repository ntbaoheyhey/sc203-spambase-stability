"""Kaggle entry point for one frozen transfer shard or its DEV_FIT replay."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic


def ext_mount(inputs, ref):
    owner, slug = ref.split("/")
    for folder in (inputs / "notebooks" / owner / slug, inputs / slug):
        if folder.is_dir():
            return folder
    candidates = [p for p in inputs.glob("**/" + slug) if p.is_dir()]
    if len(candidates) != 1:
        raise ValueError("Cannot resolve one private mount for " + ref)
    return candidates[0]


def main_ext_hc1(spec, files):
    working = Path.cwd()
    inputs = working.parent / "input"
    if working.name != "working" or working.parent.name != "kaggle" or not inputs.is_dir():
        raise RuntimeError("Real inference requires the private Kaggle runtime")
    out = working / "hc1"
    out.mkdir(exist_ok=True)
    start = monotonic()
    stage = "runtime"
    try:
        with TemporaryDirectory() as temp:
            code = Path(temp)
            for name, body in files.items():
                dest = code / name
                if not dest.resolve().is_relative_to(code) or hashlib.sha256(body.encode()).hexdigest() != spec["embedded_hashes"][name]:
                    raise ValueError("Invalid packaged module " + name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(body)
            sys.path.insert(0, str(code))
            gpu_preflight()
            k0_wheel_runtime(spec)
            from iad.data import file_hash
            from iad.ext_render import ARM, CHECKPOINT, FrozenHC1, checked_file, render_rows
            from iad.train import VAE_CONFIG_SHA
            import torch

            def locate(name, expected):
                matches = [p for p in inputs.glob("**/" + name) if file_hash(p) == expected]
                if len(matches) != 1:
                    raise ValueError("Cannot locate one pinned " + name)
                return matches[0]

            install_vocal_runtime(spec["separator"], code, locate)
            stage = "inputs"
            roots = {ref: ext_mount(inputs, ref) for ref in spec["input_versions"]}
            checked_file(roots, spec["input_manifest"])
            previous = roots[spec["resume_ref"]] / "hc1" if spec.get("resume_ref") else None
            stage = "model"
            model = FrozenHC1(locate("iad-train/latest.pt", CHECKPOINT),
                              locate("runtime/vae/vae/config.json", VAE_CONFIG_SHA).parent)
            stage = "render"
            fixture = spec["split"] == "DEV_FIT"
            if fixture:
                # A fresh output directory forces reuse across two independent runs of the shard loop.
                previous = code / "interrupted"
                first, failures = render_rows(spec, roots, previous, model, reference_root=roots,
                                               rows=spec["rows"][:1])
                if failures or len(first) != 1:
                    raise RuntimeError("Fixture first row failed: " + repr(failures))
            complete, errors = render_rows(spec, roots, out, model, previous=previous, reference_root=roots)
            rows = {r["row_id"]: dict(row_id=r["row_id"], source_id=r["source_id"], arm=ARM, w=0.5,
                    status="READY", reason="", audio=dict(ref=spec["kernel_ref"], version=1,
                    path="hc1/" + r["path"], sha256=r["sha256"]), elapsed_s=r["elapsed_s"]) for r in complete}
            error_lookup = {error["row_id"]: error for error in errors}
            for r in spec["rows"]:
                if r["row_id"] in error_lookup:
                    failure = error_lookup[r["row_id"]]
                    rows[r["row_id"]] = dict(row_id=r["row_id"], source_id=r["source_id"], arm=ARM, w=0.5,
                        status="ERROR", audio=None, reason=failure["detail"], elapsed_s=failure["elapsed_s"])
            for r in spec.get("unavailable", []):
                rows[r["row_id"]] = dict(row_id=r["row_id"], source_id=r["source_id"], arm=ARM, w=0.5,
                                        status=r["status"], audio=None, reason=r["reason"])
            manifest = dict(design_commit=spec["design_commit"], shard_id=spec["shard_id"],
                input_manifest=spec["input_manifest"], status=spec["release_status"],
                rows=[rows[key] for key in sorted(rows)])
            (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
            reused = sum(r["reused"] for r in complete)
            fixture_ok = not fixture or (reused == 1 and all(
                not r[check]["above_one_lsb"] for r in complete for check in ("off_vs_s_float", "on_vs_frozen_render")))
            finished = not errors and not spec.get("unavailable") and fixture_ok and spec["release_status"] == "FINAL"
            result = dict(status="COMPLETE_HC1_RENDER" if finished else "PARTIAL_RENDER",
                split=spec["split"], n_registered=len(spec["rows"]) if fixture else 20,
                n_requested=len(rows), n_ready=len(complete),
                n_sources=len({r["source_id"] for r in complete}), reused=reused, failures=errors,
                upstream_unavailable=spec.get("unavailable", []), checks_passed=fixture_ok if fixture else None,
                checkpoint_sha256=CHECKPOINT, w=0.5, wall_s=monotonic()-start,
                allocated_gpus=torch.cuda.device_count(), gpu=torch.cuda.get_device_name(0), quality_metrics_computed=0,
                details=complete)
            (out / "result.json").write_text(json.dumps(result, indent=2))
            print(json.dumps({k: v for k, v in result.items() if k not in ("details","upstream_unavailable")}), flush=True)
    except Exception as error:
        (out / "result.json").write_text(json.dumps(dict(status="ERROR", stage=stage, error=repr(error),
                                  wall_s=monotonic()-start), indent=2))
        raise
