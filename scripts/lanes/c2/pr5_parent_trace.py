"""Observe writes to the PR5 parent's CUDA device mask until the gate spawns its child."""
import json
import os
from pathlib import Path
import sys
import time


class ParentMaskTrace:
    def __init__(self, context, read_mask):
        self.start_ns = time.perf_counter_ns()
        self.start_unix_ns = time.time_ns()
        self.identity = {k: context[k] for k in ("ref", "version", "attempt_id")}
        self.path = Path(context["report"]).with_name("gate_parent.json")
        self.read_mask = read_mask
        self.samples = []
        self.calls = []
        self.gate_clock_ns = None
        self.finished = False
        env_type = type(os.environ)
        self.set_code = getattr(env_type.__setitem__, "__code__", None)
        self.delete_code = getattr(env_type.__delitem__, "__code__", None)
        self.callback = self.on_call
        self.profile_state = "mapping_unavailable"
        if sys.getprofile() is not None:
            self.profile_state = "existing_profiler"
        elif self.set_code is not None and self.delete_code is not None:
            try:
                sys.setprofile(self.callback)
                self.profile_state = "installed"
            except (OSError, RuntimeError) as error:
                self.profile_state = type(error).__name__
        self.record("pr5_entry")

    def on_call(self, frame, event, arg):
        if self.finished or event != "call":
            return
        code = frame.f_code
        if code is not self.set_code and code is not self.delete_code:
            return
        local = frame.f_locals
        if local.get("self") is not os.environ or local.get("key") not in ("CUDA_VISIBLE_DEVICES", b"CUDA_VISIBLE_DEVICES"):
            return
        caller = frame.f_back
        sites = []
        for _ in range(4):
            if caller is None:
                break
            sites.append(dict(module=caller.f_globals.get("__name__"), file=os.path.basename(caller.f_code.co_filename),
                              function=caller.f_code.co_name, line=caller.f_lineno))
            caller = caller.f_back
        value = local.get("value") if code is self.set_code else None
        self.calls.append(dict(unix_ns=time.time_ns(), operation="set" if code is self.set_code else "delete",
                               requested_mask=os.fsdecode(value) if isinstance(value, (str, bytes)) else None,
                               callers=sites))

    def record(self, stage, allocation_start_ns=None):
        if self.finished:
            return
        if allocation_start_ns is not None:
            self.gate_clock_ns = allocation_start_ns
        try:
            mask = self.read_mask()
        except Exception as error:
            mask = {"error": type(error).__name__}
        self.samples.append(dict(stage=stage, unix_ns=time.time_ns(), mask=mask))
        if stage == "before_spawn":
            self.finish()

    def finish(self):
        if self.finished:
            return
        self.finished = True
        if self.profile_state == "installed":
            if sys.getprofile() is self.callback:
                try:
                    sys.setprofile(None)
                    self.profile_state = "released"
                except (OSError, RuntimeError) as error:
                    self.profile_state = "release_failed_" + type(error).__name__
            else:
                self.profile_state = "replaced"
        pre_gate = (self.gate_clock_ns - self.start_ns) / 1e9 if self.gate_clock_ns is not None else None
        result = dict(self.identity, pid=os.getpid(), ppid=os.getppid(), profile_state=self.profile_state,
                      samples=self.samples, mapping_calls=self.calls, before_allocation_check_s=pre_gate,
                      trace_start_perf_ns=self.start_ns, allocation_start_perf_ns=self.gate_clock_ns,
                      trace_start_unix_ns=self.start_unix_ns, trace_stop_unix_ns=time.time_ns())
        try:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
            tmp.replace(self.path)
        except OSError as error:
            print("PARENT_MASK_EVIDENCE", type(error).__name__, file=sys.stderr)
