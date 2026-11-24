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


def c3_waveform_rows(spec, split, split_lock_sha256):
    """Read C3's released stage result without rewriting its membership or hashes."""
    if (spec.get("campaign") != "v33" or spec.get("status") != "COMPLETE"
            or spec.get("failures") or not split_lock_sha256
            or spec.get("split_lock_sha256") != split_lock_sha256):
        raise ValueError("Incomplete C3 waveform release or different split lock")
    records = spec["rows"]
    if not records or spec["n_complete"] != len(records) or spec["n_requested"] != len(records):
        raise ValueError("C3 release membership is incomplete")
    rows = []
    for record in records:
        if (record["split"] != split or record["inner_split"] != "train"
                or record["split_lock_sha256"] != split_lock_sha256
                or record["sample_rate"] != 44100 or record["channels"] != 2):
            raise ValueError("C3 record violates split or native audio contract")
        row_id = record["row_id"]
        if Path(row_id).name != row_id or row_id in ("", ".", ".."):
            raise ValueError("Unsafe C3 row ID")
        start, end = record["score_support"]
        if start != 0 or end <= start or end > record["frames"] or end % 2048:
            raise ValueError("C3 support must be native, unpadded and aligned to the latent hop")
        files = {item["name"]: item for item in record["files"]}
        if len(files) != len(record["files"]):
            raise ValueError("Duplicate C3 files")
        def item(arm):
            source = files[arm+".flac"]
            if source["sha256"] != record[arm+"_flac_sha256"]:
                raise ValueError("C3 file and record hashes differ")
            return dict(path=str(Path("items")/row_id/source["name"]),
                        sha256=source["sha256"], bytes=source["bytes"],
                        frames=record["frames"], pcm_float32_sha256=record[arm+"_pcm_float32_sha256"])
        rows.append(dict(source_id=str(record["source_id"]), variant_id=row_id,
                         row_id=row_id, group="+".join(record["groups"]), groups=record["groups"],
                         degradations=record["types"], support_samples=end,
                         clean=item("C"), degraded=item("X"), c3_record=record))
    return rows


class AudioManifest:
    def __init__(self, path, expected_hash, split, root, cache_items=8, split_lock_sha256=None):
        self.path = Path(path)
        if file_hash(path) != expected_hash:
            raise ValueError("C3 manifest SHA256 mismatch")
        self.digest = expected_hash
        self.spec = json.loads(self.path.read_text())
        if split not in ("POOL_TRAIN", "DEV_FIT"):
            raise ValueError("C2 only reads POOL_TRAIN/DEV_FIT")
        if self.spec.get("campaign") == "v33":
            self.rows = c3_waveform_rows(self.spec, split, split_lock_sha256)
        else:
            # Synthetic fixtures and the earlier explicit tensor contract only.
            if self.spec.get("owner") != "C3" or self.spec.get("schema") != 1 or self.spec["split"] != split:
                raise ValueError("Expected C3 manifest for the requested split")
            if self.spec["sample_rate"] != 44100 or self.spec["latent_hop"] != 2048:
                raise ValueError("Pinned stereo 44.1 kHz / hop 2048 required")
            self.rows = self.spec["rows"]
        self.root = Path(root).resolve()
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
        if "bytes" in item and p.stat().st_size != item["bytes"]:
            raise ValueError("Mounted file byte count differs")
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
            if "frames" in item and value.shape[0] != item["frames"]:
                raise ValueError("Decoded native length differs from C3 record")
            if "pcm_float32_sha256" in item and sha256(value.tobytes()).hexdigest() != item["pcm_float32_sha256"]:
                raise ValueError("Decoded float32 waveform differs from C3 hash")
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

    def fixed_probes(self, seed, frames, maximum_sources=8):
        """One fixed window per source; fixed before training and unchanged on resume."""
        probes = []
        for source in self.sources[:maximum_sources]:
            rng = random.Random(f"probe:{seed}:{source}")
            rows = self.by_source[source]
            row = rows[rng.randrange(len(rows))]
            maximum = int(row["support_samples"])//2048 - frames
            if maximum < 0:
                raise ValueError("Fixed probe source is too short")
            probes.append(dict(source_id=source, variant_id=row["variant_id"],
                               start_sample=rng.randrange(maximum+1)*2048, frames=frames))
        return probes


def assert_source_disjoint(train, dev):
    if set(train.sources) & set(dev.sources):
        raise ValueError("POOL_TRAIN and DEV_FIT overlap by source")


def load_manifest(path, expected_hash, split, root, *, latent_source,
                  split_lock_sha256, contract_sha256=None, x_source="x"):
    """Select a released schema explicitly; never reinterpret overlapping NCT as CT."""
    if latent_source == "oracle":
        if x_source != "x":
            raise ValueError("Oracle manifest requires the original input condition")
        if contract_sha256 is not None:
            raise ValueError("Oracle training uses waveform releases, without a latent contract")
        return AudioManifest(path, expected_hash, split, root,
                             split_lock_sha256=split_lock_sha256)
    if latent_source != "sonic" or not contract_sha256:
        raise ValueError("Practical Sonic training requires a pinned NCT contract")
    from .chunked_data import ChunkedAudioManifest
    return ChunkedAudioManifest(path, expected_hash, split, root,
                               split_lock_sha256=split_lock_sha256,
                               contract_sha256=contract_sha256, x_source=x_source)
