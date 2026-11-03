"""Fetch only published JSON metadata, never audio or model weights."""

import concurrent.futures as cf
import json
from pathlib import Path
import time
import urllib.request
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from sonic_refine.common import DATASET, DATA_REV, sha, write_json, now

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def fetch(i):
    p = out / f"{i:05d}.json"
    url = f"https://huggingface.co/datasets/{DATASET}/resolve/{DATA_REV}/{p.name}"
    if not p.exists():
        for attempt in range(4):
            try:
                data = urllib.request.urlopen(url, timeout=45).read()
                rows = [json.loads(x) for x in data.splitlines()]
                if not rows:
                    raise ValueError("Empty metadata")
                p.with_suffix(".part").write_bytes(data)
                p.with_suffix(".part").replace(p)
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(attempt + 1)
    rows = [json.loads(x) for x in p.read_text().splitlines()]
    return {
        "path": p.name,
        "sha256": sha(p),
        "bytes": p.stat().st_size,
        "rows": len(rows),
    }


start = now()
with cf.ThreadPoolExecutor(max_workers=12) as pool:
    result = []
    for r in pool.map(fetch, range(1, 1895)):
        result.append(r)
        if len(result) % 100 == 0:
            print("metadata", len(result), "/1894", flush=True)
write_json(
    out / "receipt.json",
    {
        "dataset": DATASET,
        "revision": DATA_REV,
        "started_utc": start,
        "ended_utc": now(),
        "audio_accessed": False,
        "files": result,
    },
)
print("metadata complete:", len(result), sum(x["bytes"] for x in result), flush=True)
