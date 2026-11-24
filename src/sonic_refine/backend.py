"""Pinned upstream inference adapter. No backbone training, no target alignment."""

from pathlib import Path
import sys
import time
import numpy as np
import torch
import yaml
from .common import (
    ROOT,
    MODEL_REV,
    VAE_REV,
    TEXT_REV,
    sha,
    write_json,
    digest,
    read_json,
)

CHECKPOINT_SHA = "d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4"
NOOP_PROMPT = "Keep the audio unchanged."


def baseline_settings(steps=10, seed=0, amp=True, include_noop=True):
    from .common import source_digest, VENDOR_REV

    return {
        "model_revision": MODEL_REV,
        "vae_revision": VAE_REV,
        "text_revision": TEXT_REV,
        "vendor_revision": VENDOR_REV,
        "steps": steps,
        "guidance": 1.0,
        "solver": "Euler",
        "seed": seed,
        "amp": amp,
        "vae_precision": "float32",
        "text_precision": "float32",
        "snippet_seconds": 30,
        "evaluation_samples": 645 * 2048,
        "tail_policy": "common_prefix_at_fixed_vae_support_no_padding",
        "noop_prompt": NOOP_PROMPT,
        "source_sha256": source_digest(),
        "include_noop": include_noop,
    }


def prepare_assets(out):
    from .offline_assets import resolve_offline_assets

    offline = resolve_offline_assets()
    if offline is not None:
        if sha(offline["checkpoint"]) != CHECKPOINT_SHA:
            raise ValueError("SonicMaster checkpoint hash mismatch")
        write_json(Path(out) / "assets.json", offline)
        return offline
    from huggingface_hub import hf_hub_download, snapshot_download

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    # Fail early on required access before downloading multi-GB public weights.
    hf_hub_download(
        "stabilityai/stable-audio-open-1.0", "vae/config.json", revision=VAE_REV
    )
    checkpoint = hf_hub_download(
        "amaai-lab/SonicMaster", "model.safetensors", revision=MODEL_REV
    )
    if sha(checkpoint) != CHECKPOINT_SHA:
        raise ValueError("SonicMaster checkpoint hash mismatch")
    text = snapshot_download(
        "google/flan-t5-large",
        revision=TEXT_REV,
        allow_patterns=[
            "config.json",
            "model.safetensors",
            "tokenizer*",
            "special_tokens_map.json",
            "spiece.model",
        ],
    )
    vae = snapshot_download(
        "stabilityai/stable-audio-open-1.0", revision=VAE_REV, allow_patterns=["vae/*"]
    )
    paths = {
        "checkpoint": checkpoint,
        "text": text,
        "vae": vae,
        "model_revision": MODEL_REV,
        "text_revision": TEXT_REV,
        "vae_revision": VAE_REV,
    }
    write_json(out / "assets.json", paths)
    return paths


class SonicMaster:
    def __init__(
        self, assets, device="cuda:0", steps=10, guidance=1.0, seed=0, amp=True
    ):
        if not torch.cuda.is_available():
            raise RuntimeError("Real baseline requires CUDA; CPU fixtures are separate")
        torch.cuda.set_device(device)
        self.device = torch.device(device)
        self.steps = steps
        self.guidance = guidance
        self.seed = seed
        self.amp = amp
        self.paths = read_json(assets)
        if sha(self.paths["checkpoint"]) != CHECKPOINT_SHA:
            raise ValueError("Checkpoint changed")
        vendor = ROOT / "vendor/sonicmaster"
        sys.path.insert(0, str(vendor))
        from model import TangoFlux
        from safetensors.torch import load_file
        from diffusers import AutoencoderOobleck

        config = yaml.safe_load((vendor / "configs/tangoflux_config.yaml").read_text())[
            "model"
        ]
        self.model = TangoFlux(config=config, text_encoder_dir=self.paths["text"])
        weights = load_file(self.paths["checkpoint"])
        # Frozen text encoder weights may be deliberately absent in author checkpoint.
        # Only that exact prefix may be absent, and comes from separately pinned T5.
        missing, unexpected = self.model.load_state_dict(weights, strict=False)
        forbidden = [k for k in missing if not k.startswith("text_encoder.")]
        if forbidden or unexpected:
            raise ValueError(
                f"Checkpoint mismatch: missing={forbidden}, unexpected={unexpected}"
            )
        self.load_audit = {
            "missing_text_encoder_keys": missing,
            "unexpected_keys": unexpected,
            "checkpoint_sha256": CHECKPOINT_SHA,
        }
        del weights
        self.model.to(self.device).eval().requires_grad_(False)
        # T5 FP16 activations can overflow on T4. Keep text encoding FP32 even
        # when upstream inference_flow runs inside transformer autocast.
        original_encode_text = self.model.encode_text

        def encode_text_fp32(prompts):
            with torch.autocast("cuda", enabled=False):
                return original_encode_text(prompts)

        self.model.encode_text = encode_text_fp32
        self.vae = (
            AutoencoderOobleck.from_pretrained(
                self.paths["vae"], subfolder="vae", local_files_only=True
            )
            .to(self.device)
            .eval()
            .requires_grad_(False)
        )
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False

    @torch.inference_mode()
    def __call__(self, audio, prompt):
        if tuple(audio.shape) != (2, 30 * 44100):
            raise ValueError("Snippet protocol requires exactly stereo/30s")
        x = torch.as_tensor(audio, device=self.device).unsqueeze(0)
        torch.cuda.reset_peak_memory_stats(self.device)
        torch.cuda.synchronize(self.device)
        start = time.perf_counter()
        # VAE in FP32: avoids FP16 decoder overflows. Transformer autocast for T4.
        z = self.vae.encode(x).latent_dist.mode().transpose(1, 2)
        if z.shape[1] != self.model.audio_seq_len:
            raise ValueError(f"Unexpected VAE latent length {z.shape}")
        with torch.autocast("cuda", dtype=torch.float16, enabled=self.amp):
            encoded, mask = self.model.encode_text([prompt])
            embedding = (encoded * mask.unsqueeze(-1)).sum(1) / mask.sum(
                1, keepdim=True
            )
            pred = self.model.inference_flow(
                z,
                prompt,
                audiocond_latents=None,
                num_inference_steps=self.steps,
                guidance_scale=self.guidance,
                duration=30,
                seed=self.seed,
                disable_progress=True,
                solver="Euler",
            )
        y = self.vae.decode(pred.float().transpose(1, 2)).sample[0]
        roundtrip = self.vae.decode(z.float().transpose(1, 2)).sample[0]
        # Oobleck floors each downsample stage: 30 s -> 645 latents ->
        # 1,320,960 decoded samples. Score/train every method on that same prefix.
        n = self.model.audio_seq_len * self.vae.hop_length
        if n != 645 * 2048 or y.shape[-1] != n or roundtrip.shape[-1] != n:
            raise ValueError(
                "Unexpected VAE decoded support; do not pad/align from target"
            )
        y = y[..., :n].clamp(-1, 1).float().cpu().numpy()
        rt = roundtrip[..., :n].clamp(-1, 1).float().cpu().numpy()
        emb = embedding[0].float().cpu().numpy()
        if not all(np.isfinite(v).all() for v in (y, rt, emb)):
            raise ValueError("Nonfinite baseline output")
        torch.cuda.synchronize(self.device)
        seconds = time.perf_counter() - start
        return (
            y,
            emb,
            rt,
            {
                "seconds": seconds,
                "rtf": seconds / 30,
                "peak_cuda_bytes": torch.cuda.max_memory_allocated(self.device),
            },
        )


def cache_rows(
    rows,
    audio_root,
    cache_root,
    assets,
    device="cuda:0",
    steps=10,
    seed=0,
    amp=True,
    include_noop=True,
):
    from .data import load_audio

    cache_root = Path(cache_root)
    cache_root.mkdir(parents=True, exist_ok=True)
    settings = baseline_settings(steps, seed, amp, include_noop)
    model = None
    for i, r in enumerate(rows):
        out = cache_root / r["id"]
        out.mkdir(exist_ok=True)
        receipt = out / "cache.json"
        audio_dir = Path(audio_root) / r["id"]
        identity = {
            "row": r,
            "settings": settings,
            "input_sha": sha(audio_dir / "input.flac"),
            "target_sha": sha(audio_dir / "target.flac"),
        }
        if receipt.exists():
            rec = read_json(receipt)
            if rec["identity_sha256"] != digest(identity):
                raise ValueError(
                    "Cache configuration changed; use new output directory"
                )
            if all(sha(out / p) == h for p, h in rec["files"].items()):
                continue
            raise ValueError("Corrupt baseline cache")
        if model is None:
            model = SonicMaster(assets, device, steps=steps, seed=seed, amp=amp)
        x = load_audio(audio_dir / "input.flac")
        y, embedding, rt, timing = model(x, r["prompt"])
        outputs = {"baseline.npy": y, "prompt.npy": embedding, "roundtrip.npy": rt}
        noop_timing = None
        if include_noop:
            clean = load_audio(audio_dir / "target.flac")
            ny, ne, _, noop_timing = model(clean, NOOP_PROMPT)
            outputs.update({"noop_baseline.npy": ny, "noop_prompt.npy": ne})
        for name, array in outputs.items():
            p = out / name
            temp = p.with_suffix(".tmp")
            with temp.open("wb") as f:
                np.save(f, array, allow_pickle=False)
            temp.replace(p)
        write_json(
            receipt,
            {
                "identity_sha256": digest(identity),
                "identity": identity,
                "timing": timing,
                "noop_timing": noop_timing,
                "checkpoint_load": model.load_audit,
                "files": {n: sha(out / n) for n in outputs},
            },
        )
        print(
            f"{device}: cached {i + 1}/{len(rows)} {r['id']}, {timing['seconds']:.1f}s",
            flush=True,
        )
