"""Capture and verify one PR5 parent observation at the registered spawn boundary."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from pr5_parent_trace import ParentMaskTrace


def clock_pair(perf_ns=None):
    return {"perf_ns": time.perf_counter_ns() if perf_ns is None else perf_ns, "unix_ns": time.time_ns()}


def sample_digest(sample):
    data = json.dumps(sample, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def observe_once(identity, read_mask, read_clock=clock_pair):
    before = read_clock()
    try:
        mask = read_mask()
    except Exception as error:
        mask = {"error": type(error).__name__}
    after = read_clock()
    sample_id = f"{identity['attempt_id']}/{identity['pid']}/before_spawn/{before['perf_ns']}"
    sample = dict(identity, sample_id=sample_id, read_start=before, read_end=after, mask=mask)
    return {"sample": sample, "sha256": sample_digest(sample)}


class ClockedParentTrace(ParentMaskTrace):
    def record(self, stage, allocation_start_ns=None):
        if self.finished:
            return None
        if stage != "before_spawn":
            super().record(stage, allocation_start_ns)
            self.samples[-1]["perf_ns"] = time.perf_counter_ns()
            return None
        try:
            captured = observe_once(dict(self.identity, pid=os.getpid()), self.read_mask)
            sample = captured["sample"]
            self.samples.append(dict(sample["read_end"], stage=stage, mask=sample["mask"], shared=captured))
            return captured
        finally:
            self.finish()


def call_clocked_gate_child(argv, *, text, timeout):
    import os

    captured = None
    try:
        trace = globals()["_parent_trace"]
        captured = trace.record("before_spawn")
    except Exception as error:
        print("GATE_SPAWN_OBSERVATION", type(error).__name__, file=sys.stderr)
    start = clock_pair()
    try:
        return subprocess.check_output(argv, text=text, timeout=timeout)
    finally:
        end = clock_pair()
        if captured is not None:
            sample = captured["sample"]
            record = {key: sample[key] for key in ("ref", "version", "attempt_id", "pid")}
            record.update(ppid=os.getppid(), env_argument="inherited", mask=sample["mask"], shared=captured,
                          call_start=start, call_end=end, before_call_unix_ns=start["unix_ns"],
                          after_call_unix_ns=end["unix_ns"])
            try:
                path = Path("selector_pr5/gate_spawn.json")
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
                tmp.replace(path)
            except OSError as error:
                print("GATE_SPAWN_WRITE", type(error).__name__, file=sys.stderr)


def compare_samples(parent, spawn, gate_start, gate_end, identity):
    for record in (parent, spawn):
        sample = record["sample"]
        if sample_digest(sample) != record["sha256"]:
            raise ValueError("sample digest mismatch")
        if any(sample[key] != value for key, value in identity.items()):
            raise ValueError("wrong attempt or parent")
    if parent["sha256"] != spawn["sha256"] or parent["sample"]["sample_id"] != spawn["sample"]["sample_id"]:
        raise ValueError("different parent samples")
    sample = parent["sample"]
    expected_id = f"{identity['attempt_id']}/{identity['pid']}/before_spawn/{sample['read_start']['perf_ns']}"
    if sample["sample_id"] != expected_id:
        raise ValueError("invalid sample ID")
    points = [gate_start, sample["read_start"], sample["read_end"],
              spawn["call_start"], spawn["call_end"], gate_end]
    if any(type(point[key]) is not int for point in points for key in ("perf_ns", "unix_ns")):
        raise ValueError("incomplete clock pair")
    monotonic = [point["perf_ns"] for point in points]
    if monotonic != sorted(monotonic):
        raise ValueError("invalid monotonic nesting")
    gate_ns = monotonic[-1] - monotonic[0]
    return gate_ns, gate_end["unix_ns"] - gate_start["unix_ns"] - gate_ns


def shared_clock_evidence(trace, boundary, check):
    """Compare the two serialized observations with the original allocation stopwatch."""
    try:
        last = trace["samples"][-1]
        gate = check["gate_clock"]
        identity = {key: trace[key] for key in ("ref", "version", "attempt_id", "pid")}
        gate_ns, drift_ns = compare_samples(last["shared"], boundary["shared_spawn"],
                                            gate["start"], gate["end"], identity)
        envelope = last["shared"]
        sample = envelope["sample"]
        if last["mask"] != sample["mask"] or boundary["before_spawn"] != sample["mask"]:
            raise ValueError("mask differs from shared sample")
        if (last["perf_ns"], last["unix_ns"]) != (sample["read_end"]["perf_ns"], sample["read_end"]["unix_ns"]):
            raise ValueError("parent marker differs from read end")
        if gate_ns != round(check["allocation_check_s"] * 10**9) or trace["allocation_start_perf_ns"] != gate["start"]["perf_ns"]:
            raise ValueError("allocation stopwatch mismatch")
        stamps = [trace["trace_start_perf_ns"], *[s["perf_ns"] for s in trace["samples"]],
                  trace["trace_stop_perf_ns"], boundary["shared_spawn"]["call_start"]["perf_ns"]]
        if stamps != sorted(stamps) or any(not stamps[0] <= row["perf_ns"] <= stamps[-2] for row in trace["mapping_calls"]):
            raise ValueError("parent events outside the observation interval")
        stages = {item["stage"]: item["perf_ns"] for item in trace["samples"]}
        if not gate["start"]["perf_ns"] <= stages["allocation_start"] <= stages["after_driver"] <= sample["read_start"]["perf_ns"]:
            raise ValueError("parent samples outside the gate")
    except (IndexError, KeyError, TypeError, ValueError) as error:
        reason = str(error) if isinstance(error, ValueError) else "missing or invalid shared clock field"
        return dict(shared_sample_status="UNVERIFIED", shared_sample_reason=reason)
    inherited = boundary["child_exec"]
    comparison = "UNAVAILABLE"
    if ("libc" in sample["mask"] and inherited.get("status") == "OBSERVED"
            and isinstance(inherited.get("values"), list) and len(inherited["values"]) <= 1):
        native = sample["mask"]["libc"]
        comparison = "MATCH" if inherited["values"] == ([] if native is None else [native]) else "DIFFERENT"
    return dict(shared_sample_status="OBSERVED", shared_sample_id=sample["sample_id"], parent_vs_exec=comparison,
                shared_sample_sha256=envelope["sha256"], gate_elapsed_ns=gate_ns,
                gate_wall_minus_elapsed_ns=drift_ns,
                sample_read_ns=sample["read_end"]["perf_ns"] - sample["read_start"]["perf_ns"])
