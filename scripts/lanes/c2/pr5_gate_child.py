"""Executed by the PR5 gate as python -c. Stdout is the gate's original JSON device list."""
import json
import os
from pathlib import Path
import sys
import time


def main():
    started = time.time_ns()
    mask = os.environ.get("CUDA_VISIBLE_DEVICES")
    driver_mask = os.environ.get("NVIDIA_VISIBLE_DEVICES")
    preloaded = "torch" in sys.modules
    import torch

    # Preserve the order, API calls and return value of the registered gate.
    names = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
    print(json.dumps(names), flush=True)

    try:
        out = Path("selector_pr5")
        pair = json.loads((out / "device_pair.json").read_bytes())
        record = {key: pair[key] for key in ("ref", "version", "attempt_id")}
        record.update(pid=os.getpid(), ppid=os.getppid(), executable=sys.executable,
                      cwd=os.getcwd(), path0=sys.path[0], torch_file=torch.__file__,
                      torch_version=str(torch.__version__), cuda_version=torch.version.cuda,
                      torch_imported_at_entry=preloaded, cuda_visible_devices_at_entry=mask,
                      nvidia_visible_devices_at_entry=driver_mask,
                      cuda_visible_devices_after_import=os.environ.get("CUDA_VISIBLE_DEVICES"),
                      gate_names=names, started_unix_ns=started, errors={})
        try:
            record["cuda_uuids"] = []
            for index in range(len(names)):
                uid = getattr(torch.cuda.get_device_properties(index), "uuid", None)
                record["cuda_uuids"].append(str(uid) if uid is not None else None)
        except Exception as error:
            record["errors"]["cuda_uuids"] = type(error).__name__
        # Query the CUDA runtime only after the normal Torch enumeration has finished.
        try:
            record["cuda_runtime_count_after_gate"] = torch._C._cuda_getDeviceCount()
        except Exception as error:
            record["errors"]["cuda_runtime_count"] = type(error).__name__
        record["ended_unix_ns"] = time.time_ns()
        dest = out / "gate_child.json"
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
        tmp.replace(dest)
    except Exception as error:
        # A missing diagnostic must not change the answer to the original gate.
        print("GATE_CHILD_EVIDENCE", type(error).__name__, file=sys.stderr)


if __name__ == "__main__":
    main()
