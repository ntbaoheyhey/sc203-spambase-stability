"""Build C2 timing runs from C3's pinned r3. Instrument only allocation observations."""
import argparse
import ast
import base64
import hashlib
import inspect
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

from package_pr5_timing import ROOT, issued_package, prepare
from pr5_boundary_clock import ClockedParentTrace, call_clocked_gate_child, clock_pair, observe_once, sample_digest
from pr5_parent_trace import ParentMaskTrace
from pr5_spawn_mask import call_pr5_gate_child, initial_cuda_mask, live_cuda_mask

R3 = ROOT / "outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3"
REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r4"
SPAWN_REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r5"
PARENT_REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r6"
CLOCK_REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r7"
BOOT = "\nif __name__ == '__main__':\n"
GATE_CODE = ("    code = ('import json,torch; print(json.dumps([torch.cuda.get_device_name(i) '\n"
             "            'for i in range(torch.cuda.device_count())]))')")


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def unpack(source):
    worker, entry = source.rsplit(BOOT, 1)
    encoded, = [node.args[0].value for node in ast.walk(ast.parse(BOOT + entry))
                if isinstance(node, ast.Call) and ast.unparse(node.func) == "base64.b64decode"]
    return worker, json.loads(zlib.decompress(base64.b64decode(encoded))), entry.replace(encoded, "{payload}")


def pack(worker, spec, entry):
    raw = json.dumps(spec, separators=(",", ":"), allow_nan=False).encode()
    return worker + BOOT + entry.replace("{payload}", base64.b64encode(zlib.compress(raw, 9)).decode())


def instrument_parent(observer, traced, clocked=False):
    helpers = inspect.getsource(live_cuda_mask) + "\n\n" + inspect.getsource(ParentMaskTrace)
    trace_class = "ParentMaskTrace"
    if clocked:
        helpers = helpers.replace("self.calls.append(dict(unix_ns=time.time_ns(),",
                                  "self.calls.append(dict(**clock_pair(),")
        helpers = helpers.replace("trace_stop_unix_ns=time.time_ns()", "trace_stop_perf_ns=time.perf_counter_ns(), "
                                  "trace_stop_unix_ns=time.time_ns()")
        helpers += "\n\n" + "\n\n".join(map(inspect.getsource, (clock_pair, sample_digest, observe_once, ClockedParentTrace)))
        trace_class = "ClockedParentTrace"
    observer = observer.replace("def run_phase(", helpers + "\n\ndef run_phase(", 1)
    observer = observer.replace("    entry = process_entry(context, phase)",
                                f"    trace = {trace_class}(context, live_cuda_mask) if phase == 'pr5' else None\n"
                                "    entry = process_entry(context, phase)", 1)
    observer = observer.replace("    runpy.run_path(context['frozen'], run_name='__main__')",
                                "    trace.record('before_run_path')\n"
                                "    try:\n"
                                "        runpy.run_path(context['frozen'], init_globals={'_parent_trace': trace}, run_name='__main__')\n"
                                "    finally:\n"
                                "        trace.finish()", 1)
    header, rest = traced.split("\n", 1)
    traced = header + ("\ndef mark_parent(stage, allocation_start_ns=None):\n"
                       "    trace = globals().get('_parent_trace')\n"
                       "    if trace is not None:\n"
                       "        trace.record(stage, allocation_start_ns)\n\n"
                       "mark_parent('script_entry')\n") + rest
    insertions = (
        ("def timed_render(spec,out,render,observe=observe_devices):\n", "    mark_parent('gate_entry')\n"),
        ("    start = time.perf_counter_ns()\n", "    mark_parent('allocation_start', start)\n"),
        ("def observe_devices():\n", "    mark_parent('before_driver')\n"),
        ("text=True,timeout=45).splitlines()\n", "    mark_parent('after_driver')\n"),
    )
    if not clocked:
        insertions += (('        print("GATE_SPAWN_OBSERVATION", type(error).__name__, file=sys.stderr)\n',
                        "    mark_parent('before_spawn')\n"),)
    for anchor, marker in insertions:
        if traced.count(anchor) != 1:
            raise ValueError("Registered parent observation point changed: " + anchor)
        traced = traced.replace(anchor, anchor + marker, 1)
    if clocked:
        start = "    start = time.perf_counter_ns()\n"
        stop = "    elapsed = (time.perf_counter_ns()-start)/1e9\n"
        if traced.count(start) != 1 or traced.count(stop) != 1:
            raise ValueError("Registered allocation clock changed")
        traced = traced.replace(start, start + "    gate_start = clock_pair(start)\n")
        traced = traced.replace(stop, "    end = time.perf_counter_ns()\n"
                                "    status['gate_clock'] = dict(start=gate_start, end=clock_pair(end))\n"
                                "    elapsed = (end-start)/1e9\n")
    return observer, traced


def build(*, spawn_trace=False, parent_trace=False, shared_clock=False):
    package = issued_package(R3)
    observer, wrapped, outer_entry = unpack((R3 / "run.py").read_text())
    registered, spec, entry = unpack(wrapped["frozen_source"])
    if digest(registered) != package["worker_sha256"] or digest(observer) != package["observer_sha256"]:
        raise ValueError("Original C3 worker or observer changed")
    if spec["ref"] != package["ref"] or wrapped["observer_source"] != observer or registered.count(GATE_CODE) != 1:
        raise ValueError("Unexpected original gate, observer or producer")
    ref = REF
    if shared_clock:
        ref = CLOCK_REF
        parent_trace = True
    elif parent_trace:
        ref = PARENT_REF
    elif spawn_trace:
        ref = SPAWN_REF
    spec["ref"] = ref
    canonical = pack(registered, spec, entry)
    child = Path(__file__).with_name("pr5_gate_child.py").read_text()
    traced = registered
    if spawn_trace or parent_trace:
        live = inspect.getsource(live_cuda_mask)
        child = child.replace("def main():", live + "\n" + inspect.getsource(initial_cuda_mask) + "\n\ndef main():")
        child = child.replace("    import torch\n", "    exec_mask = initial_cuda_mask()\n"
                              "    python_entry = live_cuda_mask()\n    import torch\n")
        child = child.replace("        record.update(pid=", "        record.update(initial_exec_mask=exec_mask, "
                              "mask_at_python_entry=python_entry, pid=")
        call = "subprocess.check_output([sys.executable,'-c',code],text=True,timeout=90)"
        if traced.count(call) != 1:
            raise ValueError("Expected a single CUDA child in the registered preflight")
        spawn_helper = call_clocked_gate_child if shared_clock else call_pr5_gate_child
        if shared_clock:
            child = child.replace("    started = time.time_ns()", "    started_perf_ns = time.perf_counter_ns()\n    started = time.time_ns()")
            child = child.replace('        record["ended_unix_ns"] =', '        record["started_perf_ns"] = started_perf_ns\n'
                                  '        record["ended_perf_ns"] = time.perf_counter_ns()\n        record["ended_unix_ns"] =')
            live = inspect.getsource(clock_pair)
        traced = traced.replace(call, call.replace("subprocess.check_output", spawn_helper.__name__))
        traced = traced.replace("def observe_devices():", live + "\n" + inspect.getsource(spawn_helper)
                                + "\n\ndef observe_devices():")
    traced = traced.replace(GATE_CODE, "    code = " + repr(child))
    if parent_trace:
        observer, traced = instrument_parent(observer, traced, clocked=shared_clock)
    source = pack(traced, spec, entry)
    # Record import origins for the file-mode probes as well as the actual -c probe.
    observer = observer.replace("role=role, pid=", "cwd=os.getcwd(), path0=sys.path[0], "
                                "nvidia_visible_devices_at_entry=os.getenv('NVIDIA_VISIBLE_DEVICES'), role=role, pid=")
    observer = observer.replace("entry.update(torch_version=", "entry.update(torch_file=torch.__file__, torch_version=")
    wrapped.update(ref=ref, observer_source=observer, frozen_source=source, frozen_source_sha256=digest(source))
    outer = pack(observer, wrapped, outer_entry)
    package.update(ref=ref, request="SC203-20261123-FOUR-LANES-C2 / C1-190 / C1-210",
                   source_sha256=digest(outer), observer_sha256=digest(observer),
                   registered_source_sha256=digest(canonical), frozen_source_sha256=digest(source),
                   gate_child_source_sha256=digest(child), gate_child_report="selector_pr5/gate_child.json")
    if spawn_trace or parent_trace:
        package.update(request="SC203-20261123-FOUR-LANES-C2 / C1-190 / C2-253",
                       gate_spawn_report="selector_pr5/gate_spawn.json")
    if parent_trace:
        package.update(request="SC203-20261123-FOUR-LANES-C2 / C1-190 / C2-258",
                       gate_parent_report="selector_pr5/gate_parent.json")
    if shared_clock:
        package.update(request="SC203-20261123-FOUR-LANES-C2 / C1-214 / C2-262", shared_parent_clock=True)
    return outer, package


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--spawn-trace", action="store_true", help="Also measure the exec boundary for r5")
    mode.add_argument("--parent-trace", action="store_true", help="Trace parent writes and stages for r6")
    mode.add_argument("--shared-clock", action="store_true", help="Share one timestamped parent sample between both r7 records")
    args = parser.parse_args()
    source, package = build(spawn_trace=args.spawn_trace, parent_trace=args.parent_trace, shared_clock=args.shared_clock)
    with TemporaryDirectory() as directory:
        release = Path(directory)
        (release / "run.py").write_text(source)
        (release / "package.json").write_text(json.dumps(package, indent=2) + "\n")
        print(prepare(release))
