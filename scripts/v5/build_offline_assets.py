"""Build the private Linux wheelhouse and metric inputs on a CPU Kaggle run."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


RUN_NAME = "v5_panel_20261106T025157Z"
REQUIREMENTS = "__REQUIREMENTS__"
STARTED = time.monotonic()
OUT = Path.cwd() / "outputs" / RUN_NAME / "b1" / "offline-assets"
TEMP = Path.cwd().parent / "temp" / "sc203-v5-build"


def save(name, value):
    path = OUT / name
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def run(args, stage):
    remaining = 6900 - (time.monotonic() - STARTED)
    if remaining < 60:
        raise TimeoutError("CPU preparation reached its session limit")
    result = subprocess.run(list(map(str, args)), capture_output=True, text=True,
                            timeout=remaining, env=os.environ)
    (OUT / f"{stage}.log").write_text(result.stdout + result.stderr)
    save("progress.json", {"stage": stage, "exit_code": result.returncode,
                           "wall_seconds": time.monotonic() - STARTED, "gpu_hours": 0})
    print(stage, result.returncode, flush=True)
    if result.returncode:
        raise RuntimeError(f"Stage {stage} failed, inspect its log")


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    TEMP.mkdir(parents=True, exist_ok=True)
    requirements = OUT / "requirements.txt"
    requirements.write_text(REQUIREMENTS)
    run([sys.executable, "-m", "pip", "install", "--target", TEMP / "uv", "uv==0.9.5"], "uv")
    os.environ.update(UV_PYTHON_INSTALL_DIR=str(TEMP / "python"), UV_CACHE_DIR=str(TEMP / "uv-cache"),
                      HF_HOME=str(OUT / "huggingface"), HF_HUB_DISABLE_TELEMETRY="1")
    run([TEMP / "uv/bin/uv", "venv", "--python", "3.11.14", "--seed", TEMP / "env"], "python")
    python = TEMP / "env/bin/python"
    wheelhouse = OUT / "wheelhouse"
    wheelhouse.mkdir()
    run([python, "-m", "pip", "wheel", "--wheel-dir", wheelhouse,
         "--extra-index-url", "https://download.pytorch.org/whl/cu126", "-r", requirements,
         "pip==25.3", "setuptools==80.9.0", "wheel==0.45.1"], "wheelhouse")
    run([python, "-m", "pip", "install", "--no-index", "--find-links", wheelhouse,
         "huggingface-hub==0.25.2"], "hub")
    fetch_script = TEMP / "fetch.py"
    fetch_script.write_text('''import hashlib, json, os
from pathlib import Path
from huggingface_hub import HfApi, hf_hub_download, snapshot_download

out = Path(os.environ["HF_HOME"]).parent
api = HfApi()
pins = []
for repo, revision, filename in [
    ("lukewys/laion_clap", "b3708341862f581175dba5c356a4ebf74a9b6651", "music_audioset_epoch_15_esc_90.14.pt"),
    ("facebook/audiobox-aesthetics", "9b1dd8e5df9af7216e836a98974fe3b82c56ded6", "checkpoint.pt"),
]:
    info = api.model_info(repo, revision=revision, files_metadata=True)
    item = next(f for f in info.siblings if f.rfilename == filename)
    path = hf_hub_download(repo, filename, revision=revision)
    with open(path, "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == item.lfs.sha256
    pins.append({"repo": repo, "revision": revision, "filename": filename,
                 "sha256": item.lfs.sha256, "path": str(Path(path).relative_to(out))})
for repo in ["roberta-base", "bert-base-uncased", "facebook/bart-base"]:
    info = api.model_info(repo, files_metadata=True)
    patterns = ["config.json", "tokenizer.json", "tokenizer_config.json", "vocab.json",
                "vocab.txt", "merges.txt", "special_tokens_map.json"]
    if repo == "roberta-base":
        patterns.append("pytorch_model.bin")
    path = Path(snapshot_download(repo, revision=info.sha, allow_patterns=patterns))
    refs = path.parent.parent / "refs"
    refs.mkdir(exist_ok=True)
    (refs / "main").write_text(info.sha)
    pins.append({"repo": repo, "revision": info.sha, "path": str(path.relative_to(out)),
                 "files": sorted(p.name for p in path.iterdir())})
(out / "model-pins.json").write_text(json.dumps(pins, indent=2) + "\\n")
''')
    run([python, fetch_script], "models")
    shutil.make_archive(str(OUT / "python-runtime"), "gztar", root_dir=TEMP / "python")
    shutil.make_archive(str(OUT / "huggingface"), "gztar", root_dir=OUT, base_dir="huggingface")
    shutil.rmtree(OUT / "huggingface")
    files = {}
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name not in {"manifest.json", "progress.json"}:
            with path.open("rb") as stream:
                checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            files[str(path.relative_to(OUT))] = {"sha256": checksum, "bytes": path.stat().st_size}
    save("manifest.json", {"schema": "sc203-v5-offline-assets-1", "files": files,
                           "gpu_hours": 0, "wall_seconds": time.monotonic() - STARTED,
                           "status": "prepared_pending_offline_smoke"})
    print("OFFLINE_ASSETS_READY", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        OUT.mkdir(parents=True, exist_ok=True)
        save("failure.json", {"error": type(exc).__name__, "message": str(exc),
                              "wall_seconds": time.monotonic() - STARTED, "gpu_hours": 0})
        raise
