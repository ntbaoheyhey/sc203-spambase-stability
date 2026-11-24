"""Credential-free Kaggle entrypoint; every phase exports evidence even on failure."""

from pathlib import Path
import hashlib
import json
import os
import signal
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

# The controller sets these constants in each submitted copy.
PHASE = "calibration"
PROFILE = "research"
BASELINE_WALL_LIMIT_HOURS = 8.0
PHASE_WALL_SECONDS = 8 * 3600
STARTED = time.monotonic()

WORK = Path("/kaggle/working")
TEMP = Path("/kaggle/temp")
INPUT = Path("/kaggle/input")
CODE = TEMP / "sc203_sonicmaster"
RUN = TEMP / "sc203_run"
PY = TEMP / "sc203_env/bin/python"
STATUS = WORK / "run-status.json"


def status(state, **details):
    value = {
        "phase": PHASE,
        "profile": PROFILE,
        "state": state,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        **details,
    }
    STATUS.write_text(json.dumps(value, indent=2))
    print(json.dumps(value), flush=True)


def remaining_seconds():
    return max(1, PHASE_WALL_SECONDS - (time.monotonic() - STARTED))


def stop_process(proc):
    if proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def command(argv, exporting=False):
    print("RUN", " ".join(map(str, argv)), flush=True)
    proc = subprocess.Popen(
        list(map(str, argv)), env=os.environ, start_new_session=True
    )
    try:
        proc.wait(timeout=1200 if exporting else remaining_seconds())
        if proc.returncode:
            raise subprocess.CalledProcessError(proc.returncode, argv)
    finally:
        stop_process(proc)


def task(*args):
    command(
        [
            PY,
            "-m",
            "sonic_refine.cli",
            *args,
            "--root",
            RUN,
            "--manifest",
            CODE / "configs/kaggle/manifest_research.jsonl",
        ]
    )


def extract_code():
    archives = list(INPUT.rglob("SC203_SonicMaster_Kaggle.zip"))
    if len(archives) == 1:
        with zipfile.ZipFile(archives[0]) as z:
            for name in z.namelist():
                if not name.startswith("sc203_sonicmaster/") or not (
                    TEMP / name
                ).resolve().is_relative_to(TEMP.resolve()):
                    raise ValueError("Unsafe code archive path")
            z.extractall(TEMP)
    elif not archives:
        manifests = list(INPUT.rglob("BUNDLE_MANIFEST.json"))
        if len(manifests) != 1:
            raise ValueError("Attach exactly one code bundle")
        shutil.copytree(manifests[0].parent, CODE, dirs_exist_ok=True)
    else:
        raise ValueError("Multiple code archives attached")
    manifest = json.loads((CODE / "BUNDLE_MANIFEST.json").read_text())["files"]
    for name, expected in manifest.items():
        path = (CODE / name).resolve()
        if (
            not path.is_relative_to(CODE.resolve())
            or hashlib.sha256(path.read_bytes()).hexdigest() != expected
        ):
            raise ValueError("Code bundle hash mismatch: " + name)


def restore():
    exports = list(INPUT.rglob("SC203_development.zip"))
    if len(exports) > 1:
        raise ValueError("Attach only the latest development export")
    if exports:
        command([PY, CODE / "scripts/kaggle/restore_run.py", exports[0], RUN])
    elif PHASE != "calibration":
        raise ValueError("A previous phase export is required")
    profile_file = RUN / "profile.json"
    if profile_file.exists():
        if json.loads(profile_file.read_text())["profile"] != PROFILE:
            raise ValueError("Profile changed across phases")
    else:
        profile_file.write_text(json.dumps({"profile": PROFILE}))


def export():
    if not PY.exists() or not (CODE / "scripts/kaggle/export_run.py").exists():
        return
    if RUN.exists():
        subprocess.run(
            [str(PY), str(CODE / "scripts/kaggle/report.py"), str(RUN)],
            check=False,
            env=os.environ,
        )
        command(
            [
                PY,
                CODE / "scripts/kaggle/export_run.py",
                RUN,
                WORK / "SC203_development.zip",
            ],
            exporting=True,
        )
        for name in [
            "calibration.json",
            "preflight/environment.json",
            "validation/summary.json",
            "campaign/search-status.json",
            "campaign/confirm-status.json",
            "campaign/selection.json",
            "campaign/validation/summary.json",
            "final/statistics.json",
            "report/REPORT.md",
        ]:
            source = RUN / name
            if source.is_file():
                dest = WORK / "receipts" / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, dest)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    TEMP.mkdir(parents=True, exist_ok=True)
    RUN.mkdir(parents=True, exist_ok=True)
    status("setup")
    extract_code()
    manifests = list(INPUT.rglob("SC203_ASSETS.json"))
    if len(manifests) != 1:
        raise ValueError("Attach exactly one private frozen-assets input")
    os.environ["SC203_ASSET_MANIFEST"] = str(manifests[0])
    os.environ["HF_HOME"] = str(TEMP / "huggingface")
    os.environ["PYTHONPATH"] = str(CODE / "src")
    os.environ["PYTHONUNBUFFERED"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    command([sys.executable, CODE / "scripts/kaggle/bootstrap.py"])
    restore()
    task("preflight", "--gpus", 2)
    if PHASE == "calibration":
        status("download_two_validation_rows")
        command(
            [
                PY,
                "-c",
                "from sonic_refine.common import read_jsonl, write_jsonl; from sonic_refine.data import extract; from pathlib import Path; import sys; rows=read_jsonl(sys.argv[1]); rows=sorted([r for r in rows if r['split']=='validation'],key=lambda r:r['id'])[:2]; selected=Path(sys.argv[2]).parent/'calibration-download.jsonl'; write_jsonl(selected,rows); extract(selected,sys.argv[2],max_transfer_gb=1)",
                CODE / "configs/kaggle/manifest_research.jsonl",
                RUN / "audio",
            ]
        )
        task("assets")
        status("calibrating")
        task("calibrate", "--gpus", 2)
    elif PHASE == "baseline":
        calibration = json.loads((RUN / "calibration.json").read_text())
        if calibration["projected_development_wall_hours"] > BASELINE_WALL_LIMIT_HOURS:
            raise RuntimeError(
                "Calibration projection exceeds planned baseline session; preserve output and review budget"
            )
        status("download_development")
        task("download", "--max-transfer-gb", 10)
        task("assets")
        status("caching_baseline")
        task("baseline", "--gpus", 2)
    elif PHASE == "validation":
        status("training_starter_controls")
        jobs = []
        for name, gpu, ablation in [
            ("train", "cuda:0", "none"),
            ("no_preservation", "cuda:1", "no_preservation"),
        ]:
            args = [
                PY,
                "-m",
                "sonic_refine.cli",
                "train",
                "--root",
                RUN,
                "--manifest",
                CODE / "configs/kaggle/manifest_research.jsonl",
                "--out",
                RUN / name,
                "--device",
                gpu,
                "--ablation",
                ablation,
            ]
            if (RUN / name / "lock.json").exists():
                args += ["--resume"]
            log = (RUN / f"{name}.log").open("a")
            jobs.append(
                (
                    subprocess.Popen(
                        list(map(str, args)),
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        env=os.environ,
                        start_new_session=True,
                    ),
                    log,
                )
            )
        try:
            for proc, log in jobs:
                proc.wait(timeout=remaining_seconds())
        finally:
            for proc, log in jobs:
                stop_process(proc)
                log.close()
        if any(proc.returncode for proc, _ in jobs):
            raise RuntimeError("Training failed; inspect saved training logs")
        status("evaluating_validation")
        task(
            "evaluate",
            "--out",
            RUN / "validation",
            "--checkpoint",
            RUN / "train/latest.pt",
            "--no-preservation",
            RUN / "no_preservation/latest.pt",
        )
    elif PHASE in {"search", "confirm"}:
        status(PHASE)
        command(
            [
                PY,
                "-m",
                "sonic_refine.campaign",
                PHASE,
                "--root",
                RUN,
                "--manifest",
                CODE / "configs/kaggle/manifest_research.jsonl",
                "--gpus",
                2,
                "--max-gpu-hours",
                24 if PHASE == "search" else 18,
            ]
        )
    elif PHASE == "final":
        confirmation = json.loads((RUN / "campaign/confirm-status.json").read_text())
        if not confirmation["complete"]:
            raise ValueError("Campaign confirmation incomplete; test remains closed")
        checkpoints = RUN / "campaign/checkpoints.json"
        status("locking_test")
        task(
            "lock",
            "--validation-summary",
            RUN / "campaign/validation/summary.json",
            "--checkpoints-json",
            checkpoints,
            "--out",
            RUN / "final-lock.json",
        )
        task("assets")
        status("evaluating_locked_test")
        task(
            "final",
            "--lock",
            RUN / "final-lock.json",
            "--checkpoints-json",
            checkpoints,
            "--out",
            RUN / "final",
        )
    else:
        raise ValueError("Unknown phase")


if __name__ == "__main__":
    error = None
    try:
        main()
    except BaseException as exc:
        error = exc
        WORK.mkdir(parents=True, exist_ok=True)
        (WORK / "failure.txt").write_text(traceback.format_exc())
        status("failed", error_type=type(exc).__name__, message=str(exc))
        traceback.print_exc()
    finally:
        try:
            export()
        except BaseException as exc:
            (WORK / "export-failure.txt").write_text(traceback.format_exc())
            if error is None:
                error = exc
    if error is not None:
        raise SystemExit(1)
    status("complete")
