"""Check one development example: asset audio versus original parquet PCM."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import io
import urllib.request
import numpy as np
import soundfile as sf
import pyarrow.parquet as pq
from sonic_refine.data import RangeFile, viewer_row
from sonic_refine.common import read_jsonl, write_json, DATASET, DATA_REV, now

row = next(
    r for r in read_jsonl("configs/kaggle/manifest.jsonl") if r["split"] == "train"
)
print("Training row only", row["id"], flush=True)
v = viewer_row(row)
assets = {}
for col in ["input_flac", "gt_flac"]:
    data = urllib.request.urlopen(v[col][0]["src"], timeout=90).read()
    assets[col] = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)[0]
    print("downloaded selected asset", col, len(data), flush=True)
budget = {"used": 0, "limit": 600000000}
with RangeFile(
    f"https://huggingface.co/datasets/{DATASET}/resolve/{DATA_REV}/{row['shard']}",
    budget,
) as f:
    pf = pq.ParquetFile(f, pre_buffer=False)
    ids = pf.read(columns=["id"]).column("id").to_pylist()
    assert ids[row["ordinal"]] == row["id"]
    results = {}
    for col in ["input_flac", "gt_flac"]:
        table = pf.read(columns=[col])
        raw = table.slice(row["ordinal"], 1).to_pylist()[0][col]
        if isinstance(raw, dict):
            raw = raw["bytes"]
        original, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        compare = assets[col]
        results[col] = {
            "shape": list(original.shape),
            "sr": sr,
            "pcm_equal": bool(np.array_equal(original, compare)),
            "max_abs_difference": float(np.max(np.abs(original - compare))),
        }
        del table
        print(col, results[col], flush=True)
write_json(
    "docs/kaggle/transport_check.json",
    {
        "utc": now(),
        "row_id": row["id"],
        "official_split": "train",
        "source_revision": DATA_REV,
        "selected_train_pcm": results,
        "parquet_transport_bytes": budget["used"],
        "unselected_rows_decoded": False,
        "note": "Parquet diagnostic reads compressed column blocks, potentially containing other splits; only this train row was decoded or compared. Production downloader requests only selected pinned audio assets.",
    },
)
if not all(x["pcm_equal"] for x in results.values()):
    raise SystemExit("Asset PCM differs; do not use preview transport as original data")
