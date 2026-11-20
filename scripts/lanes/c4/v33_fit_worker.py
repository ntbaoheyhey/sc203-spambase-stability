"""Kaggle-only fixed BLEND/M1 outputs for C3 scoring; no reference audio reads."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def main(spec):
    input_root = Path("/") / "kaggle/input"
    if not input_root.is_dir():
        raise RuntimeError("Scientific waveform execution stays on Kaggle")
    started = time.perf_counter()
    for name, expected in spec["source_hashes"].items():
        if sha(name) != expected:
            raise ValueError("Source pin changed")
    import importlib.metadata
    import numpy as np
    import soundfile as sf
    import torch
    from src.lanes.c4.baselines.v33_contract import canonical_hash, validate_fit
    from src.lanes.c4.baselines.v33_transforms import ALPHA_TENTHS, blend, m1, wave
    torch.set_num_threads(2)
    manifest = validate_fit(spec["input_manifest"])
    if canonical_hash(manifest) != spec["input_manifest_sha256"]:
        raise ValueError("Input manifest changed")
    out = Path("c4-v33-fit")
    out.mkdir(exist_ok=False)
    support = manifest["waveform"]["frames"]
    records = []
    for row in manifest["rows"]:
        inputs, input_receipts = {}, {}
        for arm in ("X", "S", "V"):
            pin = row["inputs"][arm]
            hits = [p for p in input_root.rglob(pin["path"]) if p.is_file() and sha(p) == pin["sha256"]]
            if len(hits) != 1:
                raise ValueError("Missing or ambiguous pinned input: "+arm)
            if sf.info(hits[0]).subtype != pin["subtype"]:
                raise ValueError("Input subtype differs from the pinned C3 representation")
            value, sr = sf.read(hits[0], dtype="float32", always_2d=True)
            wave(value)
            if sr != pin["sample_rate"] or value.shape != (pin["frames"], pin["channels"]):
                raise ValueError("Waveform geometry changed")
            pcm_hash = hashlib.sha256(value.astype("<f4").tobytes()).hexdigest()
            if pin.get("pcm_float32_sha256"):
                if pcm_hash != pin["pcm_float32_sha256"]:
                    raise ValueError("Decoded C3 input changed")
            input_receipts[arm] = dict(pin, pcm_float32_sha256=pcm_hash)
            inputs[arm] = value[:support].copy()  # C3's fixed support, never shortest-input fitting.
        folder = out / row["pair_id"]
        folder.mkdir()
        pair_started = time.perf_counter()
        outputs = {}
        candidates = ((f"BLEND_{a:02d}", blend(inputs["X"], inputs["S"], a)) for a in ALPHA_TENTHS)
        for label, value in candidates:
            target = folder / (label+".wav")
            sf.write(target, value, 44100, subtype="FLOAT")
            readback, sr = sf.read(target, dtype="float32", always_2d=True)
            if sr != 44100 or not np.array_equal(readback, value):
                raise ValueError("FLOAT transport changed waveform")
            outputs[label] = dict(path=target.as_posix(), sha256=sha(target), frames=support, channels=2,
                                  pcm_float32_sha256=hashlib.sha256(readback.astype("<f4").tobytes()).hexdigest(),
                                  scoring_support=[0, support],
                                  sample_rate=44100, subtype="FLOAT", peak=float(np.abs(value).max()))
        value, fit_record = m1(inputs["X"], inputs["V"], inputs["S"], row["degradations"])
        target = folder / "M1.wav"
        sf.write(target, value, 44100, subtype="FLOAT")
        readback, sr = sf.read(target, dtype="float32", always_2d=True)
        if sr != 44100 or not np.array_equal(readback, value):
            raise ValueError("M1 FLOAT transport changed waveform")
        outputs["M1"] = dict(path=target.as_posix(), sha256=sha(target), frames=support, channels=2,
                             pcm_float32_sha256=hashlib.sha256(readback.astype("<f4").tobytes()).hexdigest(),
                             scoring_support=[0, support],
                             sample_rate=44100, subtype="FLOAT", peak=float(np.abs(value).max()))
        record = {key: row[key] for key in ("pair_id", "source_id", "degradations", "prompt", "seed")}
        endpoint_hashes = {label: hashlib.sha256(inputs[arm].astype("<f4").tobytes()).hexdigest()
                           for label, arm in (("BLEND_00", "S"), ("BLEND_10", "X"))}
        if any(outputs[label]["pcm_float32_sha256"] != h for label, h in endpoint_hashes.items()):
            raise ValueError("Blend endpoint differs from the decoded input prefix")
        record.update(inputs=input_receipts, outputs=outputs, m1=fit_record,
                      scoring_support=[0, support], endpoint_prefix_pcm_sha256=endpoint_hashes,
                      wall_s=time.perf_counter()-pair_started)
        records.append(record)
        (folder/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    result = dict(status="COMPLETE_C4_V33_FIT", all_pass=True, split="DEV_FIT", rows=records,
                  input_manifest_sha256=spec["input_manifest_sha256"], source_hashes=spec["source_hashes"],
                  n_sources=len({row["source_id"] for row in records}), n_pairs=len(records),
                  metric_calls=0, clean_waveform_reads=0, gpu_h=0, wall_s=time.perf_counter()-started,
                  packages={name: importlib.metadata.version(name) for name in ("numpy", "torch", "soundfile")})
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
