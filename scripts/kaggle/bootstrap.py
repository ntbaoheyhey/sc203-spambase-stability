"""Install task libraries into an isolated venv, reuse Kaggle's CUDA torch pair."""

from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if not (3, 10) <= sys.version_info[:2] <= (3, 12):
    raise SystemExit(
        "Use a Kaggle Python 3.10–3.12 image for the pinned upstream dependencies."
    )
venv = (
    Path("/kaggle/temp/sc203_env")
    if Path("/kaggle").exists()
    else ROOT / ".qa/kaggle-env"
)
venv.parent.mkdir(parents=True, exist_ok=True)
if not (venv / "bin/python").exists():
    subprocess.run(
        [sys.executable, "-m", "venv", "--system-site-packages", str(venv)], check=True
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
