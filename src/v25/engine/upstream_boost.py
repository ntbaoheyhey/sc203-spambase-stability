"""
sonic_batch.py (v2) - chay SonicMaster tren NHIEU mau, tai model MOT LAN.

Logic suy luan (chunking, carry conditioning, crossfade) copy tu infer_single.py cua repo.
Khac biet so voi infer_single.py (deu la cong tac, co the tat):
  --skip_redundant_chunks : dung chia chunk khi mot chunk da cham het audio
  --vae_half              : VAE chay fp16
  --amp_fp16              : autocast fp16 quanh model.inference_flow
  --amp_keep_t5_fp32      : giu T5 (encode_text, encode_text_classifier_free) ngoai autocast
  --save_every K          : chi ghi file dau ra cho mau co chi so % K == 0 (tiet kiem o dia)
  dau ra duoc cat ve dung do dai audio vao; mau loi KHONG lam dung ca lan chay.

Log (jsonl, moi dong 1 JSON): type = load | sample | end. Chay lai cung lenh se bo qua
cac mau da ok trong log (resume).
"""
import argparse
import json
import os
import time
import traceback
from pathlib import Path

import soundfile as sf
import torch
import torchaudio
import yaml
from diffusers import AutoencoderOobleck
from safetensors.torch import load_file

from model import TangoFlux

HF_TOKEN = (
    os.getenv("HF_TOKEN")
    or os.getenv("HUGGINGFACE_TOKEN")
    or os.getenv("HUGGINGFACEHUB_API_TOKEN")
)


def tick():
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return time.perf_counter()


def lap(times, name, t0):
    t1 = tick()
    times[name] = times.get(name, 0.0) + (t1 - t0)
    return t1


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--ckpt", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--out_dir", required=True)
    p.add_argument("--log", required=True)
    p.add_argument("--config", default=str(Path(__file__).parent / "configs" / "tangoflux_config.yaml"))
    p.add_argument("--n", type=int, default=0, help="chi lam n mau dau (0 = tat ca)")
    p.add_argument("--steps", type=int, default=10)
    p.add_argument("--guidance", type=float, default=1.0)
    p.add_argument("--solver", default="Euler")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--fs", type=int, default=44100)
    p.add_argument("--chunk_duration", type=int, default=30)
    p.add_argument("--overlap_duration", type=int, default=10)
    p.add_argument("--vae_batch_size", type=int, default=10)
    p.add_argument("--skip_redundant_chunks", action="store_true")
    p.add_argument("--vae_half", action="store_true")
    p.add_argument("--amp_fp16", action="store_true")
    p.add_argument("--amp_keep_t5_fp32", action="store_true")
    p.add_argument("--no_trim", action="store_true")
    p.add_argument("--save_every", type=int, default=1)
    p.add_argument("--report_every", type=int, default=50)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--num_shards", type=int, default=1)
    return p.parse_args()


def load_everything(args, device):
    t = {}
    t0 = tick()
    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    model = TangoFlux(config=cfg["model"])  # co the tai T5 ben trong
    t0 = lap(t, "build_model(+T5)", t0)
    weights = load_file(str(args.ckpt))
    model.load_state_dict(weights, strict=False)
    t0 = lap(t, "read_checkpoint", t0)
    model.to(device).eval()
    for p_ in model.text_encoder.parameters():
        p_.requires_grad = False
    t0 = lap(t, "model_to_gpu", t0)
    vae = AutoencoderOobleck.from_pretrained(
        "stabilityai/stable-audio-open-1.0", subfolder="vae", token=HF_TOKEN
    ).to(device)
    vae.eval()
    if args.vae_half:
        vae.half()
    lap(t, "load_vae", t0)

    if args.amp_keep_t5_fp32:
        def wrap_fp32(fn):
            def wrapped(*a, **kw):
                with torch.autocast("cuda", enabled=False):
                    return fn(*a, **kw)
            return wrapped

        wrapped_names = []
        for name in ("encode_text", "encode_text_classifier_free"):
            if hasattr(model, name):
                setattr(model, name, wrap_fp32(getattr(model, name)))
                wrapped_names.append(name)
        print("[AMP] T5 giu ngoai autocast qua:", wrapped_names, flush=True)
    return model, vae, t


def make_chunks(audio, chunk_size, stride, skip_redundant):
    T = audio.shape[1]
    chunks, start = [], 0
    while start < T:
        end = min(start + chunk_size, T)
        ch = audio[:, start:end]
        if ch.shape[1] < chunk_size:
            ch = torch.nn.functional.pad(ch, (0, chunk_size - ch.shape[1]))
        chunks.append(ch)
        if skip_redundant and end >= T:
            break  # chunk nay da phu het audio, chunk tiep theo chi la phan chong lap
        start += stride
    return chunks


@torch.inference_mode()
def process_one(item, out_path, save, model, vae, args, device):
    times = {}
    t = tick()

    audio, sr = torchaudio.load(item["input"])
    if audio.shape[0] == 1:
        audio = audio.repeat(2, 1)
    elif audio.shape[0] > 2:
        audio = audio[:2, :]
    if sr != args.fs:
        audio = torchaudio.functional.resample(audio, sr, args.fs)
    audio = audio.to(device)
    T = audio.shape[1]
    fs = args.fs
    chunk_size = args.chunk_duration * fs
    overlap = args.overlap_duration * fs
    stride = chunk_size - overlap
    chunks = make_chunks(audio, chunk_size, stride, args.skip_redundant_chunks)
    chunk_tensor = torch.stack(chunks)
    t = lap(times, "1_load_audio+chunk", t)

    vdt = torch.float16 if args.vae_half else torch.float32
    lats = []
    for b in range(0, chunk_tensor.shape[0], args.vae_batch_size):
        z = vae.encode(chunk_tensor[b:b + args.vae_batch_size].to(vdt)).latent_dist.mode()
        lats.append(z.float())
    degraded = torch.cat(lats, dim=0)
    t = lap(times, "2_vae_encode", t)

    decoded, prev_cond = [], None
    n = degraded.shape[0]
    for i in range(n):
        z_in = degraded[i].unsqueeze(0).transpose(1, 2)
        t = tick()
        ctx = (torch.autocast("cuda", dtype=torch.float16)
               if args.amp_fp16 else torch.autocast("cuda", enabled=False))
        with ctx:
            res = model.inference_flow(
                z_in, item["prompt"],
                audiocond_latents=prev_cond,
                num_inference_steps=args.steps,
                timesteps=None,
                guidance_scale=args.guidance,
                duration=args.chunk_duration,
                seed=args.seed,
                disable_progress=True,
                num_samples_per_prompt=1,
                callback_on_step_end=None,
                solver=args.solver,
            )
        t = lap(times, "3_transformer_loop", t)

        wav = vae.decode(res.transpose(2, 1).to(vdt)).sample.float().cpu()
        wav = torch.clamp(wav, -1.0, 1.0)
        decoded.append(wav)
        t = lap(times, "4_vae_decode", t)

        if i < n - 1:  # chi can carry khi con chunk ke tiep
            last = wav[:, :, -overlap:].to(device)
            prev_cond = vae.encode(last.to(vdt)).latent_dist.mode().float().transpose(1, 2)
            t = lap(times, "5_carry_encode", t)

    final = decoded[0]
    for i in range(1, len(decoded)):
        prev = final[:, :, -overlap:]
        curr = decoded[i][:, :, :overlap]
        alpha = torch.linspace(1.0, 0.0, steps=overlap).view(1, 1, -1)
        blended = prev * alpha + curr * (1.0 - alpha)
        final = torch.cat([final[:, :, :-overlap], blended, decoded[i][:, :, overlap:]], dim=2)
    if not args.no_trim and final.shape[2] > T:
        final = final[:, :, :T]

    # dem gia tri NaN/Inf (KHONG am tham sua: chi ghi nhan, roi lam sach de file ghi duoc)
    times["nonfinite_values"] = int((~torch.isfinite(final)).sum())
    if save:
        clean = torch.nan_to_num(final, nan=0.0, posinf=0.0, neginf=0.0)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(out_path.as_posix(), clean.squeeze(0).numpy().T, fs, format="FLAC")
    t = lap(times, "6_stitch+save", t)

    times["n_chunks"] = n
    return times


def main():
    args = parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("device:", device, torch.cuda.get_device_name(0) if device == "cuda" else "", flush=True)
    print(vars(args), flush=True)

    items = [json.loads(l) for l in open(args.manifest) if l.strip()]
    if args.n:
        items = items[: args.n]
    mine = [(i, it) for i, it in enumerate(items) if i % args.num_shards == args.shard]

    # resume: bo qua mau da ok trong log
    done_inputs = set()
    if Path(args.log).exists():
        with open(args.log) as f:
            for l in f:
                try:
                    r = json.loads(l)
                except Exception:
                    continue
                if r.get("type") == "sample" and r.get("status") == "ok":
                    done_inputs.add(r["input"])
    log_f = open(args.log, "a")

    t_load0 = time.time()
    model, vae, load_t = load_everything(args, device)
    log_f.write(json.dumps({"type": "load", "shard": args.shard, "t": time.time(),
                            "load_s": time.time() - t_load0, "parts": load_t,
                            "n_mine": len(mine), "n_resume_skipped": len(done_inputs)}) + "\n")
    log_f.flush()
    print("tai model xong:", {k: round(v, 2) for k, v in load_t.items()}, flush=True)

    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    out_dir = Path(args.out_dir)
    n_done = n_err = n_bad = 0
    t_run = time.time()
    for idx, it in mine:
        if it["input"] in done_inputs:
            continue
        save = (idx % args.save_every == 0)
        out_path = out_dir / f"{Path(it['input']).stem}.flac"
        t0 = time.perf_counter()
        err = None
        try:
            times = process_one(it, out_path, save, model, vae, args, device)
            status = "ok"
        except Exception as e:  # mot mau loi khong duoc lam hong ca lan chay
            traceback.print_exc()
            times, status, err = {}, "error", repr(e)[:300]
            if device == "cuda":
                torch.cuda.empty_cache()
        total = time.perf_counter() - t0
        rec = {"type": "sample", "shard": args.shard, "idx": idx, "input": it["input"],
               "status": status, "t_end": time.time(), "total": total, "saved": bool(save and status == "ok")}
        rec.update(times)
        if err:
            rec["error"] = err
        log_f.write(json.dumps(rec) + "\n")
        log_f.flush()

        n_done += 1
        n_err += status == "error"
        n_bad += int(times.get("nonfinite_values", 0) > 0)
        if n_done % args.report_every == 0:
            el = time.time() - t_run
            print(f"[shard {args.shard}] {n_done}/{len(mine) - len(done_inputs)} mau | "
                  f"{el / 60:.1f} phut | {el / n_done:.2f} s/mau | loi={n_err} | nan={n_bad}", flush=True)

    end = {"type": "end", "shard": args.shard, "t": time.time(), "n_done": n_done,
           "n_err": n_err, "n_nonfinite_samples": n_bad}
    if device == "cuda":
        end["peak_alloc_gb"] = torch.cuda.max_memory_allocated() / 1024 ** 3
        end["peak_reserved_gb"] = torch.cuda.max_memory_reserved() / 1024 ** 3
    log_f.write(json.dumps(end) + "\n")
    log_f.close()
    print("XONG:", end, flush=True)


if __name__ == "__main__":
    main()