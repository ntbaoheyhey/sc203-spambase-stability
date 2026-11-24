"""Private Kaggle B0 transport. Build replaces embedded bundle before submission."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import zipfile

BUNDLE_BASE64 = "__BUNDLE_BASE64__"
BUNDLE_SHA256 = "__BUNDLE_SHA256__"
RUN_NAME = "v5_panel_20261106T025157Z"
ATTEMPT_ID = "b0-a1"
RESUME_IDENTITY_SHA256 = None
PARENT_RUN_ID = None
RECOVERY_SHA256 = "4132958b57004be3849d81050bc4bf71e7a3b6a6523118894f89c1c069c27a38"
STARTED = time.monotonic()
WORK = Path.cwd()
TEMP = WORK.parent / "temp" / RUN_NAME
CODE = TEMP / "code"
OUT = WORK / "outputs" / RUN_NAME


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def redact_paths(value):
    text = str(value)
    for path, replacement in ((str(TEMP), "runtime"), (str(WORK), "."),
                              (str(WORK.parent / "input"), "inputs"), (str(Path.home()), "runtime-home")):
        text = text.replace(path, replacement)
    return text


def command(argv, name, cwd=None):
    remaining = 3300 - (time.monotonic() - STARTED)
    if remaining < 180:
        raise TimeoutError("Session export reserve reached")
    proc = subprocess.Popen(list(map(str, argv)), cwd=cwd, env=os.environ,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        output, _ = proc.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            output, _ = proc.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            output, _ = proc.communicate()
        (OUT / f"{name}.log").write_text(redact_paths(output))
        raise TimeoutError("Session work deadline reached") from None
    (OUT / f"{name}.log").write_text(redact_paths(output))
    print(json.dumps({"stage": name, "returncode": proc.returncode, "seconds": time.monotonic() - STARTED}), flush=True)
    if proc.returncode:
        raise RuntimeError(f"Stage {name} failed with exit code {proc.returncode}")


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    CODE.mkdir(parents=True, exist_ok=True)
    data = base64.b64decode(BUNDLE_BASE64)
    if hashlib.sha256(data).hexdigest() != BUNDLE_SHA256:
        raise ValueError("Embedded code hash mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for member in archive.namelist():
            if not (CODE / member).resolve().is_relative_to(CODE.resolve()):
                raise ValueError("Unsafe bundle member")
        archive.extractall(CODE)
    (CODE / "outputs").symlink_to(WORK / "outputs", target_is_directory=True)
    for name in ("input_manifest.json", "code_identity.json"):
        shutil.copyfile(CODE / "run-input" / name, OUT / name)
    if RESUME_IDENTITY_SHA256 is not None:
        previous = []
        for path in (WORK.parent / "input").rglob("b0-lock.json"):
            if json.loads(path.read_text())["identity_sha256"] == RESUME_IDENTITY_SHA256:
                previous.append(path.parent)
        if len(previous) != 1:
            raise ValueError("Attach exactly one matching B0 resume input")
        previous = previous[0]
        for name in ("input_manifest.json", "code_identity.json"):
            if (previous / name).read_bytes() != (OUT / name).read_bytes():
                raise ValueError("Resume code or input identity differs")
        for name in ("clips", "attempts"):
            shutil.copytree(previous / name, OUT / name)
        for name in ("b0-lock.json", "registry.jsonl", "progress.json"):
            shutil.copyfile(previous / name, OUT / name)
    inputs = json.loads((OUT / "input_manifest.json").read_text())
    archives = list((WORK.parent / "input").rglob("SC203_development.bin"))
    if len(archives) != 1:
        raise ValueError("Attach exactly the development recovery input")
    with archives[0].open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != RECOVERY_SHA256:
            raise ValueError("Development input hash mismatch")
    with zipfile.ZipFile(archives[0]) as archive:
        for relative, expected in inputs["files"].items():
            candidates = [name for name in archive.namelist() if name.endswith("/" + relative)]
            if len(candidates) != 1:
                raise ValueError("Ambiguous development audio")
            audio = archive.read(candidates[0])
            if hashlib.sha256(audio).hexdigest() != expected:
                raise ValueError("Development audio hash mismatch")
            target = OUT / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(audio)
    assets = list((WORK.parent / "input").rglob("SC203_ASSETS.json"))
    if len(assets) != 1:
        raise ValueError("Attach exactly the frozen private assets")
    os.environ.update(SC203_ASSET_MANIFEST=str(assets[0]), PYTHONPATH=str(CODE / "src"),
                      HF_HOME=str(TEMP / "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1")
    # B0 uses the prior verified Python/CUDA stack. B1 will verify a wheelhouse offline.
    command([sys.executable, "-m", "pip", "install", "--target", TEMP / "uv", "uv==0.9.5"], "bootstrap-uv")
    uv = TEMP / "uv/bin/uv"
    os.environ.update(UV_PYTHON_INSTALL_DIR=str(TEMP / "python"), UV_CACHE_DIR=str(TEMP / "uv-cache"))
    command([uv, "venv", "--python", "3.11.14", "--seed", TEMP / "env"], "bootstrap-python")
    python = TEMP / "env/bin/python"
    command([uv, "pip", "install", "--python", python, "torch==2.8.0", "torchaudio==2.8.0", "torchvision==0.23.0",
             "--index-url", "https://download.pytorch.org/whl/cu126"], "bootstrap-torch")
    command([python, "-m", "pip", "install", "-r", CODE / "scripts/kaggle/requirements.txt"], "bootstrap-deps")
    seconds = int(3250 - (time.monotonic() - STARTED))
    task = [python, "-m", "sonic_panel.b0", "--out", f"outputs/{RUN_NAME}",
            "--attempt-id", ATTEMPT_ID, "--max-seconds", seconds]
    if PARENT_RUN_ID is not None:
        task += ["--parent-run-id", PARENT_RUN_ID]
    command(task, "b0", cwd=CODE)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        write_json(OUT / "failure.json", {"error": type(exc).__name__, "message": redact_paths(exc)})
        raise SystemExit(1)
    finally:
        # Runtime symlinks refer to read-only model weights, excluded from run evidence.
        if (OUT / "runtime").exists():
            shutil.rmtree(OUT / "runtime")
        write_json(OUT / "session.json", {"wall_seconds": time.monotonic() - STARTED,
                   "attempt_id": ATTEMPT_ID, "allocated_gpu_count_budget": 2,
                   "conservative_t4_hours": 2 * (time.monotonic() - STARTED) / 3600,
                   "hard_timeout_seconds": 3600, "b1_started": False})
