"""Measure the one CUDA mask at the PR5 parent-to-child exec boundary."""


def live_cuda_mask():
    import ctypes
    import os

    value = {"python": os.environ.get("CUDA_VISIBLE_DEVICES")}
    try:
        getenv = ctypes.CDLL(None).getenv
        getenv.argtypes = [ctypes.c_char_p]
        getenv.restype = ctypes.c_char_p
        raw = getenv(b"CUDA_VISIBLE_DEVICES")
        value["libc"] = os.fsdecode(raw) if raw is not None else None
    except (AttributeError, OSError) as error:
        value["libc_error"] = type(error).__name__
    return value


def initial_cuda_mask():
    from itertools import groupby, islice

    key = b"CUDA_VISIBLE_DEVICES="
    values = []
    try:
        with open("/proc/self/environ", "rb") as stream:
            # procfs exposes the environment at exec. Decode only the requested field.
            fields = groupby(iter(lambda: stream.read(1), b""), key=lambda byte: byte != b"\0")
            for has_data, field in fields:
                if has_data and b"".join(islice(field, len(key))) == key:
                    values.append(b"".join(field).decode("ascii", errors="backslashreplace"))
    except OSError as error:
        return {"status": "UNAVAILABLE", "reason": type(error).__name__}
    return {"status": "OBSERVED", "values": values}


def call_pr5_gate_child(argv, *, text, timeout):
    import json
    import os
    from pathlib import Path
    import subprocess
    import sys
    import time

    out = Path("selector_pr5")
    sample = None
    try:
        pair = json.loads((out / "device_pair.json").read_bytes())
        sample = {key: pair[key] for key in ("ref", "version", "attempt_id")}
        sample.update(pid=os.getpid(), ppid=os.getppid(), mask=live_cuda_mask(), env_argument="inherited")
    except Exception as error:
        print("GATE_SPAWN_OBSERVATION", type(error).__name__, file=sys.stderr)
    started = time.time_ns()
    try:
        return subprocess.check_output(argv, text=text, timeout=timeout)
    finally:
        ended = time.time_ns()
        if sample is not None:
            try:
                sample.update(before_call_unix_ns=started, after_call_unix_ns=ended)
                target = out / "gate_spawn.json"
                tmp = target.with_suffix(".tmp")
                tmp.write_text(json.dumps(sample, indent=2) + "\n")
                tmp.replace(target)
            except OSError as error:
                print("GATE_SPAWN_WRITE", type(error).__name__, file=sys.stderr)
