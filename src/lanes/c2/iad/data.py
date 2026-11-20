"""C3-owned manifests; source-balanced, stateless sampling across resumes."""
from __future__ import annotations
from collections import OrderedDict, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import numpy as np
import soundfile as sf
import torch


def file_hash(path):
    h = sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


class AudioManifest:
    def __init__(self, path, expected_hash, split, root, cache_items=8):
        self.path = Path(path)
        if file_hash(path) != expected_hash:
            raise ValueError("C3 manifest SHA256 mismatch")
        self.digest = expected_hash
        self.spec = json.loads(self.path.read_text())
        if split not in ("POOL_TRAIN", "DEV_FIT") or self.spec["split"] != split:
            raise ValueError("C2 only reads POOL_TRAIN/DEV_FIT")
        if self.spec.get("owner") != "C3" or self.spec.get("schema") != 1:
            raise ValueError("Expected schema 1 manifest issued by C3")
        if self.spec["sample_rate"] != 44100 or self.spec["latent_hop"] != 2048:
            raise ValueError("Pinned stereo 44.1 kHz / hop 2048 required")
        self.root = Path(root).resolve()
        self.rows = self.spec["rows"]
        if not self.rows:
            raise ValueError("Empty split")
        self.by_source = defaultdict(list)
        ids = set()
        for row in self.rows:
            key = (str(row["source_id"]), str(row["variant_id"]))
            if key in ids or not row["group"] or not row["degradations"]:
                raise ValueError("Duplicate pair or missing C3 degradation labels")
            ids.add(key)
            self.by_source[key[0]].append(row)
        self.sources = sorted(self.by_source)
        self.cache = OrderedDict()
        self.cache_items = cache_items

    def _path(self, item):
        p = (self.root / item["path"]).resolve()
        if not p.is_relative_to(self.root):
            raise ValueError("Manifest path escapes dataset root")
        return p

    def _read(self, item, latent=False):
        p = self._path(item)
        key = (str(p), item["sha256"], latent)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        if file_hash(p) != item["sha256"]:
            raise ValueError("Mounted file hash mismatch")
        if latent:
            if item.get("layout") != "CT" or item.get("hop") != 2048:
                raise ValueError("Latent must explicitly bind CT layout and hop")
            value = np.load(p, allow_pickle=False)
            if value.ndim != 2 or value.shape[0] != 64:
                raise ValueError("Expected 64,T latent .npy")
        else:
            value, sr = sf.read(p, dtype="float32", always_2d=True)
            if sr != 44100 or value.shape[1] != 2:
                raise ValueError("No implicit resampling, mono duplication or normalization")
            value = value.T
        if not np.isfinite(value).all():
            raise ValueError("Nonfinite input")
        result = torch.from_numpy(np.array(value, dtype=np.float32, copy=True))
        self.cache[key] = result
        while len(self.cache) > self.cache_items:
            self.cache.popitem(last=False)
        return result

    def crop(self, row, *, start, frames, latent_source, no_x):
        c = self._read(row["clean"])
        x = None if no_x else self._read(row["degraded"])
        z = self._read(row["latent"], latent=True) if latent_source == "sonic" else None
        supports = [c.shape[-1], row["support_samples"]]
        if x is not None:
            supports.append(x.shape[-1])
        if z is not None:
            supports.append(z.shape[-1] * 2048)
        length = frames * 2048
        if start < 0 or start % 2048 or start + length > min(supports):
            raise ValueError("Crop exceeds common native support")
        sl = slice(start, start+length)
        return (c[:, sl].clone(), None if x is None else x[:, sl].clone(),
                None if z is None else z[:, start//2048:start//2048+frames].clone())

    def sample(self, seed, index, *, frames, latent_source, no_x):
        rng = random.Random(f"{seed}:{index}")
        source = self.sources[rng.randrange(len(self.sources))]
        rows = self.by_source[source]
        row = rows[rng.randrange(len(rows))]
        support = int(row["support_samples"])
        maximum = support//2048 - frames
        if maximum < 0:
            raise ValueError("Source too short: C3 must declare eligibility, no silent replacement")
        start = rng.randrange(maximum+1)*2048
        values = self.crop(row, start=start, frames=frames, latent_source=latent_source, no_x=no_x)
        return values, dict(source_id=source, variant_id=row["variant_id"],
                            start_sample=start, frames=frames, group=row["group"])


def assert_source_disjoint(train, dev):
    if set(train.sources) & set(dev.sources):
        raise ValueError("POOL_TRAIN and DEV_FIT overlap by source")
