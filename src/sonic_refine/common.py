from __future__ import annotations
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import time
import traceback
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
DATASET = "amaai-lab/SonicMasterDataset"
DATA_REV = "04cc0dd51ff748b41373308d9ee152796c840233"
MODEL_REV = "93c7fa73c4dd446c9e656af34524b5f6a416afda"
VAE_REV = "f21265c1e2710b3bd2386596943f0007f55f802e"
TEXT_REV = "0613663d0d48ea86ba8cb3d7a44f0f65dc596a2a"
VENDOR_REV = "ab32b2d456e461b6bbc188d666caf2eabefa2f31"


def canonical(obj):
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    )


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + f".{os.getpid()}.tmp")
    with temp.open("w") as f:
        f.write(canonical(obj) + "\n")
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)


def read_json(path):
    return json.loads(Path(path).read_text())


def read_jsonl(path):
    return [
        json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()
    ]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as f:
        for r in rows:
            f.write(canonical(r) + "\n")
    tmp.replace(path)


def source_digest():
    paths = sorted((ROOT / "src/sonic_refine").glob("*.py"))
    paths += sorted((ROOT / "vendor/sonicmaster").rglob("*.py"))
    return digest({str(p.relative_to(ROOT)): sha(p) for p in paths})


@contextlib.contextmanager
def run_record(out, kind, config):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    record = {
        "schema": "sonic-kaggle-1",
        "kind": kind,
        "config": config,
        "config_sha256": digest(config),
        "source_sha256": source_digest(),
        "started_utc": now(),
        "status": "running",
        "python": platform.python_version(),
        "platform": platform.platform(),
    }
    start = time.monotonic()
    write_json(out / "run.json", record)
    try:
        yield record
        record["status"] = "completed"
    except BaseException as e:
        record["status"] = "failed"
        record["error"] = type(e).__name__ + ": " + str(e)
        (out / "traceback.txt").write_text(traceback.format_exc())
        raise
    finally:
        record.update(ended_utc=now(), wall_seconds=time.monotonic() - start)
        write_json(out / "run.json", record)


def environment():
    import torch

    r = {
        "torch": torch.__version__,
        "cuda": torch.version.cuda,
        "gpu": [
            {
                "name": torch.cuda.get_device_name(i),
                "bytes": torch.cuda.get_device_properties(i).total_memory,
            }
            for i in range(torch.cuda.device_count())
        ],
    }
    r["packages"] = subprocess.check_output(
        [os.sys.executable, "-m", "pip", "freeze"], text=True
    ).splitlines()
    return r
