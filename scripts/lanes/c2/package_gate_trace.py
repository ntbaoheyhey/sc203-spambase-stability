"""Build C2 r4 from C3's pinned r3. Instrument only the allocation observations."""
import ast
import base64
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

from package_pr5_timing import ROOT, issued_package, prepare

R3 = ROOT / "outputs/lanes/c2/jobs/c2-v35-selector-pr5-timing-r3"
REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r4"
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


def build():
    package = issued_package(R3)
    observer, wrapped, outer_entry = unpack((R3 / "run.py").read_text())
    registered, spec, entry = unpack(wrapped["frozen_source"])
    if digest(registered) != package["worker_sha256"] or digest(observer) != package["observer_sha256"]:
        raise ValueError("Original C3 worker or observer changed")
    if spec["ref"] != package["ref"] or wrapped["observer_source"] != observer or registered.count(GATE_CODE) != 1:
        raise ValueError("Unexpected original gate, observer or producer")
    spec["ref"] = REF
    canonical = pack(registered, spec, entry)
    child = Path(__file__).with_name("pr5_gate_child.py").read_text()
    traced = registered.replace(GATE_CODE, "    code = " + repr(child))
    source = pack(traced, spec, entry)
    # Record import origins for the file-mode probes as well as the actual -c probe.
    observer = observer.replace("role=role, pid=", "cwd=os.getcwd(), path0=sys.path[0], "
                                "nvidia_visible_devices_at_entry=os.getenv('NVIDIA_VISIBLE_DEVICES'), role=role, pid=")
    observer = observer.replace("entry.update(torch_version=", "entry.update(torch_file=torch.__file__, torch_version=")
    wrapped.update(ref=REF, observer_source=observer, frozen_source=source, frozen_source_sha256=digest(source))
    outer = pack(observer, wrapped, outer_entry)
    package.update(ref=REF, request="SC203-20261123-FOUR-LANES-C2 / C1-190 / C1-210",
                   source_sha256=digest(outer), observer_sha256=digest(observer),
                   registered_source_sha256=digest(canonical), frozen_source_sha256=digest(source),
                   gate_child_source_sha256=digest(child), gate_child_report="selector_pr5/gate_child.json")
    return outer, package


if __name__ == "__main__":
    source, package = build()
    with TemporaryDirectory() as directory:
        release = Path(directory)
        (release / "run.py").write_text(source)
        (release / "package.json").write_text(json.dumps(package, indent=2) + "\n")
        print(prepare(release))
