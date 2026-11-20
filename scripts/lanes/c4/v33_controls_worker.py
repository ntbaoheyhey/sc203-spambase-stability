"""Run v33 science-preserving synthetic controls on a private Kaggle CPU job."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import time


def main(spec):
    assert (Path("/")/"kaggle/input").is_dir()
    started = time.perf_counter()
    for name, expected in spec["source_hashes"].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    import torch
    torch.set_num_threads(2)
    out = Path("c4-v33-controls"); out.mkdir(exist_ok=False)
    with (out/"tests.log").open("w") as stream:
        process = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests/lanes/c4",
                                  "-p", "test_v33_baselines.py", "-v"], stdout=stream, stderr=subprocess.STDOUT)
    log = (out/"tests.log").read_text()
    result = dict(status="COMPLETE_C4_V33_CONTROLS", all_pass=process.returncode == 0,
                  source_hashes=spec["source_hashes"], test_log_sha256=hashlib.sha256(log.encode()).hexdigest(),
                  packages={name: importlib.metadata.version(name) for name in ("numpy", "torch", "soundfile")},
                  wall_s=time.perf_counter()-started, gpu_h=0, real_audio_reads=0,
                  metric_calls=0, scope="Synthetic baseline/DFT0 contracts, no DEV_FIT or model inference")
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    if process.returncode:
        raise RuntimeError("Synthetic controls failed; see preserved tests.log")
