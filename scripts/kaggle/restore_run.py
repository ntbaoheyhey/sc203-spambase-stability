"""Verify an exported run without overwriting progress on repeated notebook cells."""

import hashlib
import json
from pathlib import Path
import sys
import zipfile

archive = Path(sys.argv[1])
root = Path(sys.argv[2])
root.mkdir(parents=True, exist_ok=True)
marker = root / "RESTORED_FROM.json"
with zipfile.ZipFile(archive) as z:
    raw = z.read("sc203_run/EXPORT_MANIFEST.json")
    identity = hashlib.sha256(raw).hexdigest()
    if marker.exists():
        if json.loads(marker.read_text())["export_manifest_sha256"] != identity:
            raise SystemExit(
                "Current session already restored another export; start a fresh session rather than overwrite progress."
            )
        print("Already restored this export; retaining current progress.")
        sys.exit(0)
    pending = root / "RESTORE_PENDING.json"
    if (
        pending.exists()
        and json.loads(pending.read_text())["export_manifest_sha256"] != identity
    ):
        raise SystemExit(
            "Another restore is incomplete; preserve it before switching exports."
        )
    if not pending.exists() and any(
        (root / name).exists()
        for name in ["audio", "cache", "train", "campaign", "TEST_CONSUMPTION.json"]
    ):
        raise SystemExit(
            "Live run exists; refusing to overwrite it from an older export."
        )
    manifest = json.loads(raw)
    expected = {"sc203_run/" + name for name in manifest} | {
        "sc203_run/EXPORT_MANIFEST.json"
    }
    if set(z.namelist()) != expected:
        raise ValueError("Archive members differ from manifest")
    for name in manifest:
        if not (root / name).resolve().is_relative_to(root.resolve()):
            raise ValueError("Unsafe path")
    pending.write_text(json.dumps({"export_manifest_sha256": identity}) + "\n")
    for name in manifest:
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with z.open("sc203_run/" + name) as source, dest.open("wb") as target:
            h = hashlib.sha256()
            for block in iter(lambda: source.read(1 << 20), b""):
                target.write(block)
                h.update(block)
        if h.hexdigest() != manifest[name]:
            raise ValueError("Export hash mismatch: " + name)
    (root / "EXPORT_MANIFEST.json").write_bytes(raw)
marker.write_text(json.dumps({"export_manifest_sha256": identity}) + "\n")
pending.unlink(missing_ok=True)
print("Verified restored run:", root)
