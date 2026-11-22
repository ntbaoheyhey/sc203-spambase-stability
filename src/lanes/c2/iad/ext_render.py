"""Render a pinned H-C1 transfer shard using X, its row labels and predicted PR5 latent."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
import soundfile as sf

from .data import file_hash
from .nct_contract import SHAPE, SUPPORT

CHECKPOINT = "5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db"
ARM = "IAD_PLABELS_VSTEM_SONIC_w0500"
FRAMES = 1323000
RATE = 44100
EFFECTS = ("dark", "xband", "comp", "volume")


def canonical_hash(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked_file(root, pin):
    if isinstance(root, dict):
        root = root[pin["ref"]]
    relative = Path(pin["path"])
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root.resolve()):
        raise ValueError("Input outside its release")
    if pin.get("sha256") and file_hash(path) != pin["sha256"]:
        raise ValueError("Content differs from its release: " + str(relative))
    return path


def native_audio(path, *, require_float=False, pcm_hash=None):
    with sf.SoundFile(path) as stream:
        if (len(stream), stream.channels, stream.samplerate) != (FRAMES, 2, RATE):
            raise ValueError("Expected full native stereo 30-second audio")
        if require_float and stream.subtype != "FLOAT":
            raise ValueError("Expected the internal FLOAT representation")
        wave = stream.read(dtype="float32", always_2d=True)
    if not np.isfinite(wave).all():
        raise ValueError("Nonfinite audio")
    if pcm_hash and sha256(wave.astype("<f4", copy=False).tobytes()).hexdigest() != pcm_hash:
        raise ValueError("Decoded PCM differs from its release")
    return wave


def predicted_chunks(path):
    with np.load(path, allow_pickle=False) as arrays:
        value = arrays["z_hat"]
    if value.dtype != np.float32 or list(value.shape) != SHAPE or not np.isfinite(value).all():
        raise ValueError("Expected finite PR5 z_hat in float32 NCT [2,64,645]")
    return value


def compare_float(actual, reference):
    delta = actual[:SUPPORT[1]].astype(np.float64) - reference[:SUPPORT[1]]
    return {"max_abs": float(np.max(np.abs(delta))), "rms": float(np.sqrt(np.mean(delta**2))),
            "above_one_lsb": int(np.count_nonzero(np.abs(delta) > 1 / 32768))}


class FrozenHC1:
    def __init__(self, checkpoint, vae_dir):
        import torch
        from .render import load_render_checkpoint
        from .round2 import VocalCache
        from .vendor.fullsong_chunking import make_vae_native_geometry

        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        torch.backends.cudnn.benchmark = False
        torch.set_num_threads(2)
        self.device = "cuda:0"
        self.model, recipe, step = load_render_checkpoint(checkpoint, CHECKPOINT, vae_dir, self.device)
        if ((step, recipe["latent_source"], self.model.prompt_mode, self.model.vocal_mode) !=
                (2000, "sonic", "labels", "stem") or self.model.no_x or self.model.hop != 2048):
            raise ValueError("Expected the frozen H-C1 architecture and training step")
        self.geometry = make_vae_native_geometry(self.model.hop, 645, RATE)
        self.vocals = VocalCache(self.device)

    def __call__(self, x, predicted, effect, check_off):
        import torch
        from .render import render_waveform
        from .round2 import type_vector

        original = torch.from_numpy(x.T.copy())
        # Separate the whole degraded mixture before native PR5 chunking.
        stem = self.vocals.extract(original)[None].to(self.device)
        degraded = original.to(self.device)
        extras = {"vocal": stem, "labels": type_vector([effect], self.device)}
        strengths = [0.0, 0.5] if check_off else [0.5]
        # With explicit z_hat, the first waveform argument supplies only the native geometry.
        # Using X in both slots keeps clean audio entirely outside the inference path.
        return render_waveform(self.model, degraded, degraded, self.geometry, strengths,
                               latent_chunks=torch.from_numpy(predicted), conditioning=extras)


def validate_rows(rows, split):
    if split not in {"DEV_FIT", "EXT"} or not rows:
        raise ValueError("Expected a nonempty development fixture or external shard")
    seen = set()
    for row in rows:
        key = row["row_id"]
        if not key or key in (".", "..") or Path(key).name != key or key in seen:
            raise ValueError("Unsafe or duplicate row_id")
        if (row["split"] != split or not row["source_id"] or not row["prompt"].strip()
                or row["effect"] not in EFFECTS):
            raise ValueError("Unexpected source, prompt, effect or split: " + key)
        seen.add(key)


def reusable(directory, identity, row):
    record = json.loads((directory / "row.json").read_text())
    if (record["input_identity"] != identity or record["row_id"] != row["row_id"]
            or record["source_id"] != row["source_id"] or record["checkpoint_sha256"] != CHECKPOINT
            or record["arm"] != ARM or record["w"] != 0.5):
        raise ValueError("Different inputs, code or frozen system")
    if file_hash(directory / "H-C1.wav") != record["sha256"]:
        raise ValueError("Incomplete or changed prior waveform")
    return record


def render_rows(spec, root, output, decoder, *, previous=None, reference_root=None, rows=None):
    rows = spec["rows"] if rows is None else rows
    validate_rows(rows, spec["split"])
    items = output / "items"
    items.mkdir(parents=True, exist_ok=True)
    complete, errors = [], []
    for row in rows:
        key = row["row_id"]
        start = monotonic()
        try:
            x_path = checked_file(root, row["x"])
            z_path = checked_file(root, row["z_hat"])
            x_hash = row["x"].get("sha256") or file_hash(x_path)
            latent_hash = row["z_hat"].get("sha256") or file_hash(z_path)
            # A resumed C3 job can republish identical X and latent bytes under its own private ref.
            # Keep the input content and registered row as the identity across these mount changes.
            binding = [key, row["source_id"], row["split"], row["effect"], row["prompt"], x_hash, latent_hash]
            if spec["split"] == "DEV_FIT":
                binding.extend([row["s_float"]["sha256"], row["hc1_reference"]["sha256"]])
            identity = canonical_hash([spec["system"], spec["design_commit"], spec["recipe_sha256"], binding])
            target = items / key
            prior_problem = None
            prior_dirs = [target]
            if previous is not None:
                prior_dirs.append(previous / "items" / key)
            for old in prior_dirs:
                if not (old / "row.json").is_file():
                    continue
                try:
                    record = reusable(old, identity, row)
                except (OSError, KeyError, ValueError) as error:
                    prior_problem = str(error)
                    continue
                if old != target:
                    target.mkdir(exist_ok=True)
                    # Publish the metadata only after its waveform is durable in the new output.
                    with TemporaryDirectory(dir=target) as temporary:
                        staged = Path(temporary) / "H-C1.wav"
                        shutil.copyfile(old / "H-C1.wav", staged)
                        staged.replace(target / "H-C1.wav")
                        meta = Path(temporary) / "row.json"
                        meta.write_text(json.dumps(record))
                        meta.replace(target / "row.json")
                complete.append(dict(record, reused=True, elapsed_s=monotonic()-start))
                break
            else:
                x = native_audio(x_path, pcm_hash=row["x"].get("pcm_float32_sha256"))
                predicted = predicted_chunks(z_path)
                fixture = spec["split"] == "DEV_FIT"
                rendered = decoder(x, predicted, row["effect"], fixture)
                wave, diagnostics = rendered[0.5]
                checks = {}
                if fixture:
                    original = native_audio(checked_file(root, row["s_float"]), require_float=True)
                    baseline = native_audio(checked_file(reference_root, row["hc1_reference"]), require_float=True)
                    checks = {"off_vs_s_float": compare_float(rendered[0.0][0], original),
                              "on_vs_frozen_render": compare_float(wave, baseline)}
                target.mkdir(exist_ok=True)
                with TemporaryDirectory(dir=target) as temporary:
                    staged = Path(temporary) / "H-C1.wav"
                    sf.write(staged, wave, RATE, subtype="FLOAT")
                    reloaded = native_audio(staged, require_float=True)
                    if not np.array_equal(reloaded, wave):
                        raise ValueError("FLOAT export changed its samples")
                    record = {"row_id": key, "source_id": row["source_id"], "split": spec["split"],
                              "effect": row["effect"], "prompt": row["prompt"], "arm": ARM, "w": 0.5,
                              "checkpoint_sha256": CHECKPOINT, "input_identity": identity,
                              "x_sha256": x_hash, "latent_sha256": latent_hash,
                              "path": f"items/{key}/H-C1.wav", "sha256": file_hash(staged),
                              "pcm_float32_sha256": sha256(reloaded.astype("<f4", copy=False).tobytes()).hexdigest(),
                              "frames": FRAMES, "sample_rate": RATE, "channels": 2, "export": "FLOAT",
                              "score_support": SUPPORT, "render_s": monotonic()-start, **diagnostics, **checks}
                    if prior_problem:
                        record["prior_output_rejected"] = prior_problem
                    staged.replace(target / "H-C1.wav")
                    meta = Path(temporary) / "row.json"
                    meta.write_text(json.dumps(record))
                    meta.replace(target / "row.json")
                complete.append(dict(record, reused=False, elapsed_s=monotonic()-start))
        except Exception as error:
            errors.append({"row_id": key, "error": type(error).__name__, "detail": str(error),
                           "elapsed_s": monotonic()-start})
    return complete, errors
