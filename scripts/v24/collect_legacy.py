"""Thu trạng thái và kết quả nhỏ của job đã tồn tại; không submit/recover."""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
import requests
from kaggle_access import authenticate, output_pages

account = sys.argv[1]
api = authenticate(account)
for p in sorted(Path("outputs/v24/jobs").glob("*/manifest.json")):
    manifest = json.loads(p.read_text())
    if manifest["account"] != account:
        continue
    ref = manifest["kernel_ref"]
    status = api.kernels_status(ref).status.name
    manifest["previous_status"] = manifest["status"]
    manifest["status"] = status
    manifest["observed_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["new_submissions"] = 0
    manifest["outputs"] = []
    target = {"f0-bound-mount-check/result.json", "blend-parallel-scored/result.json"}
    pages = output_pages(api, ref)
    first = next(pages)
    if first.log:
        log = re.sub(r"https?://[^\s]*[?][^\s]*", "<redacted-query-url>", first.log)
        (p.parent / "kernel.log").write_text(log)
    if status == "COMPLETE":
        for item in first.files:
            if item.file_name not in target:
                continue
            response = requests.get(item.url, stream=True, timeout=60)
            if response.status_code != 200:
                raise RuntimeError(f"Small output HTTP {response.status_code}")
            raw = bytearray()
            for chunk in response.iter_content(65536):
                raw.extend(chunk)
                if len(raw) > 5_000_000:
                    raise RuntimeError("Small-output size cap")
            out = p.parent / item.file_name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(raw)
    for out in sorted(p.parent.rglob("*")):
        if out.is_file() and out != p and out.name != "output_listing.json":
            manifest["outputs"].append({"path": str(out), "bytes": out.stat().st_size,
                                        "sha256": hashlib.sha256(out.read_bytes()).hexdigest()})
    p.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"ref": ref, "status": status, "small_files": len(manifest["outputs"])}), flush=True)
