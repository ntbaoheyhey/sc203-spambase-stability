"""Metadata-first sampling and revision-pinned individual audio extraction."""

from __future__ import annotations
from collections import defaultdict, Counter
import io
import json
from pathlib import Path
import re
import urllib.request
import numpy as np
import soundfile as sf
from .common import DATASET, DATA_REV, digest, read_jsonl, sha, write_json


def catalog(directory):
    rows, seen, source_splits = [], set(), defaultdict(set)
    for p in sorted(Path(directory).glob("[0-9]*.json")):
        for ordinal, r in enumerate(read_jsonl(p)):
            meta = r["meta"]
            if isinstance(meta, str):
                meta = json.loads(meta)
            sid, rid = str(meta["source_id"]), str(r["id"])
            if not re.fullmatch(r"[A-Za-z0-9_-]+", rid):
                raise ValueError("Unsafe row ID")
            if rid in seen:
                raise ValueError(f"Duplicate row {rid}")
            seen.add(rid)
            split = meta["split"]
            if split not in {"train", "test", "val", "validation"}:
                raise ValueError(f"Unknown official split {split}")
            source_splits[sid].add(split)
            rows.append(
                {
                    "id": rid,
                    "source_id": sid,
                    "official_split": split,
                    "global_index": len(rows),
                    "shard": f"data/{p.stem}.parquet",
                    "ordinal": ordinal,
                    "input_sr": r["input_sr"],
                    "gt_sr": r["gt_sr"],
                    "prompt": meta["prompt"],
                    "group": "+".join(sorted(meta["degradations"])),
                    "specifics": meta["degradations_specifics"],
                    "genre": meta.get("genre_group", "unknown"),
                    "clip_start": meta["clip_start"],
                    "clip_end": meta["clip_end"],
                    "hidden_clipping": bool(meta.get("hidden_clipping", [False])[0]),
                }
            )
    conflicts = {s: sorted(v) for s, v in source_splits.items() if len(v) > 1}
    if conflicts:
        raise ValueError(
            f"Source IDs cross official splits: {list(conflicts.items())[:8]}"
        )
    if not rows:
        raise ValueError("Empty catalog")
    return rows, {
        "rows": len(rows),
        "sources": len(source_splits),
        "official_row_counts": dict(Counter(r["official_split"] for r in rows)),
        "official_source_counts": dict(
            Counter(next(iter(v)) for v in source_splits.values())
        ),
        "groups": dict(Counter(r["group"] for r in rows)),
        "cross_split_sources": 0,
    }


def select_manifest(rows, sizes, seed=203):
    """Balanced EQ/Dynamics, hash-random sources then one hash-random variant.

    Complete metadata audited first. Official roles preserved. No scores used.
    This is a documented task subset, not the full benchmark.
    """
    candidates = [
        r
        for r in rows
        if r["group"] in {"EQ", "Dynamics"}
        and r["clip_end"] - r["clip_start"] == 30
        and r["input_sr"] == r["gt_sr"] == 44100
        and not r.get("hidden_clipping", False)
        and len(r["specifics"]) == 1
    ]
    picks, assigned = [], set()
    for official, role in [("train", "train"), ("val", "validation"), ("test", "test")]:
        for group, count in [
            ("EQ", (sizes[role] + 1) // 2),
            ("Dynamics", sizes[role] // 2),
        ]:
            if count == 0:
                continue
            by_source = defaultdict(list)
            for r in candidates:
                if (
                    r["official_split"] == official
                    and r["group"] == group
                    and r["source_id"] not in assigned
                ):
                    by_source[r["source_id"]].append(r)
            sources = sorted(
                by_source, key=lambda sid: digest([seed, role, group, sid])
            )
            if len(sources) < count:
                raise ValueError(f"Insufficient sources for {role}/{group}")
            for sid in sources[:count]:
                r = min(
                    by_source[sid], key=lambda row: digest([seed, "variant", row["id"]])
                )
                picks.append(dict(r, split=role))
                assigned.add(sid)
    return sorted(picks, key=lambda r: (r["split"], r["id"])), {
        "seed": seed,
        "sizes": sizes,
        "sampling": "balanced_group_hash_source_then_hash_variant_no_scores",
        "groups": ["EQ", "Dynamics"],
        "dataset": DATASET,
        "revision": DATA_REV,
        "transport": "pinned_revision_individual_audio_assets",
    }


class RangeFile(io.RawIOBase):
    """No silent full-file fallback. Counts real response bytes against shared budget."""

    def __init__(self, url, budget):
        self.url, self.budget, self.pos = url, budget, 0
        req = urllib.request.Request(url, headers={"Range": "bytes=0-3"})
        with urllib.request.urlopen(req, timeout=60) as r:
            if r.status != 206:
                raise RuntimeError("Server must support HTTP Range")
            self.size = int(r.headers["Content-Range"].split("/")[-1])
            magic = r.read()
        if magic != b"PAR1":
            raise ValueError("Not a parquet file")
        self.budget["used"] += len(magic)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (
            offset
            if whence == 0
            else self.pos + offset
            if whence == 1
            else self.size + offset
        )
        if self.pos < 0:
            raise ValueError("negative seek")
        return self.pos

    def read(self, size=-1):
        size = min(self.size - self.pos, size if size >= 0 else self.size)
        if size <= 0:
            return b""
        if self.budget["used"] + size > self.budget["limit"]:
            raise RuntimeError("Transfer budget reached; no full download fallback")
        start = self.pos
        req = urllib.request.Request(
            self.url, headers={"Range": f"bytes={start}-{start + size - 1}"}
        )
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    cr = r.headers.get("Content-Range", "")
                    if r.status != 206 or not cr.startswith(f"bytes {start}-"):
                        raise RuntimeError("Invalid Range response")
                    data = r.read(size + 1)
                self.budget["used"] += len(data)
                if len(data) != size:
                    raise IOError("Truncated/oversized Range response")
                self.pos += size
                return data
            except (TimeoutError, IOError):
                if attempt == 2:
                    raise
        raise RuntimeError("Range read failed")


def viewer_row(row):
    from urllib.parse import urlencode, urlparse

    params = {
        "dataset": DATASET,
        "config": "default",
        "split": "train",
        "offset": row["global_index"],
        "length": 1,
    }
    url = "https://datasets-server.huggingface.co/rows?" + urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as response:
        data = json.load(response)
    item = data["rows"][0]
    r = item["row"]
    meta = r["meta"]
    if isinstance(meta, str):
        meta = json.loads(meta)
    if (
        item["row_idx"] != row["global_index"]
        or r["id"] != row["id"]
        or str(meta["source_id"]) != row["source_id"]
        or meta["split"] != row["official_split"]
        or meta["prompt"] != row["prompt"]
    ):
        raise ValueError("Viewer metadata no longer matches pinned manifest")
    for key in ["input_flac", "gt_flac"]:
        asset = urlparse(r[key][0]["src"])
        expected = f"/cached-assets/{DATASET}/--/{DATA_REV}/--/default/train/{row['global_index']}/{key}/"
        if (
            asset.scheme != "https"
            or asset.netloc != "datasets-server.huggingface.co"
            or not asset.path.startswith(expected)
        ):
            raise ValueError(
                "Asset revision, row or host mismatch; refusing changed data"
            )
    return r


def extract(
    manifest, out, splits=("train", "validation"), max_transfer_gb=20, final_lock=None
):
    if "test" in splits:
        from .final import validate_lock

        validate_lock(final_lock, manifest)
    rows = [r for r in read_jsonl(manifest) if r["split"] in splits]
    if not rows:
        raise ValueError("No selected rows")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    used = 0
    limit = int(max_transfer_gb * 1e9)
    for i, row in enumerate(rows):
        dest = out / row["id"]
        dest.mkdir(exist_ok=True)
        receipt = dest / "audio.json"
        if receipt.exists():
            old = json.loads(receipt.read_text())
            if old["row_sha256"] != digest(row):
                raise ValueError("Stale audio receipt")
            if not all(
                sha(dest / name) == value for name, value in old["sha256"].items()
            ):
                raise ValueError("Corrupt extracted audio")
            continue
        r = viewer_row(row)
        hashes = {}
        for col, name in [("input_flac", "input.flac"), ("gt_flac", "target.flac")]:
            path = dest / name
            tmp = dest / (name + ".part")
            with (
                urllib.request.urlopen(r[col][0]["src"], timeout=120) as response,
                tmp.open("wb") as f,
            ):
                while True:
                    block = response.read(131072)
                    if not block:
                        break
                    used += len(block)
                    if used > limit:
                        raise RuntimeError("Download byte budget reached")
                    f.write(block)
            with sf.SoundFile(tmp) as info:
                if (
                    info.samplerate != 44100
                    or info.channels != 2
                    or info.frames != 30 * 44100
                ):
                    raise ValueError("Expected exact 30s/44.1k/stereo pair")
            tmp.replace(path)
            hashes[name] = sha(path)
        write_json(
            receipt,
            {
                "row_sha256": digest(row),
                "sha256": hashes,
                "revision": DATA_REV,
                "transport": "HF cached-assets revision pinned; selected rows only",
            },
        )
        print(f"download {i + 1}/{len(rows)}; {used / 1e6:.1f} MB", flush=True)
    write_json(
        out / ("download-" + "-".join(splits) + ".json"),
        {
            "manifest_sha256": sha(manifest),
            "transfer_bytes": used,
            "rows": len(rows),
            "splits": list(splits),
        },
    )
    return rows


def load_audio(path):
    a, sr = sf.read(path, dtype="float32", always_2d=True)
    if sr != 44100 or a.shape[1] != 2 or not np.isfinite(a).all():
        raise ValueError(f"Invalid audio {path}")
    return a.T.copy()
