import argparse
import multiprocessing as mp
from pathlib import Path
import time
from .common import (
    read_json,
    read_jsonl,
    write_json,
    run_record,
    environment,
    ROOT,
    sha,
)


def baseline_worker(rows, audio, cache, assets, gpu, amp):
    from .backend import cache_rows

    cache_rows(rows, audio, cache, assets, device=f"cuda:{gpu}", amp=amp)


def main():
    p = argparse.ArgumentParser(description="SC203 SonicMaster Kaggle campaign")
    p.add_argument(
        "command",
        choices=[
            "preflight",
            "assets",
            "download",
            "calibrate",
            "baseline",
            "train",
            "evaluate",
            "lock",
            "final",
        ],
    )
    p.add_argument("--root", default="/kaggle/working/sc203_run")
    p.add_argument("--manifest", default=str(ROOT / "configs/kaggle/manifest.jsonl"))
    p.add_argument("--config", default=str(ROOT / "configs/kaggle/refiner.json"))
    p.add_argument("--audio")
    p.add_argument("--cache")
    p.add_argument("--assets")
    p.add_argument("--out")
    p.add_argument("--checkpoint")
    p.add_argument("--no-preservation")
    p.add_argument("--validation-summary")
    p.add_argument("--lock")
    p.add_argument("--checkpoints-json")
    p.add_argument("--gpus", type=int, default=2)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--max-transfer-gb", type=float, default=20)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--fp32", action="store_true")
    p.add_argument(
        "--ablation", choices=["none", "no_preservation", "no_prompt"], default="none"
    )
    p.add_argument("--steps", type=int)
    p.add_argument("--seed", type=int)
    args = p.parse_args()
    root = Path(args.root)
    root.mkdir(parents=True, exist_ok=True)
    audio = Path(args.audio) if args.audio else root / "audio"
    cache = Path(args.cache) if args.cache else root / "cache"
    assets = Path(args.assets) if args.assets else root / "assets/assets.json"
    out = Path(args.out) if args.out else root / args.command
    rows = read_jsonl(args.manifest)
    if args.command == "preflight":
        import torch

        env = environment()
        env["manifest_sha256"] = sha(args.manifest)
        import shutil

        # Conservative estimate, not a measured byte count. Includes all test rows,
        # three float32 stereo caches, compressed pairs, ZIP duplication and assets.
        archive_estimate = (
            len(rows) * (3 * 2 * 30 * 44100 * 4 + 16_000_000) + 200_000_000
        )
        free = shutil.disk_usage(root).free
        env["storage"] = {
            "free_bytes": free,
            "export_upper_estimate_bytes": archive_estimate,
            "peak_estimate_bytes": 2 * archive_estimate + 12_000_000_000,
            "estimate_only": True,
        }
        write_json(out / "environment.json", env)
        if free < 2 * archive_estimate + 12_000_000_000:
            raise RuntimeError(
                "Insufficient estimated temporary disk; inspect preflight/environment.json before download"
            )
        if not torch.cuda.is_available():
            raise RuntimeError("Enable GPU T4 x2 in Kaggle Notebook Settings")
        if torch.cuda.device_count() < args.gpus:
            raise RuntimeError("Requested more GPUs than visible")
        from .offline_assets import resolve_offline_assets

        offline = resolve_offline_assets()
        if offline is None:
            # Check gated config only; no model checkpoint download.
            from huggingface_hub import hf_hub_download
            from .common import VAE_REV

            hf_hub_download(
                "stabilityai/stable-audio-open-1.0", "vae/config.json", revision=VAE_REV
            )
            env["asset_access"] = "huggingface"
        else:
            env["asset_access"] = "verified_private_input"
            env["offline_manifest_sha256"] = offline["offline_manifest_sha256"]
        write_json(out / "environment.json", env)
        print("CUDA and model access checks passed; model VRAM still requires calibration")
        return
    if args.command == "assets":
        from .backend import prepare_assets

        prepare_assets(root / "assets")
        print("Pinned model, VAE and text encoder ready")
        return
    if args.command == "download":
        from .data import extract

        with run_record(
            root / "events" / f"download-{time.time_ns()}", "download", vars(args)
        ):
            extract(args.manifest, audio, max_transfer_gb=args.max_transfer_gb)
        return
    if args.command in {"calibrate", "baseline"}:
        import torch

        dev = [r for r in rows if r["split"] in {"train", "validation"}]
        if args.command == "calibrate":
            dev = sorted(
                [r for r in dev if r["split"] == "validation"], key=lambda r: r["id"]
            )[:2]
            baseline_worker(dev, str(audio), str(cache), str(assets), 0, not args.fp32)
            timings = [read_json(cache / r["id"] / "cache.json") for r in dev]
            seconds = sum(
                r["timing"]["seconds"] + r["noop_timing"]["seconds"] for r in timings
            ) / len(timings)
            peak = max(r["timing"]["peak_cuda_bytes"] for r in timings)
            total_dev = sum(r["split"] != "test" for r in rows)
            receipt = {
                "calibration_rows": [r["id"] for r in dev],
                "manifest_sha256": sha(args.manifest),
                "seconds_per_pair_with_noop": seconds,
                "max_allocated_bytes": peak,
                "projected_development_wall_hours": seconds
                * total_dev
                / (min(args.gpus, 2) * 3600),
                "projection_is_estimate": True,
                "amp": not args.fp32,
            }
            write_json(root / "calibration.json", receipt)
            print(receipt)
            return
        calibration = read_json(root / "calibration.json")
        if calibration["manifest_sha256"] != sha(args.manifest) or calibration[
            "amp"
        ] != (not args.fp32):
            raise ValueError("Calibration config mismatch")
        if not 1 <= args.gpus <= torch.cuda.device_count():
            raise ValueError("Unavailable GPU count")
        processes = []
        ctx = mp.get_context("spawn")
        with run_record(
            root / "events" / f"baseline-{time.time_ns()}", "baseline", vars(args)
        ):
            for gpu in range(args.gpus):
                proc = ctx.Process(
                    target=baseline_worker,
                    args=(
                        dev[gpu :: args.gpus],
                        str(audio),
                        str(cache),
                        str(assets),
                        gpu,
                        not args.fp32,
                    ),
                )
                proc.start()
                processes.append(proc)
            for proc in processes:
                proc.join()
            if any(proc.exitcode for proc in processes):
                raise RuntimeError(
                    "Baseline worker failed; preserve logs and resume same cache"
                )
        return
    if args.command == "train":
        from .train import train

        cfg = read_json(args.config)
        if args.steps:
            cfg["steps"] = args.steps
        if args.seed is not None:
            cfg["seed"] = args.seed
        if args.ablation == "no_preservation":
            cfg["identity_weight"] = 0.0
        if args.ablation == "no_prompt":
            cfg["head"]["conditioning"] = False
        with run_record(
            root / "events" / f"train-{time.time_ns()}",
            "train",
            {"args": vars(args), "resolved_config": cfg},
        ):
            train(
                args.manifest, audio, cache, out, cfg, args.device, resume=args.resume
            )
        return
    checkpoints = read_json(args.checkpoints_json) if args.checkpoints_json else {}
    if args.checkpoint:
        checkpoints["refiner"] = args.checkpoint
    if args.no_preservation:
        checkpoints["no_preservation"] = args.no_preservation
    if args.command == "evaluate":
        from .evaluate import evaluate

        with run_record(
            root / "events" / f"evaluate-{time.time_ns()}", "evaluate", vars(args)
        ):
            evaluate(args.manifest, audio, cache, out, checkpoints, device=args.device)
        return
    if args.command == "lock":
        from .final import create_lock

        if not args.validation_summary:
            p.error("--validation-summary is required")
        create_lock(args.manifest, args.validation_summary, checkpoints, out)
        print("Final configuration locked; no test audio read")
        return
    if args.command == "final":
        if not args.lock:
            p.error("--lock is required")
        from .final import open_test
        from .data import extract
        from .backend import cache_rows
        from .evaluate import evaluate, final_statistics, multiseed_statistics
        from .backend import baseline_settings

        lock = open_test(
            args.lock,
            args.manifest,
            root,
            checkpoints,
            baseline_settings(amp=not args.fp32),
        )
        with run_record(
            root / "events" / f"final-{time.time_ns()}", "final", vars(args)
        ):
            extract(
                args.manifest,
                audio,
                splits=("test",),
                max_transfer_gb=args.max_transfer_gb,
                final_lock=lock,
            )
            cache_rows(
                [r for r in rows if r["split"] == "test"],
                audio,
                cache,
                assets,
                device=args.device,
                amp=not args.fp32,
            )
            alpha = float(lock["scalar_blend"].split("_")[1])
            evaluate(
                args.manifest,
                audio,
                cache,
                out,
                checkpoints,
                split="test",
                device=args.device,
                alphas=(alpha,),
                final_lock=lock,
            )
            write_json(
                out / "statistics.json",
                final_statistics(out / "scores.jsonl", blend=lock["scalar_blend"]),
            )
            write_json(
                out / "multiseed-statistics.json",
                multiseed_statistics(out / "scores.jsonl", lock["scalar_blend"]),
            )
        return


if __name__ == "__main__":
    main()
