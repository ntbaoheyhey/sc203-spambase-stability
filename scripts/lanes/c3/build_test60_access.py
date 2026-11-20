"""Authorize only hash-pinned metadata associated with C1's released aggregate."""
import hashlib
import json
import subprocess
from pathlib import Path
from guard_c3 import ROOT, guard, validate_release_document


def main():
    guard()
    release_ref = "outputs/lanes/c3/provenance/test60_release.json"
    raw = (ROOT/release_ref).read_bytes()
    release = validate_release_document(json.loads(raw))
    aggregate = release["aggregate_path"]
    assert hashlib.sha256((ROOT/aggregate).read_bytes()).hexdigest() == release["aggregate_sha256"]
    manifest_ref = str(Path(aggregate).parents[2]/"manifest.json")
    source = subprocess.check_output(["git","show",release["source_commit"]+":"+manifest_ref],cwd=ROOT)
    manifest = json.loads(source); assert manifest["status"] == "COMPLETE"
    allowed = {aggregate: release["aggregate_sha256"], manifest_ref: hashlib.sha256(source).hexdigest()}
    for pin in manifest["inputs"]:
        allowed[pin["ref"]] = pin["sha256"]
    for pin in manifest["outputs"]:
        allowed[pin["path"]] = pin["sha256"]
    result = dict(release_sha256=hashlib.sha256(raw).hexdigest(),source_commit=release["source_commit"],
                  allowed_scope="released_test60_independent_verification",allowed_inputs=allowed,
                  no_tuning=True,official_test_authorized=False,science_executed_locally=False)
    (ROOT/"outputs/lanes/c3/provenance/test60_access.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(dict(allowed_input_pins=len(allowed),official_test_authorized=False)))


if __name__ == "__main__":
    main()
