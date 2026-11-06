"""Private offline two-worker transport for bounded v5 panel shards."""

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
ASSET_MANIFEST_SHA256 = "637582f00974fd9bca1afe5e11928ad92df13b05961e6cb86b7be085cb13664e"
RECOVERY_SHA256 = "4132958b57004be3849d81050bc4bf71e7a3b6a6523118894f89c1c069c27a38"
AUDIO_ARCHIVE_NAME = "SC203_development.bin"
OFFLINE_ARCHIVE_NAME = None
PHASE = "b2"
RUN_NAME = "v5_panel_20261106T025157Z"
ATTEMPT_ID = "__ATTEMPT_ID__"
OUTPUT_SUFFIX = "__OUTPUT_SUFFIX__"
ENTRY_MODULE = "__ENTRY_MODULE__"
JOB_ARGS = []
MERGE_MODULE = None
RESUME_SHA256 = None
RESUME_ARCHIVE_NAME = None
HARD_SECONDS = 1800
STARTED = time.monotonic()
WORK = Path.cwd()
TEMP = WORK.parent / "temp" / ATTEMPT_ID
CODE = TEMP / "code"
OUT = WORK / "outputs" / RUN_NAME / PHASE / OUTPUT_SUFFIX


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def redact(text):
    for path, replacement in [(TEMP, "runtime"), (WORK, "."),
                              (WORK.parent / "input", "inputs"), (Path.home(), "runtime-home")]:
        text = text.replace(str(path), replacement)
    return text


def unique_input(name):
    paths = list((WORK.parent / "input").rglob(name))
    if len(paths) != 1:
        raise ValueError(f"Expected exactly one input named {name}")
    return paths[0]


def commands(jobs, reserve=180):
    processes = []
    streams = []
    try:
        for name, argv, env in jobs:
            stream = (OUT / f"{name}.log").open("w")
            streams.append(stream)
            process = subprocess.Popen(list(map(str, argv)), cwd=CODE, env=env,
                                       stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            processes.append(process)
        last_report = -60
        while any(process.poll() is None for process in processes):
            elapsed = time.monotonic() - STARTED
            if elapsed > HARD_SECONDS - reserve:
                raise TimeoutError("Shard work deadline reached")
            if any(process.poll() not in (None, 0) for process in processes):
                raise RuntimeError("Worker failed, inspect the preserved stage logs")
            if elapsed - last_report >= 60:
                progress = []
                for path in OUT.glob("worker-*/progress.json"):
                    progress.append(json.loads(path.read_text()))
                print(json.dumps({"stage": [job[0] for job in jobs], "wall_seconds": elapsed,
                                  "progress": progress}), flush=True)
                last_report = elapsed
            time.sleep(2)
        if any(process.returncode != 0 for process in processes):
            raise RuntimeError("Stage failed, inspect the preserved logs")
    finally:
        for process in processes:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
        for stream in streams:
            stream.close()
        for name, _, _ in jobs:
            path = OUT / f"{name}.log"
            path.write_text(redact(path.read_text()))


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    CODE.mkdir(parents=True, exist_ok=True)
    bundle = base64.b64decode(BUNDLE_BASE64)
    if hashlib.sha256(bundle).hexdigest() != BUNDLE_SHA256:
        raise ValueError("Code bundle hash mismatch")
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        if any(not (CODE / name).resolve().is_relative_to(CODE) for name in archive.namelist()):
            raise ValueError("Unsafe code bundle path")
        archive.extractall(CODE)
    (CODE / "outputs").symlink_to(WORK / "outputs", target_is_directory=True)
    identity = json.loads((CODE / "run-input/code_identity.json").read_text())
    for name, expected in identity["files"].items():
        if sha(CODE / name) != expected:
            raise ValueError("Scientific source identity changed")
    shutil.copyfile(CODE / "run-input/code_identity.json", OUT / "code_identity.json")
    inputs = json.loads((CODE / "run-input/input_manifest.json").read_text())
    shutil.copyfile(CODE / "run-input/input_manifest.json", OUT / "input_manifest.json")
    recovery = unique_input(AUDIO_ARCHIVE_NAME)
    if sha(recovery) != RECOVERY_SHA256:
        raise ValueError("Locked audio archive changed")
    audio_root = TEMP / "audio"
    with zipfile.ZipFile(recovery) as archive:
        for name, expected in inputs["files"].items():
            matches = [member for member in archive.namelist() if member.endswith("/" + name)]
            if len(matches) != 1:
                raise ValueError("Ambiguous validation audio")
            data = archive.read(matches[0])
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError("Validation audio changed")
            path = audio_root / Path(name).relative_to("audio")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if OFFLINE_ARCHIVE_NAME:
        assets = TEMP / "offline-assets"
        assets.mkdir(parents=True, exist_ok=False)
        with zipfile.ZipFile(unique_input(OFFLINE_ARCHIVE_NAME)) as archive:
            if any(not (assets / name).resolve().is_relative_to(assets) for name in archive.namelist()):
                raise ValueError("Unsafe offline asset archive")
            archive.extractall(assets)
    else:
        assets = unique_input("model-pins.json").parent
    if sha(assets / "manifest.json") != ASSET_MANIFEST_SHA256:
        raise ValueError("Offline asset manifest changed")
    for name, record in json.loads((assets / "manifest.json").read_text())["files"].items():
        if sha(assets / name) != record["sha256"]:
            raise ValueError("Offline asset changed")
    runtime = TEMP / "python"
    runtime.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / "python-runtime.tar.gz") as archive:
        archive.extractall(runtime, filter="data")
    interpreters = list(runtime.glob("*/bin/python3.11"))
    if len(interpreters) != 1:
        raise ValueError("Expected one pinned Python runtime")
    commands([("offline-python", [interpreters[0], "-m", "venv", TEMP / "env"], os.environ.copy())])
    python = TEMP / "env/bin/python"
    commands([("offline-packages", [python, "-m", "pip", "install", "--no-index", "--find-links",
               assets / "wheelhouse", "-r", assets / "requirements.txt"], os.environ.copy())])
    metric_assets = TEMP / "metric-assets"
    metric_assets.mkdir(parents=True, exist_ok=True)
    with tarfile.open(assets / "huggingface.tar.gz") as archive:
        archive.extractall(metric_assets, filter="data")
    for name in ("manifest.json", "model-pins.json"):
        shutil.copyfile(assets / name, metric_assets / name)
    os.environ.update(SC203_ASSET_MANIFEST=str(unique_input("SC203_ASSETS.json")),
                      PYTHONPATH=str(CODE / "src"), HF_HOME=str(metric_assets / "huggingface"),
                      HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", PYTHONUNBUFFERED="1",
                      NUMBA_CACHE_DIR=str(TEMP / "numba-cache"), OMP_NUM_THREADS="2",
                      MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    if RESUME_SHA256 is not None:
        if RESUME_ARCHIVE_NAME:
            resume_root = TEMP / "resume"
            resume_root.mkdir(parents=True, exist_ok=False)
            with zipfile.ZipFile(unique_input(RESUME_ARCHIVE_NAME)) as archive:
                if any(not (resume_root / name).resolve().is_relative_to(resume_root) for name in archive.namelist()):
                    raise ValueError("Unsafe resume archive")
                archive.extractall(resume_root)
            previous = resume_root / "b2-carry.json"
        else:
            previous = unique_input("b2-carry.json")
        if sha(previous) != RESUME_SHA256:
            raise ValueError("Resume carry changed")
        shutil.copyfile(previous, OUT / "previous-carry.json")
        for index in range(2):
            shutil.copytree(previous.parent / f"worker-{index}" / "cache", OUT / f"worker-{index}" / "cache")
    remaining = int(HARD_SECONDS - 300 - (time.monotonic() - STARTED))
    jobs = []
    for worker in range(2):
        environment = dict(os.environ, CUDA_VISIBLE_DEVICES=str(worker))
        worker_out = f"outputs/{RUN_NAME}/{PHASE}/{OUTPUT_SUFFIX}/worker-{worker}"
        extra = [arg.replace("__MAX_SECONDS__", str(remaining)) for arg in JOB_ARGS]
        argv = [python, "-m", ENTRY_MODULE, "--worker", str(worker), "--out", worker_out,
                "--audio", audio_root, "--runtime", TEMP / "frozen", "--metric-assets", metric_assets, *extra]
        jobs.append((f"worker-{worker}", argv, environment))
    try:
        commands(jobs)
    finally:
        if MERGE_MODULE is not None:
            commands([("merge", [python, "-m", MERGE_MODULE, "--out", str(OUT.relative_to(WORK))],
                       os.environ.copy())], reserve=60)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save(OUT / "failure.json", {"error": type(exc).__name__, "message": redact(str(exc))})
        raise SystemExit(1)
    finally:
        elapsed = time.monotonic() - STARTED
        save(OUT / "session.json", {"attempt_id": ATTEMPT_ID, "wall_seconds": elapsed,
             "allocated_gpu_count_budget": 2, "conservative_t4_hours": 2 * elapsed / 3600,
             "hard_timeout_seconds": HARD_SECONDS, "internet_enabled": False})
