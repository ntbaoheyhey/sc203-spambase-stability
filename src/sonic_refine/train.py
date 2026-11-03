"""Resumable cached-head training. Test rows are rejected before audio access."""

import csv
from pathlib import Path
import time
import numpy as np
import torch
from .common import digest, read_json, read_jsonl, write_json, sha, source_digest
from .data import load_audio
from .refiner import Refiner, losses


def validate_rows(rows, allowed):
    if not rows or any(r["split"] not in allowed for r in rows):
        raise ValueError("Split violation")
    for r in rows:
        expected = {"train": "train", "validation": "val", "test": "test"}[r["split"]]
        if r["official_split"] != expected:
            raise ValueError("Wrong official split")


def verify_cache(row, audio_root, cache_root):
    p = Path(cache_root) / row["id"]
    rec = read_json(p / "cache.json")
    if rec["identity"]["row"] != row:
        raise ValueError("Cached row metadata differs")
    if rec["identity_sha256"] != digest(rec["identity"]):
        raise ValueError("Cache identity hash differs")
    if rec["identity"]["settings"]["source_sha256"] != source_digest():
        raise ValueError("Cache code changed")
    for name, h in rec["files"].items():
        if sha(p / name) != h:
            raise ValueError("Corrupt cache")
    for key, name in [("input_sha", "input.flac"), ("target_sha", "target.flac")]:
        if sha(Path(audio_root) / row["id"] / name) != rec["identity"][key]:
            raise ValueError("Audio changed since cache")
    return sha(p / "cache.json")


def cache_settings(rows, cache_root):
    settings = [
        read_json(Path(cache_root) / r["id"] / "cache.json")["identity"]["settings"]
        for r in rows
    ]
    if not settings or any(s != settings[0] for s in settings):
        raise ValueError("Mixed baseline settings")
    return settings[0]


def get_pair(row, audio_root, cache_root):
    a = Path(audio_root) / row["id"]
    c = Path(cache_root) / row["id"]
    y = np.load(c / "baseline.npy", allow_pickle=False)
    n = y.shape[-1]
    x = load_audio(a / "input.flac")
    target = load_audio(a / "target.flac")
    ny = np.load(c / "noop_baseline.npy", allow_pickle=False)
    if min(x.shape[-1], target.shape[-1]) < n or ny.shape != y.shape:
        raise ValueError("Cached waveform support mismatch")
    return (
        x[..., :n],
        y,
        target[..., :n],
        np.load(c / "prompt.npy", allow_pickle=False),
        ny,
        np.load(c / "noop_prompt.npy", allow_pickle=False),
    )


def train(
    manifest,
    audio_root,
    cache_root,
    out,
    config,
    device="cuda:0",
    resume=False,
    heartbeat=None,
):
    rows = [r for r in read_jsonl(manifest) if r["split"] == "train"]
    validate_rows(rows, {"train"})
    sources = {r["source_id"] for r in rows}
    val = [r for r in read_jsonl(manifest) if r["split"] == "validation"]
    if sources & {r["source_id"] for r in val}:
        raise ValueError("Train/validation source leakage")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lock = {
        "config": config,
        "manifest_sha256": sha(manifest),
        "code_sha256": source_digest(),
        "baseline_settings": cache_settings(rows, cache_root),
        "cache_receipts": {
            r["id"]: verify_cache(r, audio_root, cache_root) for r in rows
        },
    }
    identity = digest(lock)
    if (out / "lock.json").exists():
        if read_json(out / "lock.json") != lock:
            raise ValueError("Training lock differs")
        if not resume:
            raise FileExistsError("Training output exists; use explicit resume")
    else:
        write_json(out / "lock.json", lock)
    torch.manual_seed(config["seed"])
    torch.set_num_threads(4)
    model = Refiner(**config["head"]).to(device)
    opt = torch.optim.AdamW(
        model.parameters(),
        lr=config["learning_rate"],
        weight_decay=config["weight_decay"],
    )
    generator = torch.Generator().manual_seed(config["seed"])
    start_step = 0
    steps = config["steps"]
    chunk = int(config["chunk_seconds"] * 44100)
    if resume and (out / "latest.pt").exists():
        ck = torch.load(out / "latest.pt", map_location="cpu", weights_only=True)
        if ck["identity"] != identity:
            raise ValueError("Checkpoint identity differs")
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["optimizer"])
        generator.set_state(ck["generator"])
        torch.set_rng_state(ck["torch_rng"])
        start_step = ck["step"]
    log = out / "steps.csv"
    # Remove only duplicate log suffix from this resumable run after last durable checkpoint.
    if resume and log.exists():
        previous = list(csv.DictReader(log.open()))
        previous = [r for r in previous if int(r["step"]) <= start_step]
        with log.open("w", newline="") as f:
            w = csv.DictWriter(
                f,
                fieldnames=[
                    "step",
                    "loss",
                    "mrstft",
                    "attribute",
                    "identity",
                    "wall_seconds",
                ],
            )
            w.writeheader()
            w.writerows(previous)
    beginning = time.perf_counter()
    model.train()
    for step in range(start_step, steps):
        tensors = [[], [], [], [], [], []]
        groups = []
        for _ in range(config["batch_size"]):
            row = rows[int(torch.randint(len(rows), (1,), generator=generator))]
            pair = get_pair(row, audio_root, cache_root)
            length = pair[0].shape[-1]
            if length < chunk:
                raise ValueError("Training clip shorter than crop")
            offset = int(torch.randint(length - chunk + 1, (1,), generator=generator))
            for i, a in enumerate(pair):
                tensors[i].append(
                    torch.from_numpy(
                        a[..., offset : offset + chunk] if i in {0, 1, 2, 4} else a
                    )
                )
            groups.append(0 if row["group"] == "EQ" else 1)
        x, y, target, prompt, ny, nprompt = [torch.stack(t).to(device) for t in tensors]
        pred = model(x, y, prompt)
        ident = model(target, ny, nprompt) if config["identity_weight"] else None
        terms = losses(
            pred, target, x, ident, target, torch.tensor(groups, device=device)
        )
        loss = (
            terms["mrstft"] * config["mrstft_weight"]
            + terms["attribute"] * config["attribute_weight"]
            + terms["identity"] * config["identity_weight"]
        )
        if not torch.isfinite(loss):
            raise ValueError("Nonfinite training loss")
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), config["grad_clip"])
        opt.step()
        record = {
            "step": step + 1,
            "loss": float(loss.detach()),
            **{k: float(v.detach()) for k, v in terms.items()},
            "wall_seconds": time.perf_counter() - beginning,
        }
        new = not log.exists()
        with log.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(record))
            if new:
                w.writeheader()
            w.writerow(record)
            f.flush()
        if (step + 1) % config["checkpoint_every"] == 0 or step + 1 == steps:
            ck = {
                "model": model.state_dict(),
                "optimizer": opt.state_dict(),
                "generator": generator.get_state(),
                "torch_rng": torch.get_rng_state(),
                "step": step + 1,
                "identity": identity,
                "config": config,
                "provenance": {
                    "manifest_sha256": sha(manifest),
                    "code_sha256": source_digest(),
                    "baseline_settings": lock["baseline_settings"],
                },
            }
            tmp = out / "latest.tmp"
            torch.save(ck, tmp)
            tmp.replace(out / "latest.pt")
            if heartbeat is not None:
                heartbeat()
            print(f"step {step + 1}/{steps}, loss={record['loss']:.5f}", flush=True)
    write_json(
        out / "training.json",
        {
            "status": "completed",
            "steps": steps,
            "parameters": sum(p.numel() for p in model.parameters()),
            "checkpoint_sha256": sha(out / "latest.pt"),
            "identity": identity,
        },
    )
    return out / "latest.pt"


def load_head(path, device):
    ck = torch.load(path, map_location="cpu", weights_only=True)
    model = Refiner(**ck["config"]["head"]).to(device)
    model.load_state_dict(ck["model"])
    model.eval()
    return model, ck["config"]
