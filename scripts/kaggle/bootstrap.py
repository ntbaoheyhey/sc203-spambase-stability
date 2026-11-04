"""Use a compatible CUDA environment, including Kaggle images on Python 3.13+."""

from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
compatible_python = (3, 10) <= sys.version_info[:2] <= (3, 12)
venv = (
    Path("/kaggle/temp/sc203_env")
    if Path("/kaggle").exists()
    else ROOT / ".qa/kaggle-env"
)
venv.parent.mkdir(parents=True, exist_ok=True)
if not (venv / "bin/python").exists():
    if compatible_python:
        subprocess.run(
            [sys.executable, "-m", "venv", "--system-site-packages", str(venv)],
            check=True,
        )
    else:
        uv_root = venv.parent / "sc203_uv"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--target",
                str(uv_root),
                "uv==0.9.5",
            ],
            check=True,
        )
        uv = str(uv_root / "bin/uv")
        os.environ["UV_PYTHON_INSTALL_DIR"] = str(venv.parent / "sc203_python")
        os.environ["UV_CACHE_DIR"] = str(venv.parent / "sc203_uv_cache")
        subprocess.run(
            [uv, "venv", "--python", "3.11.14", "--seed", str(venv)], check=True
        )
        subprocess.run(
            [
                uv,
                "pip",
                "install",
                "--python",
                str(venv / "bin/python"),
                "torch==2.8.0",
                "torchaudio==2.8.0",
                "torchvision==0.23.0",
                "--index-url",
                "https://download.pytorch.org/whl/cu126",
            ],
            check=True,
        )
py = str(venv / "bin/python")
subprocess.run(
    [
        py,
        "-m",
        "pip",
        "install",
        "--disable-pip-version-check",
        "-r",
        str(ROOT / "scripts/kaggle/requirements.txt"),
    ],
    check=True,
)
env = dict(
    os.environ,
    PYTHONPATH=os.pathsep.join([str(ROOT / "src"), str(ROOT / "vendor/sonicmaster")]),
)
subprocess.run(
    [
        py,
        "-c",
        "import torch, torchaudio; assert torch.cuda.is_available(); print(torch.__version__, torchaudio.__version__, torch.cuda.device_count())",
    ],
    env=env,
    check=True,
)
subprocess.run(
    [py, "-m", "pytest", str(ROOT / "tests/kaggle"), "-q"], env=env, check=True
)
subprocess.run(
    [
        py,
        "-c",
        'import model; from diffusers import AutoencoderOobleck; print("Pinned vendor imports OK")',
    ],
    env=env,
    check=True,
)
print("Task Python:", py)
