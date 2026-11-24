"""Prepare the pinned offline Python environment before running the registered PR5 gate."""
import argparse
import base64
import hashlib
import inspect
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

from package_gate_trace import R3, digest, pack, unpack
from package_pr5_timing import issued_package, prepare


R7 = R3.with_name("c2-v35-selector-pr5-timing-r7")
REF = "hngnguynqucc/sc203-c2-v35-selector-pr5-timing-r8"
REPORT = "selector_pr5/runtime_preparation.json"


def prepare_runtime(spec, out):
    """Run the offline bootstrap in a child with its own working directory and restart entry point."""
    import hashlib
    import json
    from pathlib import Path
    import subprocess
    import sys
    import tempfile
    import time

    out.mkdir(parents=True, exist_ok=True)
    report = dict(ref=spec["ref"], version=1, status="FAILED", bootstrap=spec["files_sha256"])
    start = time.perf_counter_ns()
    try:
        with tempfile.TemporaryDirectory(prefix="sc203-pr5-setup-") as tmp:
            work = Path(tmp)
            for name in ("offline_bootstrap_worker.py", "kaggle_runtime.py", "wheels-expected.json"):
                data = spec["files"][name].encode()
                if hashlib.sha256(data).hexdigest() != spec["files_sha256"][name]:
                    raise ValueError("Offline setup source differs from the registered digest")
                (work / name).write_bytes(data)
            (work / "bootstrap.json").write_text(json.dumps(spec["bootstrap"]))
            driver = work / "install_runtime.py"
            driver.write_text("import json\nfrom pathlib import Path\nfrom offline_bootstrap_worker import main\n"
                              "main(json.loads(Path('bootstrap.json').read_text()))\n")
            subprocess.run([sys.executable, str(driver)], cwd=work, check=True)
            proof = json.loads((work / "offline-bootstrap/result.json").read_text())
            if (proof["status"] != "PASS_OFFLINE_PINNED_BOOTSTRAP" or not proof["runtime"]["setup_verified"]
                    or proof["archive_sha256"] != spec["bootstrap"]["archive_sha256"]
                    or proof["expected_sha256"] != spec["bootstrap"]["expected_sha256"]
                    or any(proof[k] != 0 for k in ("audio_downloads", "metric_calls", "model_calls"))):
                raise ValueError("Offline setup failed to verify the pinned runtime")
            report.update(status="COMPLETE", installed=(work / ".v20-install-attempted").is_file(),
                          archive_sha256=proof["archive_sha256"], expected_sha256=proof["expected_sha256"])
    finally:
        end = time.perf_counter_ns()
        report.update(start_perf_ns=start, end_perf_ns=end, elapsed_s=(end-start)/1e9)
        dest = out / "runtime_preparation.json"
        pending = dest.with_suffix(".tmp")
        pending.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        pending.replace(dest)


def build():
    previous = issued_package(R7)
    observer, envelope, launcher = unpack((R7 / "run.py").read_text())
    gate, inputs, entry = unpack(envelope["frozen_source"])
    original, _, _ = unpack(unpack((R3 / "run.py").read_text())[1]["frozen_source"])
    if digest(observer) != previous["observer_sha256"] or envelope["observer_source"] != observer:
        raise ValueError("Unexpected r7 observer")
    bundle = json.loads(inputs["files"]["src/lanes/c3/latent/c1_sources.json"])
    payload = zlib.decompress(base64.b64decode(bundle["payload"]))
    if hashlib.sha256(payload).hexdigest() != bundle["payload_sha256"]:
        raise ValueError("Unexpected frozen runtime bundle")
    files = json.loads(payload)
    wanted = ("offline_bootstrap_worker.py", "kaggle_runtime.py", "wheels-expected.json")
    setup = dict(ref=REF, bootstrap=inputs["offline_bootstrap"],
                 files={k: files[k] for k in wanted}, files_sha256={k: bundle["files_sha256"][k] for k in wanted})
    if any(digest(setup["files"][k]) != setup["files_sha256"][k] for k in wanted):
        raise ValueError("Unexpected frozen bootstrap files")
    inputs["ref"] = REF
    frozen = pack(gate, inputs, entry)
    envelope.update(ref=REF, frozen_source=frozen, frozen_source_sha256=digest(frozen), runtime_preparation=setup)
    call = "    main(spec, Path('selector_pr5'))"
    if launcher.count(call) != 1:
        raise ValueError("Unexpected registered launcher")
    launcher = launcher.replace(call, "    prepare_runtime(spec['runtime_preparation'], Path('selector_pr5'))\n" + call)
    source = pack(observer + "\n\n" + inspect.getsource(prepare_runtime), envelope, launcher)
    package = dict(previous, ref=REF, request="SC203-20261123-TWO-PM-C1 / C1-190 / C1-228",
                   source_sha256=digest(source), frozen_source_sha256=digest(frozen),
                   registered_source_sha256=digest(pack(original, inputs, entry)), runtime_preparation_report=REPORT,
                   runtime_source_sha256=setup["files_sha256"])
    return source, package


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    source, package = build()
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        (directory / "run.py").write_text(source)
        (directory / "package.json").write_text(json.dumps(package, indent=2) + "\n")
        print(prepare(directory))
