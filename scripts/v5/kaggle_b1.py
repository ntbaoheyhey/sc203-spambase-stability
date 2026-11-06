"""Internet-disabled Kaggle B1 transport with hash-verified offline inputs."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tarfile
import time
import zipfile

BUNDLE_BASE64 = "__BUNDLE_BASE64__"
BUNDLE_SHA256 = "__BUNDLE_SHA256__"
ASSET_MANIFEST_SHA256 = "__ASSET_MANIFEST_SHA256__"
RECOVERY_SHA256 = "4132958b57004be3849d81050bc4bf71e7a3b6a6523118894f89c1c069c27a38"
RUN_NAME = "v5_panel_20261106T025157Z"
ATTEMPT_ID = "b1-a1"
RESUME_IDENTITY_SHA256 = None
STARTED = time.monotonic()
WORK = Path.cwd()
TEMP = WORK.parent / "temp" / RUN_NAME
CODE = TEMP / "code"
OUT = WORK / "outputs" / RUN_NAME / "b1" / "panel"


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def redact(value):
    text = str(value)
    for path, replacement in [(TEMP, "runtime"), (WORK, "."),
                              (WORK.parent / "input", "inputs"), (Path.home(), "runtime-home")]:
        text = text.replace(str(path), replacement)
    return text


def command(argv, name, cwd=None):
    remaining = 3300 - (time.monotonic() - STARTED)
    if remaining < 120:
        raise TimeoutError("Session export reserve reached")
    process = subprocess.Popen(list(map(str, argv)), cwd=cwd, env=os.environ,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, start_new_session=True)
    try:
        output, _ = process.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            output, _ = process.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate()
        (OUT / f"{name}.log").write_text(redact(output))
        raise TimeoutError("Session work deadline reached") from None
    (OUT / f"{name}.log").write_text(redact(output))
    print(json.dumps({"stage": name, "returncode": process.returncode,
                      "wall_seconds": time.monotonic() - STARTED}), flush=True)
    if process.returncode:
        raise RuntimeError(f"Stage {name} failed with exit code {process.returncode}")


def unique_input(name):
    paths = list((WORK.parent / "input").rglob(name))
    if len(paths) != 1:
        raise ValueError(f"Attach exactly one input containing {name}")
    return paths[0]


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    CODE.mkdir(parents=True, exist_ok=True)
    bundle = base64.b64decode(BUNDLE_BASE64)
    if hashlib.sha256(bundle).hexdigest() != BUNDLE_SHA256:
        raise ValueError("Code bundle hash mismatch")
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        for member in archive.namelist():
            if not (CODE / member).resolve().is_relative_to(CODE):
                raise ValueError("Unsafe code bundle member")
        archive.extractall(CODE)
    (CODE / "outputs").symlink_to(WORK / "outputs", target_is_directory=True)
    for name in ("input_manifest.json", "code_identity.json"):
        shutil.copyfile(CODE / "run-input" / name, OUT / name)
    for relative, checksum in json.loads((OUT / "code_identity.json").read_text())["files"].items():
        if sha(CODE / relative) != checksum:
            raise ValueError("Source identity mismatch")
    if RESUME_IDENTITY_SHA256 is not None:
        previous = unique_input("b1-lock.json").parent
        canonical = json.dumps(json.loads((previous / "b1-lock.json").read_text()),
                               sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        if hashlib.sha256(canonical.encode()).hexdigest() != RESUME_IDENTITY_SHA256:
            raise ValueError("B1 recovery identity changed")
        for name in ("input_manifest.json", "code_identity.json"):
            if (previous / name).read_bytes() != (OUT / name).read_bytes():
                raise ValueError("B1 recovery code or inputs changed")
        for name in ("baseline", "metrics", "attempts"):
            if (previous / name).exists():
                shutil.copytree(previous / name, OUT / name)
        for name in ("b1-lock.json", "capability.json"):
            if (previous / name).exists():
                shutil.copyfile(previous / name, OUT / name)
    recovery = unique_input("SC203_development.bin")
    if sha(recovery) != RECOVERY_SHA256:
        raise ValueError("Recovery archive hash mismatch")
    with zipfile.ZipFile(recovery) as archive:
        for relative, expected in json.loads((OUT / "input_manifest.json").read_text())["files"].items():
            members = [name for name in archive.namelist() if name.endswith("/" + relative)]
            if len(members) != 1:
                raise ValueError("Ambiguous development audio")
            data = archive.read(members[0])
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError("Development audio hash mismatch")
            path = OUT / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    metric_manifest = unique_input("model-pins.json").parent / "manifest.json"
    if sha(metric_manifest) != ASSET_MANIFEST_SHA256:
        raise ValueError("Offline asset manifest changed")
    assets = metric_manifest.parent
    for name, record in json.loads(metric_manifest.read_text())["files"].items():
        if sha(assets / name) != record["sha256"]:
            raise ValueError(f"Offline asset hash mismatch for {name}")
    runtime = TEMP / "python"
    runtime.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / "python-runtime.tar.gz") as archive:
        archive.extractall(runtime, filter="data")
    interpreters = list(runtime.glob("*/bin/python3.11"))
    if len(interpreters) != 1:
        raise ValueError("Expected one pinned Python 3.11 runtime")
    command([interpreters[0], "-m", "venv", TEMP / "env"], "offline-python")
    python = TEMP / "env/bin/python"
    command([python, "-m", "pip", "install", "--no-index", "--find-links", assets / "wheelhouse",
             "-r", assets / "requirements.txt"], "offline-packages")
    metric_assets = TEMP / "metric-assets"
    metric_assets.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / "huggingface.tar.gz") as archive:
        archive.extractall(metric_assets, filter="data")
    for name in ["model-pins.json", "manifest.json"]:
        shutil.copyfile(assets / name, metric_assets / name)
    os.environ.update(SC203_ASSET_MANIFEST=str(unique_input("SC203_ASSETS.json")),
                      PYTHONPATH=str(CODE / "src"), HF_HOME=str(metric_assets / "huggingface"),
                      HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1",
                      NUMBA_CACHE_DIR=str(TEMP / "numba-cache"), OMP_NUM_THREADS="2",
                      MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    seconds = int(3250 - (time.monotonic() - STARTED))
    command([python, "-m", "sonic_panel.b1", "--out", f"outputs/{RUN_NAME}/b1/panel",
             "--metric-assets", metric_assets, "--max-seconds", seconds], "b1", cwd=CODE)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save(OUT / "failure.json", {"error": type(exc).__name__, "message": redact(exc)})
        raise SystemExit(1)
    finally:
        if (OUT / "runtime").exists():
            shutil.rmtree(OUT / "runtime")
        session = {"attempt_id": ATTEMPT_ID,
             "wall_seconds": time.monotonic() - STARTED, "allocated_gpu_count_budget": 2,
             "conservative_t4_hours": 2 * (time.monotonic() - STARTED) / 3600,
             "hard_timeout_seconds": 3600, "internet_enabled": False}
        save(OUT / "attempts" / ATTEMPT_ID / "session.json", session)
        save(OUT / "session.json", session)
