"""Atomic resume of learned state, optimizer, scaler, RNG and recipe."""
from pathlib import Path
import os
import random
import torch


def save_checkpoint(path, model, optimizer, scaler, *, recipe, step, elapsed_seconds, progress=None):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    state = dict(schema=1, learned=model.learned_state(), optimizer=optimizer.state_dict(),
                 scaler=scaler.state_dict(), recipe=recipe, step=step, progress=progress or {},
                 elapsed_seconds=elapsed_seconds, rng_torch=torch.get_rng_state(),
                 rng_python=random.getstate(),
                 rng_cuda=torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [])
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("wb") as stream:
        torch.save(state, stream)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def load_checkpoint(path, model, optimizer, scaler, *, recipe, expected_sha256, progress=None):
    from .data import file_hash
    if file_hash(path) != expected_sha256:
        raise ValueError("Resume checkpoint hash mismatch")
    # Only our own hash-bound checkpoint; never load an untrusted pickle.
    state = torch.load(path, map_location="cpu", weights_only=False)
    if state["schema"] != 1 or state["recipe"] != recipe:
        raise ValueError("Resume recipe differs: create an explicit new run instead")
    model.load_learned_state(state["learned"])
    optimizer.load_state_dict(state["optimizer"])
    scaler.load_state_dict(state["scaler"])
    torch.set_rng_state(state["rng_torch"])
    random.setstate(state["rng_python"])
    if progress is not None:
        progress.update(state.get("progress", {}))
    if state["rng_cuda"]:
        if not torch.cuda.is_available() or len(state["rng_cuda"]) != torch.cuda.device_count():
            raise ValueError("Resume CUDA device topology differs")
        torch.cuda.set_rng_state_all(state["rng_cuda"])
    return state["step"], state["elapsed_seconds"]
