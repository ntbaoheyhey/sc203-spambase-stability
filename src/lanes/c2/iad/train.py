"""Kaggle-only training entry point shared with C4 DFT0."""
from __future__ import annotations
import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import random
import signal
import time
import torch
from diffusers import AutoencoderOobleck
from .model import IADDecoder
from .conditioning import SOURCES, validate_condition
from .round2 import Round2Inputs
from .data import load_manifest, file_hash
from .checkpoint import load_checkpoint, save_checkpoint

VAE_CONFIG_SHA = "858b6cce27aa1b2d1e8d331734d2d9690d9ea1dad2fb1e6bd23ee67a61058ad9"
VAE_WEIGHTS_SHA = "2131cdb52020b2473707465449d8bdb4f6cca61c93150a947baca02bc58ffd7b"


def load_vae(directory, device):
    directory = Path(directory)
    for filename, expected in [("config.json", VAE_CONFIG_SHA),
                               ("diffusion_pytorch_model.safetensors", VAE_WEIGHTS_SHA)]:
        if file_hash(directory/filename) != expected:
            raise ValueError("Pinned Oobleck asset changed: " + filename)
    return AutoencoderOobleck.from_pretrained(str(directory), local_files_only=True).to(device).eval()


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True)
    p.add_argument("--manifest-sha256", required=True)
    p.add_argument("--split-lock-sha256", required=True)
    p.add_argument("--data-root", required=True)
    p.add_argument("--vae-dir", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--code-commit", required=True)
    p.add_argument("--no-x", action="store_true")
    p.add_argument("--x-source", choices=SOURCES, default="x")
    p.add_argument("--prompt-mode", choices=("off","labels","null"), default="off")
    p.add_argument("--no-prompt", dest="prompt_mode", action="store_const", const="null")
    p.add_argument("--vocal-mode", choices=("off","stem","null"), default="off")
    p.add_argument("--no-vocal", dest="vocal_mode", action="store_const", const="null")
    p.add_argument("--latent-source", choices=["oracle", "sonic"], required=True)
    p.add_argument("--latent-contract-sha256")
    p.add_argument("--feature-weight", type=float, default=0.0)
    p.add_argument("--critic-state")
    p.add_argument("--critic-sha256")
    p.add_argument("--steps", type=int, default=200)
    p.add_argument("--frames", type=int, default=96)
    p.add_argument("--halo-frames", type=int, default=16)
    p.add_argument("--width", type=int, default=32)
    p.add_argument("--accumulation", type=int, default=4)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--seed", type=int, default=20333)
    p.add_argument("--precision", choices=["fp32", "fp16"], default="fp32")
    p.add_argument("--gradient-checkpointing", action="store_true")
    p.add_argument("--disable-cudnn", action="store_true")
    p.add_argument("--save-every", type=int, default=50)
    p.add_argument("--session-seconds", type=int, default=3600)
    p.add_argument("--run-gpu-hours", type=float, required=True)
    p.add_argument("--resume")
    p.add_argument("--resume-sha256")
    p.add_argument("--require-sources", type=int)
    p.add_argument("--probe-sources", type=int, default=8)
    return p.parse_args()


@torch.no_grad()
def evaluate_probes(model, objective, data, probes, latent_source, no_x, halo_frames, device, conditioner=None):
    """A fixed source-level TRAIN diagnostic, never a DEV_FIT quality score."""
    rows = []
    was_training = model.training
    model.eval()
    try:
        for coord in probes:
            row = next(r for r in data.by_source[coord["source_id"]]
                       if r["variant_id"] == coord["variant_id"])
            chunk = {"chunk_index": coord["chunk_index"]} if "chunk_index" in coord else {}
            values = data.crop(row, start=coord["start_sample"], frames=coord["frames"],
                               latent_source=latent_source, no_x=no_x, **chunk)
            c, x, z = [None if v is None else v.unsqueeze(0).to(device) for v in values]
            if z is None:
                z = model.encode_clean(c)
            extras = conditioner.for_coordinate(coord) if conditioner else {}
            y = model(z, x, **extras)
            halo = halo_frames*model.hop
            center = slice(halo, -halo if halo else None)
            loss, parts = objective(y[..., center], c[..., center])
            if not torch.isfinite(loss):
                raise FloatingPointError("Nonfinite fixed-probe objective")
            rows.append(dict(**coord, loss=float(loss), **{k: float(v) for k,v in parts.items()}))
    finally:
        model.train(was_training)
    return dict(n_sources=len(rows), mean_loss=sum(r["loss"] for r in rows)/len(rows), rows=rows,
                scope="Fixed TRAIN windows; not held-out quality or generalization")


def train(args):
    x_source = getattr(args, "x_source", "x")
    validate_condition(x_source, args.latent_source, args.no_x, training=True)
    prompt_mode, vocal_mode = getattr(args, "prompt_mode", "off"), getattr(args, "vocal_mode", "off")
    if (prompt_mode != 'off' or vocal_mode != 'off') and (args.latent_source != 'sonic' or x_source != 'x'):
        raise ValueError('Round-two ablations use original X and practical Sonic latents')
    if not (Path("/")/"kaggle"/"working").is_dir() or not torch.cuda.is_available():
        raise RuntimeError("Scientific training runs only on Kaggle CUDA")
    if not 0 < args.session_seconds <= 11*3600 or not 0 < args.run_gpu_hours <= 100:
        raise ValueError("Bound session and run budget before launch")
    if args.frames <= 2*args.halo_frames or args.halo_frames < 0:
        raise ValueError("Scored interior must have positive support")
    if min(args.steps, args.accumulation, args.save_every, args.lr, args.probe_sources) <= 0:
        raise ValueError("Positive steps, accumulation, save interval and learning rate required")
    if bool(args.resume) != bool(args.resume_sha256):
        raise ValueError("Resume needs both file and SHA256")
    started = time.monotonic()
    torch.manual_seed(args.seed); random.seed(args.seed)
    # C1 canonical PR5 recipe: FP32/no autocast with both TF32 flags enabled.
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.enabled = not args.disable_cudnn
    data = load_manifest(args.manifest, args.manifest_sha256, "POOL_TRAIN", args.data_root,
                         latent_source=args.latent_source,
                         split_lock_sha256=args.split_lock_sha256,
                         contract_sha256=getattr(args, "latent_contract_sha256", None), x_source=x_source)
    if args.require_sources is not None and len(data.sources) != args.require_sources:
        raise ValueError("Smoke source count differs from declared eight-source panel")
    device = torch.device("cuda:0")
    model = IADDecoder(load_vae(args.vae_dir, device), width=args.width, no_x=args.no_x,
                       gradient_checkpointing=args.gradient_checkpointing,
                       prompt_mode=prompt_mode, vocal_mode=vocal_mode).to(device).train()
    conditioner = Round2Inputs(model, data, device) if model.extended else None
    from .feature_matching import load_objective
    objective = load_objective(args).to(device)
    optimizer = torch.optim.AdamW(model.trainable_parameters(), lr=args.lr, weight_decay=0.0)
    scaler = torch.amp.GradScaler("cuda", enabled=args.precision == "fp16")
    recipe = {k: v for k, v in vars(args).items() if k not in {
        "resume", "resume_sha256", "output", "data_root", "vae_dir", "manifest", "session_seconds", "critic_state"}}
    for key, mode in [('prompt_mode',prompt_mode), ('vocal_mode',vocal_mode)]:
        if mode == 'off':
            recipe.pop(key, None)
    if not getattr(args, 'feature_weight', 0):
        recipe.pop('feature_weight', None)
        recipe.pop('critic_sha256', None)
    if x_source == "x":
        recipe.pop("x_source", None)  # Existing X checkpoints predate this option.
    recipe.update(vae_config_sha256=VAE_CONFIG_SHA, vae_weights_sha256=VAE_WEIGHTS_SHA,
                  architecture=model.architecture(), torch_version=torch.__version__,
                  cuda_version=torch.version.cuda, cudnn_version=torch.backends.cudnn.version(),
                  gpu_model=torch.cuda.get_device_name(0),
                  tf32_matmul=torch.backends.cuda.matmul.allow_tf32,
                  tf32_cudnn=torch.backends.cudnn.allow_tf32,
                  loss={"wave_l1": 1.0, "mrstft": 1.0, "fft_sizes": [512,1024,2048]})
    step, previous_seconds = 0, 0.0
    progress = {}
    if args.resume:
        step, previous_seconds = load_checkpoint(args.resume, model, optimizer, scaler,
                                                  recipe=recipe, expected_sha256=args.resume_sha256,
                                                  progress=progress)
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    (out/"recipe.json").write_text(json.dumps(recipe, indent=2)+"\n")
    stop = [False]
    def request_stop(signum, frame):
        stop[0] = True
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, request_stop)
    # Allocated GPU count, including an unused second T4, is charged conservatively.
    allocated_gpus = torch.cuda.device_count()
    history = []
    halo = args.halo_frames * model.hop
    remaining = args.run_gpu_hours*3600/allocated_gpus - previous_seconds
    if remaining <= 0:
        raise RuntimeError("Run budget exhausted; no automatic extension")
    deadline_seconds = min(args.session_seconds, remaining)
    checkpoint_path = out/"latest.pt"
    probes = data.fixed_probes(args.seed, args.frames, args.probe_sources)
    if step and (progress.get("probes") != probes or "initial_probe" not in progress):
        raise ValueError("Resume lacks the original fixed-probe baseline")
    if not step:
        progress.update(probes=probes, initial_probe=evaluate_probes(
            model, objective, data, probes, args.latent_source, args.no_x, args.halo_frames, device, conditioner))
    (out/"probe_before.json").write_text(json.dumps(progress["initial_probe"], indent=2)+"\n")
    save_checkpoint(checkpoint_path, model, optimizer, scaler, recipe=recipe, step=step,
                    elapsed_seconds=previous_seconds+time.monotonic()-started, progress=progress)
    with (out/"train.jsonl").open("a", buffering=1) as log:
        while step < args.steps:
            # Leave 120 seconds for a checkpoint and output finalization.
            if stop[0] or time.monotonic()-started >= max(0, deadline_seconds-120):
                break
            optimizer.zero_grad(set_to_none=True)
            accumulated = 0.0
            coordinates = []
            for micro in range(args.accumulation):
                values, coord = data.sample(args.seed, step*args.accumulation+micro,
                                            frames=args.frames, latent_source=args.latent_source,
                                            no_x=args.no_x)
                c, x, z = [None if v is None else v.unsqueeze(0).to(device) for v in values]
                # Oracle latents use deterministic full-precision mode, never posterior samples.
                if z is None:
                    z = model.encode_clean(c)
                context = torch.autocast("cuda", dtype=torch.float16) if args.precision == "fp16" else nullcontext()
                with context:
                    extras = conditioner.for_coordinate(coord) if conditioner else {}
                    y = model(z, x, **extras)
                center = slice(halo, -halo if halo else None)
                loss, parts = objective(y[..., center], c[..., center])
                if not torch.isfinite(loss):
                    raise FloatingPointError("Nonfinite objective; preserve latest checkpoint and diagnose")
                scaler.scale(loss/args.accumulation).backward()
                accumulated += float(loss.detach())/args.accumulation
                coordinates.append(coord)
            scaler.unscale_(optimizer)
            norm = torch.nn.utils.clip_grad_norm_(list(model.trainable_parameters()), 1.0,
                                                  error_if_nonfinite=True)
            scaler.step(optimizer); scaler.update()
            step += 1
            row = dict(step=step, loss=accumulated, grad_norm=float(norm), samples=coordinates,
                       seconds=previous_seconds+time.monotonic()-started)
            log.write(json.dumps(row)+"\n"); history.append(accumulated)
            if step % args.save_every == 0 or step == args.steps:
                save_checkpoint(checkpoint_path, model, optimizer, scaler, recipe=recipe,
                                step=step, elapsed_seconds=previous_seconds+time.monotonic()-started,
                                progress=progress)
        save_checkpoint(checkpoint_path, model, optimizer, scaler, recipe=recipe, step=step,
                        elapsed_seconds=previous_seconds+time.monotonic()-started, progress=progress)
    final_probe = None
    if step == args.steps:
        final_probe = evaluate_probes(model, objective, data, probes, args.latent_source,
                                     args.no_x, args.halo_frames, device, conditioner)
        (out/"probe_after.json").write_text(json.dumps(final_probe, indent=2)+"\n")
    result = dict(status="COMPLETE" if step == args.steps else "RESUME_REQUIRED", step=step,
                  sources=len(data.sources), checkpoint_sha256=file_hash(checkpoint_path),
                  architecture=model.architecture(), latent_source=args.latent_source,
                  no_x=args.no_x, x_source=x_source, elapsed_training_seconds=previous_seconds+time.monotonic()-started,
                  allocated_gpus=allocated_gpus,
                  max_cuda_memory_bytes=torch.cuda.max_memory_allocated(),
                  scientific_quality_evaluated=False,
                  fixed_probe_before=progress["initial_probe"], fixed_probe_after=final_probe,
                  fixed_probe_loss_decreased=(final_probe["mean_loss"] < progress["initial_probe"]["mean_loss"]
                                             if final_probe else None),
                  recent_loss_first10=sum(history[:10])/len(history[:10]) if history else None,
                  recent_loss_last10=sum(history[-10:])/len(history[-10:]) if history else None)
    (out/"result.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result), flush=True)
    return result


if __name__ == "__main__":
    train(arguments())
