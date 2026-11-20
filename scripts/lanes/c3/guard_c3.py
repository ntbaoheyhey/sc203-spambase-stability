"""C3-only filesystem, lease, package and science-access guards."""
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[3]
LANES = Path.home()/"Documents/ChatGPT/sc203-lanes"
PREFIXES = ("docs/lanes/c3/", "scripts/lanes/c3/", "src/lanes/c3/",
            "tests/lanes/c3/", "outputs/lanes/c3/")
JOB_ROOT = ROOT/"outputs/lanes/c3/jobs"


def lease_record():
    record=json.loads((LANES/"ACCOUNT_LEASES.json").read_text())
    assert record["authority"]=="C1" and record["version"]>=1
    accounts=[a for lane in record["leases"] for a in record["leases"][lane]]
    assert len(accounts)==len(set(accounts)), "Overlapping leases"
    return record


def validate_identity(record, account=None, kernel_ref=None):
    if account is not None:
        assert account in record["leases"]["C3"], "Account not leased to C3"
    if kernel_ref is not None:
        assert account is not None and kernel_ref.startswith(account+"/sc203-c3-"), "Wrong lane kernel"
    return record


def guard(account=None, kernel_ref=None, folder=None):
    assert not any(p.is_file() for p in (ROOT/"STOP",LANES/"STOP_ALL",LANES/"STOP_C3")), "Active C3 STOP"
    assert shutil.disk_usage(ROOT).free>=50_000_000_000, "Disk below50GB"
    branch=subprocess.check_output(["git","branch","--show-current"],cwd=ROOT,text=True).strip()
    assert branch=="lane/c3-verify", "Wrong C3 branch"
    assert Path.cwd().resolve()==ROOT.resolve(), "Run from C3 worktree root"
    if folder is not None:
        folder=Path(folder).resolve()
        assert folder.is_relative_to(JOB_ROOT.resolve()) and folder.parent==JOB_ROOT.resolve(), "Outside C3 job root"
        assert folder.name.startswith("c3-"), "Wrong C3 job name"
    return validate_identity(lease_record(),account,kernel_ref)


def committed(path):
    path=Path(path)
    rel=path.resolve().relative_to(ROOT.resolve()).as_posix()
    raw=path.read_bytes()
    assert subprocess.check_output(["git","show","HEAD:"+rel],cwd=ROOT)==raw, "Uncommitted input: "+rel
    return raw


def validate_release_document(record):
    message = record["message"]
    assert re.fullmatch(r"## [^\n]+ FROM C1 TO C3 ID C1-006 TYPE VERDICT", message.splitlines()[0])
    assert message.count("\n## ") == 0, "Release must contain exactly one message"
    assert record["message_id"] == "C1-006" and record["from"] == "C1" and record["type"] == "VERDICT"
    assert hashlib.sha256(message.encode()).hexdigest() == record["message_sha256"]
    assert record["source_commit"] in message and record["aggregate_sha256"] in message
    return record


def load_test60_authority():
    release_raw = committed(ROOT/"outputs/lanes/c3/provenance/test60_release.json")
    release = validate_release_document(json.loads(release_raw))
    raw = committed(ROOT/"outputs/lanes/c3/provenance/test60_access.json")
    authority = json.loads(raw)
    assert authority["release_sha256"] == hashlib.sha256(release_raw).hexdigest()
    assert authority["source_commit"] == release["source_commit"]
    assert hashlib.sha256(committed(ROOT/release["aggregate_path"])).hexdigest() == release["aggregate_sha256"]
    subprocess.run(["git","merge-base","--is-ancestor",release["source_commit"],"HEAD"],cwd=ROOT,check=True,capture_output=True)
    authority["authorization_sha256"] = hashlib.sha256(raw).hexdigest()
    return authority


def validate_science_pin(pin, manifest, authority=None):
    ref = pin["ref"]; normalized = ref.lower().replace("_", "-")
    assert not any(x in normalized for x in ("official-test", "official/test", "officialtest")), "F8 not granted"
    assert not Path(ref).is_absolute() and ".." not in Path(ref).parts, "Unsafe input path"
    if "test60" not in normalized and "/v29-test-" not in normalized:
        return True
    assert manifest.get("science_scope") == "released_test60_independent_verification", "Test60 scope not authorized"
    authority = load_test60_authority() if authority is None else authority
    assert manifest.get("test60_authorization_sha256") == authority["authorization_sha256"], "Release pin missing or changed"
    assert authority["allowed_inputs"].get(ref) == pin["sha256"], "Input outside released aggregate provenance"
    return True


def current_campaign_allowed(manifest):
    """Retire prepared v32 submissions while retaining historical evidence."""
    if (ROOT / 'docs/lanes/c3/REQUEST_C3_v33.md').is_file():
        return manifest.get('campaign') == 'v33' and manifest.get('task') in {
            'D.1', 'D.2', 'D.3', 'D.4', 'D.5', 'D.6', 'D.7', 'D.8'}
    return True


def validate_bundle(folder, manifest):
    assert current_campaign_allowed(manifest), 'v33 supersedes new v32 submissions'
    folder=Path(folder)
    guard(manifest["account"],manifest["kernel_ref"],folder)
    for p in (folder/"run.py",folder/"manifest.json",folder/"kernel-metadata.json"):
        committed(p)
    meta=json.loads((folder/"kernel-metadata.json").read_text())
    assert meta["is_private"] is True and meta["id"]==manifest["kernel_ref"]
    assert not meta.get("competition_sources"), "Official competition input forbidden"
    assert meta["id"].startswith(manifest["account"]+"/sc203-c3-")
    assert hashlib.sha256((folder/"run.py").read_bytes()).hexdigest()==manifest["script_sha256"]
    for pin in manifest.get("inputs",[]):
        ref=pin["ref"]
        validate_science_pin(pin, manifest)
        raw=committed(ROOT/ref)
        assert hashlib.sha256(raw).hexdigest()==pin["sha256"], "Input hash mismatch: "+ref
    for ref,digest in manifest.get("source_hashes",{}).items():
        assert ref.startswith(("src/lanes/c3/","scripts/lanes/c3/")), "Analysis source outside C3"
        assert hashlib.sha256(committed(ROOT/ref)).hexdigest()==digest, "Source hash mismatch: "+ref
    assert (folder/"run.py").stat().st_size <= 1_000_000, "Kaggle source cap"
    clean=manifest["clean_room_commit"]
    subprocess.run(["git","merge-base","--is-ancestor",clean,"origin/lane/c3-verify"],cwd=ROOT,check=True,capture_output=True)
    from account_pool_c3 import ready_accounts
    assert manifest.get("bootstrap") is True or manifest["account"] in ready_accounts(), "Bootstrap required"
    return True
