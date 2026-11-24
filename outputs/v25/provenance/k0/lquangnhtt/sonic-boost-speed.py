# CELL 2
import json

# ===== CẤU HÌNH =====
QUICK_TEST = False          # True: 64 mẫu để kiểm tra notebook chạy suôn | False: chạy đủ 3264 mẫu
EXISTING_MANIFEST = ""     # nếu nhóm đã có manifest riêng: đường dẫn .jsonl (mỗi dòng có "input" và "prompt")
SPLIT_FILTER = None        # chỉ cho chế độ tải từ HF, ví dụ "test". CẢNH BÁO: lọc có thể phải đọc rất nhiều dòng
# ====================

cfg = {
    "QUICK_TEST": QUICK_TEST,
    "N_SAMPLES": 64 if QUICK_TEST else 3264,
    "MILESTONE": 10 if QUICK_TEST else 100,
    "EXISTING_MANIFEST": EXISTING_MANIFEST,
    "SPLIT_FILTER": SPLIT_FILTER,
    "SAVE_EVERY": 25,
}
json.dump(cfg, open("/kaggle/working/run_config.json", "w"))
print(cfg)

# CELL 4
import shutil, subprocess, sys
print("Python:", sys.version.split()[0])
print(subprocess.run(["nvidia-smi", "--query-gpu=index,name,memory.total", "--format=csv"],
                     capture_output=True, text=True).stdout)
for d in ["/kaggle/working", "/tmp"]:
    u = shutil.disk_usage(d)
    print(f"{d}: trống {u.free/1e9:.0f} GB / tổng {u.total/1e9:.0f} GB")
print("Cần thấy 2 dòng Tesla T4. Audio đầu vào (khoảng 10+ GB) sẽ nằm ở /tmp, nên /tmp nên còn trống >= 25 GB.")

# CELL 6
import os, re, subprocess, sys
from kaggle_secrets import UserSecretsClient

os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")

def sh(cmd):
    print("$", cmd)
    return subprocess.run(cmd, shell=True, text=True, capture_output=True)

# 1) repo
os.chdir("/kaggle/working")
if not os.path.isdir("SonicMaster"):
    r = sh("git clone --depth 1 https://github.com/AMAAI-Lab/SonicMaster.git")
    print(r.stdout[-300:], r.stderr[-300:])
os.chdir("/kaggle/working/SonicMaster")

# 2) thư viện: bỏ phần ghim phiên bản và bỏ torch/torchaudio/torchvision (Kaggle đã có sẵn)
names = []
for line in open("requirements_sonic.txt"):
    line = line.strip()
    if not line or line.startswith(("#", "-")):
        continue
    if "://" in line or " @ " in line:
        print("Bỏ qua dòng đặc biệt (cài tay nếu cần):", line)
        continue
    m = re.match(r"^([A-Za-z0-9_.\-]+(\[[^\]]+\])?)", line)
    if m and m.group(1).split("[")[0].lower() not in ("torch", "torchaudio", "torchvision"):
        names.append(m.group(1))
open("req_unpinned.txt", "w").write("\n".join(names) + "\n")
print("Sẽ cài", len(names), "gói:", names)

r = sh("pip install -q -r req_unpinned.txt")
if r.returncode != 0:
    print("Cài cả cụm bị lỗi, thử từng gói một...")
    failed = []
    for n in names:
        if sh(f"pip install -q '{n}'").returncode != 0:
            failed.append(n)
    print("Gói lỗi:", failed)
else:
    print("pip OK. (Cảnh báo xung đột numpy/opencv/jax... trong log pip có thể bỏ qua.)")

# 3) từ đây KHÔNG import thư viện nặng trong kernel: tải checkpoint + kiểm tra VAE bằng tiến trình con
code_dl = """
import os
from huggingface_hub import [REDACTED]
ckpt = [REDACTED]("amaai-lab/SonicMaster", "model.safetensors", local_dir="/tmp/sonic_weights")
print("Checkpoint:", ckpt, round(os.path.getsize(ckpt) / 1e9, 2), "GB")
try:
    p = [REDACTED]("stabilityai/stable-audio-open-1.0", "vae/config.json")
    print("VAE OK:", p)
except Exception as e:
    print("KHÔNG truy cập được VAE:", repr(e)[:300])
    print("-> Đã đồng ý điều khoản stable-audio-open-1.0 chưa? Secret HF_TOKEN đã bật cho notebook này chưa?")
"""
r = subprocess.run([sys.executable, "-c", code_dl], capture_output=True, text=True)
print(r.stdout)
print(r.stderr[-600:] if r.returncode != 0 else "")
assert r.returncode == 0 and "VAE OK" in r.stdout, "Tải checkpoint/kiểm tra VAE thất bại: xem thông báo ở trên"

# CELL 8
%%writefile /kaggle/working/SonicMaster/sonic_batch.py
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

# CELL 10
%%writefile /kaggle/working/prepare_manifest.py
"""Tạo manifest cho lần chạy. Chạy như một tiến trình riêng: python prepare_manifest.py '<json cấu hình>'"""
import json
import os
import sys
import time
from pathlib import Path


def log(*a):
    print(*a, flush=True)


job = json.loads(sys.argv[1])
N = int(job["N"])
EXISTING = job.get("existing_manifest") or ""
SPLIT_FILTER = job.get("split_filter")
DATA_DIR = Path(job["data_dir"])
MAN = Path(job["manifest"])

if EXISTING:
    rows = [json.loads(l) for l in open(EXISTING) if l.strip()]
    assert rows, "manifest rỗng"
    missing = [k for k in ("input", "prompt") if k not in rows[0]]
    assert not missing, f"Dòng đầu thiếu khóa {missing}; các khóa hiện có: {list(rows[0].keys())}"
    rows = rows[:N]
    log(f"Dùng manifest có sẵn: {EXISTING} ({len(rows)} mẫu)")
else:
    from datasets import load_dataset, Audio

    REPO_ID = "amaai-lab/SonicMasterDataset"
    cols = ["id", "meta", "input_flac"]
    try:
        ds = load_dataset(REPO_ID, split="train", streaming=True, columns=cols)
        log("Dùng columns= (chỉ tải các cột cần thiết)")
    except Exception as e:
        log("Không dùng được columns= (", repr(e)[:120], ") -> dùng select_columns (có thể chậm hơn)")
        ds = load_dataset(REPO_ID, split="train", streaming=True).select_columns(cols)
    ds = ds.cast_column("input_flac", Audio(decode=False))

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows, nbytes, scanned, t0 = [], 0, 0, time.time()
    step = 200 if N >= 400 else 16
    for ex in ds:
        scanned += 1
        meta = json.loads(ex["meta"])
        if SPLIT_FILTER and meta.get("split") != SPLIT_FILTER:
            if scanned % 2000 == 0:
                log(f"  đã quét {scanned} dòng, giữ {len(rows)} ({time.time() - t0:.0f}s)")
            continue
        b = ex["input_flac"]["bytes"]
        p = DATA_DIR / f"{ex['id']}.flac"
        p.write_bytes(b)
        nbytes += len(b)
        prompt = meta.get("prompt") or meta.get("alt_prompt") or "Improve the audio"
        if isinstance(prompt, list):
            prompt = prompt[0]
        rows.append({"input": str(p), "prompt": str(prompt), "id": ex["id"], "split": meta.get("split")})
        if len(rows) % step == 0:
            el = time.time() - t0
            log(f"  {len(rows)}/{N} mẫu | {nbytes / 1e9:.2f} GB | {el:.0f}s | {nbytes / 1e6 / max(el, 1e-6):.1f} MB/s")
        if len(rows) >= N:
            break

bad = [r["input"] for r in rows[:50] if not os.path.exists(r["input"])]
assert not bad, f"Không thấy file: {bad[:3]}"
stems = [Path(r["input"]).stem for r in rows]
if len(set(stems)) != len(stems):
    log("CẢNH BÁO: có tên file trùng nhau; file đầu ra sẽ ghi đè lên nhau.")
MAN.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
total_gb = sum(os.path.getsize(r["input"]) for r in rows if os.path.exists(r["input"])) / 1e9
log(f"Manifest: {len(rows)} mẫu -> {MAN} | audio đầu vào {total_gb:.1f} GB")
log("Ví dụ:", rows[0])
if len(rows) != N:
    log(f"LƯU Ý: số mẫu ({len(rows)}) khác N ({N}).")

# CELL 11
import json, os, subprocess, sys

cfg = json.load(open("/kaggle/working/run_config.json"))
job = {"N": cfg["N_SAMPLES"], "existing_manifest": cfg["EXISTING_MANIFEST"],
       "split_filter": cfg["SPLIT_FILTER"], "data_dir": "/tmp/sonic_data/inputs",
       "manifest": "/kaggle/working/manifest_run.jsonl"}
p = subprocess.Popen([sys.executable, "/kaggle/working/prepare_manifest.py", json.dumps(job)],
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
for line in p.stdout:
    print(line, end="")
rc = p.wait()
assert rc == 0, "prepare_manifest.py lỗi: xem log ở trên"
n = sum(1 for l in open(job["manifest"]) if l.strip())
print(f"\nManifest sẵn sàng: {n} mẫu")
assert n > 0

# CELL 13
import json, os, shutil, subprocess, sys
from pathlib import Path
from kaggle_secrets import UserSecretsClient

os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")
REPO = "/kaggle/working/SonicMaster"
CK   = "/tmp/sonic_weights/model.safetensors"
MAN  = "/kaggle/working/manifest_run.jsonl"
SM_OUT, SM_LOG = "/kaggle/working/smoke_out", "/kaggle/working/smoke_log.jsonl"
shutil.rmtree(SM_OUT, ignore_errors=True)
if os.path.exists(SM_LOG):
    os.remove(SM_LOG)

def audio_duration(path):
    # chạy trong tiến trình con để kernel không phải import soundfile/numpy
    r = subprocess.run([sys.executable, "-c", "import soundfile as sf, sys; print(sf.info(sys.argv[1]).duration)", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return float("nan")

cmd = [sys.executable, "sonic_batch.py", "--ckpt", CK, "--manifest", MAN, "--n", "8",
       "--out_dir", SM_OUT, "--log", SM_LOG, "--save_every", "1",
       "--skip_redundant_chunks", "--vae_half", "--amp_fp16", "--amp_keep_t5_fp32"]
r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
lines = [l for l in (r.stdout + r.stderr).splitlines() if "txt_ids" not in l and "img_ids" not in l]
print("\n".join(lines[-12:]))
print("mã thoát:", r.returncode)
assert r.returncode == 0, "Smoke test lỗi: xem log ở trên"

rows = [json.loads(l) for l in open(SM_LOG)]
samples = [x for x in rows if x.get("type") == "sample"]
print(f"\n{'mẫu':<26}{'trạng thái':<11}{'tổng(s)':>8}{'NaN/Inf':>9}{'dài vào(s)':>12}{'dài ra(s)':>11}")
for x in samples:
    outp = Path(SM_OUT) / (Path(x["input"]).stem + ".flac")
    di = audio_duration(x["input"])
    do = audio_duration(str(outp)) if outp.exists() else float("nan")
    print(f"{Path(x['input']).stem:<26}{x['status']:<11}{x['total']:>8.2f}{x.get('nonfinite_values', -1):>9}{di:>12.1f}{do:>11.1f}")
assert samples and all(x["status"] == "ok" for x in samples), "Có mẫu lỗi trong smoke test"
print("\nKỳ vọng: trạng thái ok, NaN/Inf = 0, dài ra = dài vào. Mẫu đầu chậm hơn vì khởi động CUDA.")

# CELL 15
import os, sys, time, json, shutil, subprocess
from pathlib import Path
from kaggle_secrets import UserSecretsClient

os.environ["HF_TOKEN"] = UserSecretsClient().get_secret("HF_TOKEN")

# ===== CẤU HÌNH =====
REPO  = "/kaggle/working/SonicMaster"
CK    = "/tmp/sonic_weights/model.safetensors"
MAN   = "/kaggle/working/manifest_run.jsonl"
OUT   = "/kaggle/working/out_final"
LOGS  = [f"/kaggle/working/final_log_gpu{g}.jsonl" for g in (0, 1)]
RUNTX = [f"/kaggle/working/final_run_gpu{g}.txt" for g in (0, 1)]
FLAGS = ["--skip_redundant_chunks"]
         # , "--vae_half", "--amp_fp16", "--amp_keep_t5_fp32"]
CFG = json.load(open("/kaggle/working/run_config.json"))
SAVE_EVERY = CFG["SAVE_EVERY"]    # chỉ ghi file đầu ra cho 1 trong mỗi K mẫu (tiết kiệm ổ đĩa), mọi mẫu vẫn được xử lý đầy đủ
MILESTONE  = CFG["MILESTONE"]
POLL_S     = 30
RESET      = True
# ====================

def fmt(sec):
    sec = int(max(sec, 0)); h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return f"{h}h{m:02d}m{s:02d}s" if h else f"{m}m{s:02d}s"

def read_rows(min_t=0.0):
    rows = []
    for p in LOGS:
        if not os.path.exists(p):
            continue
        with open(p) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except Exception:
                    continue          # dòng đang được ghi dở
                if r.get("type") == "sample" and r["t_end"] >= min_t:
                    rows.append(r)
    rows.sort(key=lambda r: r["t_end"])
    return rows

def new_milestones(rows, t0, printed):
    out = []
    for k in range(1, len(rows) // MILESTONE + 1):
        if k in printed:
            continue
        printed.add(k)
        t_k = rows[k * MILESTONE - 1]["t_end"]
        t_prev = rows[(k - 1) * MILESTONE - 1]["t_end"] if k > 1 else t0
        dt = t_k - t_prev
        out.append(f"★ MỐC {k * MILESTONE:>5} mẫu | tích lũy {fmt(t_k - t0):>9} | "
                   f"{MILESTONE} mẫu vừa xong: {fmt(dt):>8} ({dt / MILESTONE:.2f} s/mẫu hiệu dụng)")
    return out

def progress_line(rows_new, n_all, n_total, t0):
    el = time.time() - t0
    n = len(rows_new)
    if n >= 3:
        w = rows_new[-min(200, n):]
        eff = (w[-1]["t_end"] - w[0]["t_end"]) / (len(w) - 1)      # s/mẫu hiệu dụng (cả 2 GPU), cửa sổ 200 mẫu gần nhất
        eta = fmt((n_total - n_all) * eff)
        return f"[{fmt(el):>9}] {n_all}/{n_total} ({100 * n_all / n_total:.1f}%) | {eff:.2f} s/mẫu hiệu dụng | còn khoảng {eta}"
    return f"[{fmt(el):>9}] {n_all}/{n_total} (đang khởi động/tải model...)"

if RESET:
    for p in LOGS + RUNTX:
        if os.path.exists(p):
            os.remove(p)
    shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)

n_total = sum(1 for l in open(MAN) if l.strip())
t_launch = time.time()
Path("/kaggle/working/t_launch.txt").write_text(str(t_launch))
print(f"Khởi chạy {n_total} mẫu trên 2 GPU | cờ: {' '.join(FLAGS)} | save_every={SAVE_EVERY}")

procs, files = [], []
for g in (0, 1):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(g))
    cmd = [sys.executable, "sonic_batch.py", "--ckpt", CK, "--manifest", MAN, "--n", "0",
           "--out_dir", OUT, "--log", LOGS[g], "--shard", str(g), "--num_shards", "2",
           "--save_every", str(SAVE_EVERY)] + FLAGS
    f = open(RUNTX[g], "w"); files.append(f)
    procs.append(subprocess.Popen(cmd, cwd=REPO, env=env, stdout=f, stderr=subprocess.STDOUT))
    print(f"  GPU {g}: PID {procs[-1].pid}")

printed, warned = set(), False
try:
    while True:
        time.sleep(POLL_S)
        rows_all = read_rows()
        rows_new = [r for r in rows_all if r["t_end"] >= t_launch]
        for line in new_milestones(rows_new, t_launch, printed):
            print(line, flush=True)
        print(progress_line(rows_new, len(rows_all), n_total, t_launch), flush=True)
        alive = [p.poll() is None for p in procs]
        if not any(alive):
            break
        if not all(alive) and not warned:
            warned = True
            print("CHÚ Ý: một tiến trình đã dừng sớm. Xem file", RUNTX, "để biết lỗi.")
except KeyboardInterrupt:
    for p in procs:
        p.terminate()
    print("Đã dừng. Để tiếp tục: đặt RESET = False rồi chạy lại cell này.")
finally:
    for f in files:
        f.close()

rows_all = read_rows()
rows_new = [r for r in rows_all if r["t_end"] >= t_launch]
for line in new_milestones(rows_new, t_launch, printed):
    print(line)
print("\nmã thoát:", [p.returncode for p in procs])
print(f"Xử lý {len(rows_all)}/{n_total} mẫu | tổng thời gian {fmt(time.time() - t_launch)}")
for g, p in enumerate(procs):
    if p.returncode not in (0, None):
        print(f"\n--- GPU {g} lỗi, 15 dòng cuối của {RUNTX[g]} ---")
        print("\n".join([l for l in open(RUNTX[g]).read().splitlines() if 'txt_ids' not in l and 'img_ids' not in l][-15:]))
print("\nChạy Cell 7 để xem báo cáo chi tiết.")

# CELL 17
import json, os, statistics as st, subprocess, sys
from pathlib import Path

def audio_duration(path):
    # chạy trong tiến trình con để kernel không phải import soundfile/numpy
    r = subprocess.run([sys.executable, "-c", "import soundfile as sf, sys; print(sf.info(sys.argv[1]).duration)", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return float("nan")

LOGS = [f"/kaggle/working/final_log_gpu{g}.jsonl" for g in (0, 1)]
OUT  = "/kaggle/working/out_final"
MILESTONE   = json.load(open("/kaggle/working/run_config.json"))["MILESTONE"]
SKIP_WARMUP = 3     # bỏ 3 mẫu đầu của mỗi GPU khi tính trung bình từng giai đoạn

def fmt(sec):
    sec = int(max(sec, 0)); h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return f"{h}h{m:02d}m{s:02d}s" if h else f"{m}m{s:02d}s"

t_launch = float(Path("/kaggle/working/t_launch.txt").read_text())
by_shard, ends = {}, []
for g, p in enumerate(LOGS):
    rs = []
    if os.path.exists(p):
        for line in open(p):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("type") == "sample" and r["t_end"] >= t_launch:
                rs.append(r)
            elif r.get("type") == "end" and r["t"] >= t_launch:
                ends.append(r)
    by_shard[g] = rs
allrows = sorted((r for rs in by_shard.values() for r in rs), key=lambda r: r["t_end"])
assert allrows, "Chưa có mẫu nào trong log."

N = len(allrows)
ok  = [r for r in allrows if r["status"] == "ok"]
err = [r for r in allrows if r["status"] != "ok"]
bad = [r for r in ok if r.get("nonfinite_values", 0) > 0]
wall = allrows[-1]["t_end"] - t_launch

print("=" * 70)
print(f"Số mẫu xử lý : {N}  (ok: {len(ok)}, lỗi: {len(err)}, có NaN/Inf: {len(bad)})")
print(f"Tổng thời gian (từ lúc khởi chạy, đã gồm tải model): {fmt(wall)} = {wall/3600:.2f} giờ")
print(f"Thông lượng  : {N / wall:.3f} mẫu/s  ->  {wall / N:.2f} s/mẫu hiệu dụng (cả 2 GPU)")
for g, rs in by_shard.items():
    o = [r for r in rs if r["status"] == "ok"]
    if o:
        print(f"  GPU {g}: {len(o)} mẫu ok, trung bình {st.mean(r['total'] for r in o):.2f} s/mẫu (mỗi GPU)")
for e in ends:
    if "peak_alloc_gb" in e:
        print(f"  GPU {e['shard']}: VRAM đỉnh allocated {e['peak_alloc_gb']:.2f} GB | reserved {e['peak_reserved_gb']:.2f} GB")
if err:
    print("\nVí dụ lỗi:", [(Path(r['input']).stem, r.get('error')) for r in err[:3]])
if bad:
    print("\nCẢNH BÁO: các mẫu có NaN/Inf (đã được làm sạch về 0 khi ghi file):", [Path(r['input']).stem for r in bad[:5]])

print("\n--- Thời gian trung bình từng giai đoạn (mỗi mẫu, bỏ khởi động) ---")
pool = []
for rs in by_shard.values():
    pool += [r for r in rs if r["status"] == "ok"][SKIP_WARMUP:]
for k in ["1_load_audio+chunk", "2_vae_encode", "3_transformer_loop", "4_vae_decode", "5_carry_encode", "6_stitch+save", "total"]:
    vals = [r[k] for r in pool if k in r]
    if vals:
        print(f"{k:<22}{st.mean(vals):7.2f}s   (trung vị {st.median(vals):.2f}s)")

print("\n--- Bảng mốc (cả 2 GPU gộp lại) ---")
print(f"{'mốc':>7} | {'tích lũy':>10} | {'100 mẫu vừa xong':>17} | {'s/mẫu hiệu dụng':>16}")
prev = t_launch
for k in range(1, N // MILESTONE + 1):
    t_k = allrows[k * MILESTONE - 1]["t_end"]
    print(f"{k * MILESTONE:>7} | {fmt(t_k - t_launch):>10} | {fmt(t_k - prev):>17} | {(t_k - prev) / MILESTONE:>16.2f}")
    prev = t_k
print(f"{N:>7} | {fmt(wall):>10} | (mốc cuối)")

print("\n--- So sánh với các cấu hình trước (ước tính cho cùng số mẫu, 1 tiến trình) ---")
BASELINES = [
    ("Báo cáo nhóm: chạy riêng từng file", 60.7),
    ("Đo ở Cell 7 cũ: mỗi lệnh riêng, 10 bước", 31.4),
    ("Giữ model, 2 chunk, FP32", 10.31),
    ("Giữ model, 1 chunk, FP32", 5.08),
    ("Giữ model, 1 chunk, VAE FP16", 2.65),
]
print(f"{'cấu hình':<44}{'s/mẫu':>7}{'giờ cho N mẫu':>16}")
for name, s in BASELINES:
    print(f"{name:<44}{s:>7.2f}{N * s / 3600:>16.2f}")
print(f"{'THỰC ĐO lần này (2 GPU, gồm tải model)':<44}{wall / N:>7.2f}{wall / 3600:>16.2f}")
print(f"\nTăng tốc so với 60.7 s/file của báo cáo: {60.7 * N / wall:.1f}x | so với 10.31 s (giữ model, 2 chunk, FP32): {10.31 * N / wall:.1f}x")
print("Lưu ý: các dòng baseline đến từ những lần đo khác nhau (mẫu khác nhau, số mẫu ít), chỉ mang tính tham chiếu.")

print("\n--- Kiểm tra nhanh các file đầu ra đã lưu ---")
saved = [r for r in ok if r.get("saved")]
print(f"Đã lưu {len(saved)} file đầu ra (theo SAVE_EVERY).")
for r in saved[:5]:
    outp = Path(OUT) / (Path(r["input"]).stem + ".flac")
    if outp.exists():
        print(f"  {outp.name}: vào {audio_duration(r['input']):.1f}s -> ra {audio_duration(str(outp)):.1f}s")
print("Hãy nghe thử vài file trong", OUT, "trước khi dùng kết quả cho báo cáo.")

# CELL 19
import json, os
from pathlib import Path

cfg  = json.load(open("/kaggle/working/run_config.json"))
MAN  = "/kaggle/working/manifest_run.jsonl"
OUT  = "/kaggle/working/out_final"
LOGS = [f"/kaggle/working/final_log_gpu{g}.jsonl" for g in (0, 1)]
RUNTX = [f"/kaggle/working/final_run_gpu{g}.txt" for g in (0, 1)]
t_launch = float(Path("/kaggle/working/t_launch.txt").read_text())

n_manifest = sum(1 for l in open(MAN) if l.strip())
rows, ends, per_shard = [], [], {0: 0, 1: 0}
for g, p in enumerate(LOGS):
    if not os.path.exists(p):
        continue
    for line in open(p):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("type") == "sample" and r["t_end"] >= t_launch:
            rows.append(r); per_shard[g] += 1
        elif r.get("type") == "end" and r["t"] >= t_launch:
            ends.append(r)

n_err = sum(1 for r in rows if r["status"] != "ok")
n_bad = sum(1 for r in rows if r["status"] == "ok" and r.get("nonfinite_values", 0) > 0)
n_saved_expected = len([i for i in range(n_manifest) if i % cfg["SAVE_EVERY"] == 0])
n_saved = len(list(Path(OUT).glob("*.flac"))) if os.path.isdir(OUT) else 0
tb_files = [Path(p).name for p in RUNTX if os.path.exists(p) and "Traceback" in open(p).read()]

checks = [
    (f"Số mẫu trong log = số mẫu trong manifest ({len(rows)}/{n_manifest})", len(rows) == n_manifest),
    (f"Cả 2 GPU kết thúc bình thường (bản ghi 'end': {len(ends)}/2)", len(ends) == 2),
    (f"Không có mẫu lỗi (lỗi: {n_err})", n_err == 0),
    (f"Không có mẫu NaN/Inf (mẫu có NaN: {n_bad})", n_bad == 0),
    (f"Số file đầu ra đã lưu đúng dự kiến ({n_saved}/{n_saved_expected})", n_saved == n_saved_expected),
    (f"Hai GPU chia tải đều (GPU0: {per_shard[0]}, GPU1: {per_shard[1]})", abs(per_shard[0] - per_shard[1]) <= 2),
    (f"Không có 'Traceback' trong log chạy ({tb_files if tb_files else 'sạch'})", not tb_files),
]
print(f"Chế độ: {'QUICK_TEST (64 mẫu)' if cfg['QUICK_TEST'] else 'đủ 3264 mẫu'}\n")
for text, ok in checks:
    print("✅" if ok else "❌", text)
if all(ok for _, ok in checks):
    print("\nTẤT CẢ ĐẠT.", "Đặt QUICK_TEST = False ở Cell 0 rồi Save & Run All (Commit)." if cfg["QUICK_TEST"] else "Lần chạy đầy đủ hợp lệ.")
else:
    print("\nCó mục chưa đạt: xem file log chạy:", RUNTX, "và dòng 'error' trong", LOGS)
