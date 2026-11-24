"""Export run evidence without credentials or downloaded backbone weights."""

from pathlib import Path
import hashlib
import json
import sys
import zipfile
import shutil

root = Path(sys.argv[1])
dest = Path(sys.argv[2])
include = [
    "audio",
    "cache",
    "train",
    "no_preservation",
    "validation",
    "events",
    "calibration.json",
    "final-lock.json",
    "final",
    "TEST_CONSUMPTION.json",
    "campaign",
    "report",
    "profile.json",
    "train.log",
    "no_preservation.log",
    "preflight",
]
files = []
for name in include:
    p = root / name
    if p.is_file() and not p.is_symlink():
        files.append(p)
    elif p.is_dir():
        files.extend(
            x
            for x in p.rglob("*")
            if x.is_file() and not x.is_symlink() and x.suffix not in {".tmp", ".part"}
        )
files = sorted(set(files))
size = sum(p.stat().st_size for p in files)
if size > 19_000_000_000:
    raise SystemExit(
        "Export exceeds conservative 19 GB saved-output budget; retain run files and split archive explicitly."
    )
dest.parent.mkdir(parents=True, exist_ok=True)
if shutil.disk_usage(dest.parent).free < size + 100_000_000:
    raise SystemExit("Insufficient space for an atomic export; preserve run files.")
partial = dest.with_suffix(".zip.part")
with zipfile.ZipFile(partial, "w", zipfile.ZIP_STORED, allowZip64=True) as z:
    for p in files:
        z.write(p, "sc203_run/" + str(p.relative_to(root)))
    z.writestr(
        "sc203_run/EXPORT_MANIFEST.json",
        json.dumps(
            {
                str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in files
            }
        ),
    )
partial.replace(dest)
print(
    dest, dest.stat().st_size, "bytes; only saved working outputs survive the session"
)
