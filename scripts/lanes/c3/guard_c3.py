"""C3-only filesystem, lease, package and science-access guards."""
import hashlib
import json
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
    accounts=[a for lane in ("C1","C2","C3") for a in record["leases"][lane]]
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


def validate_bundle(folder, manifest):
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
        assert "test60" not in ref.lower() and "/v29-test-" not in ref, "Test60 sealed"
        assert "official-test" not in ref.lower(), "F8 not granted"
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
