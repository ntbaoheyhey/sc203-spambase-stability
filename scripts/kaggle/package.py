"""Build small private upload bundle; excludes weights, audio and legacy artifacts."""

import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
output = Path(sys.argv[1])
output.parent.mkdir(parents=True, exist_ok=True)
files = []
for folder in [
    "src/sonic_refine",
    "vendor/sonicmaster",
    "configs/kaggle",
    "scripts/kaggle",
    "docs/kaggle",
    "tests/kaggle",
    "notebooks/kaggle",
]:
    files.extend(
        p
        for p in (ROOT / folder).rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and p.suffix not in {".pyc", ".zip"}
    )
with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):
        z.write(p, "sc203_sonicmaster/" + str(p.relative_to(ROOT)))
    hashes = {
        str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in files
    }
    z.writestr(
        "sc203_sonicmaster/BUNDLE_MANIFEST.json",
        json.dumps({"files": hashes}, indent=2),
    )
print(output, output.stat().st_size, "bytes", len(files), "files")
