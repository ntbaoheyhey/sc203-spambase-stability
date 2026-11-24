"""Kaggle worker. CONFIG is embedded by the submission builder."""
import csv
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

START = time.time()
OUT = Path("/kaggle/working/v24_vocals")
OUT.mkdir(exist_ok=True)
os.environ["TORCH_HOME"] = "/tmp/sc203-demucs"
os.environ["MPLCONFIGDIR"] = "/tmp/sc203-mpl"

def dump(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

dump("status.json", {"status": "setup", "expected_sources": len(CONFIG["sources"])})
subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                "demucs==4.0.1", "soundfile==0.14.0"], check=True)

import numpy as np
import soundfile as sf
import torch
from demucs.pretrained import get_model
from demucs.apply import apply_model

random.seed(20261113)
np.random.seed(20261113)
torch.manual_seed(20261113)
torch.set_num_threads(2)
device = "cuda" if torch.cuda.is_available() else "cpu"
if CONFIG["require_gpu"]:
    assert device == "cuda", "Requested GPU is not available"
# Official Demucs 4.0.1 checkpoints serialize model classes. Only the model
# download/load uses this compatibility override for PyTorch >=2.6.
original_load = torch.load
def demucs_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return original_load(*args, **kwargs)
torch.load = demucs_load
try:
    model = get_model("htdemucs").to(device).eval()
finally:
    torch.load = original_load
assert model.samplerate == 44100 and model.audio_channels == 2
assert importlib.metadata.version("demucs") == "4.0.1"
environment = {"device": device, "gpu": torch.cuda.get_device_name(0) if device == "cuda" else None,
               "python": sys.version, "packages": {p: importlib.metadata.version(p)
               for p in ["demucs", "torch", "torchaudio", "numpy", "soundfile"]},
               "model": "htdemucs", "shifts": 0, "overlap": 0.25, "split": True,
               "seed": 20261113, "checkpoints": [
                   {"file": p.name, "bytes": p.stat().st_size, "sha256": sha(p)}
                   for p in Path(os.environ["TORCH_HOME"]).rglob("*.th")]}
dump("environment.json", environment)

def measures(vocal, mixture, sr):
    vocal = np.asarray(vocal, dtype=np.float64)
    mixture = np.asarray(mixture, dtype=np.float64)
    vr = np.sqrt(np.mean(vocal * vocal))
    mr = np.sqrt(np.mean(mixture * mixture))
    rel = float(20 * np.log10(max(vr, 1e-12) / max(mr, 1e-12)))
    n = int(round(sr * 0.1))
    frames = mixture.shape[-1] // n
    assert frames > 0
    vf = np.sqrt(np.mean(vocal[:, :frames*n].reshape(2, frames, n)**2, axis=(0, 2)))
    mf = np.sqrt(np.mean(mixture[:, :frames*n].reshape(2, frames, n)**2, axis=(0, 2)))
    active = float(np.mean((mf > 1e-8) & (vf >= 0.1 * mf)))
    label = "vocal" if rel >= -15 and active >= 0.30 else (
        "no_vocal" if rel <= -30 or active <= 0.05 else "ambiguous")
    return rel, active, label

# Numeric checks: known amplitude ratios and silence handling.
t = np.arange(44100) / 44100
synthetic = np.tile(np.sin(2*np.pi*220*t), (2, 1))
assert measures(synthetic*.2, synthetic, 44100)[2] == "vocal"
assert measures(synthetic*.01, synthetic, 44100)[2] == "no_vocal"
assert measures(synthetic*0, synthetic*0, 44100)[1:] == (0.0, "no_vocal")
index = {}
for path in Path("/kaggle/input").rglob("*.wav"):
    index.setdefault(path.name, []).append(path)
rows = []
(OUT / "stems").mkdir(exist_ok=True)
fields = ["source_id", "rel_db", "active_frac", "vocal_class", "clean_sha256",
          "clean_ref", "stems_file", "stems_sha256", "stems_bytes", "seconds"]
try:
    with (OUT / "vocal_labels.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for item in CONFIG["sources"]:
            begin = time.time()
            candidates = index.get(Path(item["file"]).name, [])
            candidates = [p for p in candidates if p.stat().st_size == item["bytes"]]
            matches = [p for p in candidates if sha(p) == item["sha256"]]
            assert matches, f"Missing verified clean waveform for {item['source_id']}"
            wave, sr = sf.read(matches[0], dtype="float32", always_2d=True)
            assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
            x = torch.from_numpy(wave.T.copy())
            mono = x.mean(0)
            mean, std = mono.mean(), mono.std().clamp_min(1e-8)
            with torch.inference_mode():
                separated = apply_model(model, ((x-mean)/std)[None].to(device),
                    device=device, shifts=0, split=True, overlap=0.25,
                    progress=False, num_workers=0)[0].cpu()
                separated = separated * std + mean
            vocal = separated[model.sources.index("vocals")].numpy()
            drums = separated[model.sources.index("drums")].numpy()
            rel, active, label = measures(vocal, x.numpy(), sr)
            stem_path = OUT / "stems" / (item["source_id"] + ".npz")
            np.savez_compressed(stem_path, vocals=vocal, drums=drums, sr=np.int32(sr))
            row = {"source_id": item["source_id"], "rel_db": rel, "active_frac": active,
                   "vocal_class": label, "clean_sha256": item["sha256"], "clean_ref": item["ref"],
                   "stems_file": str(stem_path.relative_to(OUT)), "stems_sha256": sha(stem_path),
                   "stems_bytes": stem_path.stat().st_size, "seconds": time.time()-begin}
            writer.writerow(row)
            stream.flush()
            rows.append(row)
            dump("status.json", {"status": "running", "completed": len(rows),
                                "expected_sources": len(CONFIG["sources"])})
            print("VOCAL_DONE", row["source_id"], label, round(rel, 3), round(active, 3),
                  len(rows), flush=True)
    summary = {"status": "complete", "sources": len(rows),
               "distribution": {label: sum(r["vocal_class"] == label for r in rows)
                                for label in ["vocal", "no_vocal", "ambiguous"]},
               "wall_seconds": time.time()-START, "gpu_hours": (time.time()-START)/3600 if device=="cuda" else 0,
               "cpu_hours": (time.time()-START)/3600 if device=="cpu" else 0,
               "labels_sha256": sha(OUT/"vocal_labels.csv"), "numeric_checks": 3}
    dump("summary.json", summary)
    dump("status.json", summary)
except BaseException as error:
    dump("failure.json", {"type": type(error).__name__, "message": str(error)[:1000],
                          "completed": len(rows), "wall_seconds": time.time()-START})
    raise
