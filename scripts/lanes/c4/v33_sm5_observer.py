"""Observe the unchanged author SM5 CLI with explicit C3 precision metadata."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import sys
import time


def main():
    if not (Path("/")/"kaggle/input").is_dir():
        raise RuntimeError("SM5 inference stays on Kaggle")
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", required=True)
    parser.add_argument("--observation", required=True)
    parser.add_argument("--precision-json", required=True)
    args, command = parser.parse_known_args()
    if command and command[0] == "--":
        command = command[1:]
    sys.path.insert(0, str(Path.cwd()))
    from src.lanes.c4.baselines.v33_precision import author_fp32_cli, validate_precision
    precision = validate_precision(json.loads(Path(args.precision_json).read_text()))
    cli = Path(args.cli).resolve()
    executable, binding = author_fp32_cli(cli.read_text(), str(cli))
    import torch
    assert torch.cuda.device_count() == 1 and "T4" in torch.cuda.get_device_name(0)
    assert torch.get_default_dtype() == torch.float32 and not torch.is_autocast_enabled("cuda")
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    record = dict(status="FAILED", invocation="unchanged pinned author SM5 AST; no precision override",
                  precision=precision, binding=binding, gpu=torch.cuda.get_device_name(0), used_gpus=1)
    sys.path.insert(0, str(cli.parent))
    sys.argv = [str(cli), *command]
    try:
        exec(executable, {"__name__": "__main__", "__file__": str(cli), "__package__": None})
        torch.cuda.synchronize()
        assert torch.backends.cuda.matmul.allow_tf32 and torch.backends.cudnn.allow_tf32
        assert not torch.is_autocast_enabled("cuda")
        record["status"] = "COMPLETE"
    except BaseException as error:
        record["exception_type"] = type(error).__name__
        raise
    finally:
        record.update(wall_s=time.perf_counter()-started,
                      elapsed_scope="CLI imports/model loading/inference/export",
                      peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                      peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                      tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32,
                                cudnn=torch.backends.cudnn.allow_tf32),
                      packages={name: importlib.metadata.version(name)
                                for name in ("torch", "torchaudio", "diffusers", "transformers", "soundfile")})
        Path(args.observation).write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
