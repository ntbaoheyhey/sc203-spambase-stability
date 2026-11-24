"""Development evaluation, scalar control selection and source-level summaries."""

from pathlib import Path
import time
import numpy as np
import torch
from .common import (
    read_json,
    read_jsonl,
    write_json,
    write_jsonl,
    sha,
    source_digest,
    digest,
)
from .data import load_audio
from .train import validate_rows, verify_cache, load_head, cache_settings
from .refiner import infer_chunks
from .metrics import scores, retained_constraint, paired_summary, METRIC_CONFIG


@torch.inference_mode()
def evaluate(
    manifest,
    audio_root,
    cache_root,
    out,
    checkpoints=None,
    split="validation",
    device="cuda:0",
    alphas=(0, 0.25, 0.5, 0.75, 1),
    final_lock=None,
    heartbeat=None,
):
    if split == "test":
        from .final import validate_lock

        validate_lock(final_lock, manifest)
    rows = [r for r in read_jsonl(manifest) if r["split"] == split]
    validate_rows(rows, {split})
    settings = cache_settings(rows, cache_root)
    checkpoint_hashes = {k: sha(p) for k, p in (checkpoints or {}).items()}
    identity = {
        "split": split,
        "manifest_sha256": sha(manifest),
        "checkpoint_sha256": checkpoint_hashes,
        "code_sha256": source_digest(),
        "baseline_settings": settings,
        "metric_config": METRIC_CONFIG,
        "alphas": list(alphas),
        "final_lock": digest(final_lock) if final_lock else None,
        "cache_receipts": {
            r["id"]: verify_cache(r, audio_root, cache_root) for r in rows
        },
    }
    if split == "test" and (
        settings != final_lock["baseline_settings"]
        or checkpoint_hashes != final_lock["checkpoints"]
        or list(alphas) != [float(final_lock["scalar_blend"].split("_")[1])]
    ):
        raise ValueError("Evaluation differs from final lock")
    for path in (checkpoints or {}).values():
        ck = torch.load(path, map_location="cpu", weights_only=True)
        expected = {
            "manifest_sha256": sha(manifest),
            "code_sha256": source_digest(),
            "baseline_settings": settings,
        }
        if ck.get("provenance") != expected:
            raise ValueError("Checkpoint provenance differs")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "evaluation-lock.json").exists():
        if read_json(out / "evaluation-lock.json") != identity:
            raise ValueError("Evaluation settings changed")
    else:
        write_json(out / "evaluation-lock.json", identity)
    heads = {name: load_head(p, device) for name, p in (checkpoints or {}).items()}
    progress = (
        read_json(out / "progress.json")
        if (out / "progress.json").exists()
        else {"records": [], "noop": []}
    )
    records = progress["records"]
    noop = progress["noop"]
    if [r["id"] for r in records] != [r["id"] for r in rows[: len(records)]] or len(
        records
    ) != len(noop):
        raise ValueError("Invalid evaluation resume state")
    for row in rows[len(records) :]:
        verify_cache(row, audio_root, cache_root)
        a = Path(audio_root) / row["id"]
        c = Path(cache_root) / row["id"]
        x = load_audio(a / "input.flac")
        target = load_audio(a / "target.flac")
        y = np.load(c / "baseline.npy", allow_pickle=False)
        n = y.shape[-1]
        if min(x.shape[-1], target.shape[-1]) < n:
            raise ValueError("Audio shorter than fixed VAE support")
        x = x[..., :n]
        target = target[..., :n]
        prompt = np.load(c / "prompt.npy", allow_pickle=False)
        methods = {
            "input": x,
            "baseline": y,
            "vae_roundtrip": np.load(c / "roundtrip.npy", allow_pickle=False),
        }
        for alpha in alphas:
            methods[f"blend_{alpha:g}"] = x + alpha * (y - x)
        timings = {}
        for name, (model, cfg) in heads.items():
            started = time.perf_counter()
            tensor = lambda v: torch.from_numpy(v).unsqueeze(0).to(device)
            methods[name] = (
                infer_chunks(
                    model,
                    tensor(x),
                    tensor(y),
                    tensor(prompt),
                    chunk=int(cfg["chunk_seconds"] * 44100),
                )
                .squeeze(0)
                .cpu()
                .numpy()
            )
            timings[name] = time.perf_counter() - started
        record = {
            "id": row["id"],
            "source_id": row["source_id"],
            "group": row["group"],
            "specifics": row["specifics"],
            "head_seconds": timings,
            "evaluated_seconds": n / 44100,
            "methods": {
                name: scores(pred, target, row) for name, pred in methods.items()
            },
        }
        records.append(record)
        # Separate clean/no-op harmful-change diagnostics; never treat as extra songs.
        ny = np.load(c / "noop_baseline.npy", allow_pickle=False)
        nprompt = np.load(c / "noop_prompt.npy", allow_pickle=False)
        noops = {"baseline": ny}
        for name, (model, cfg) in heads.items():
            tensor = lambda v: torch.from_numpy(v).unsqueeze(0).to(device)
            noops[name] = (
                infer_chunks(
                    model,
                    tensor(target),
                    tensor(ny),
                    tensor(nprompt),
                    chunk=int(cfg["chunk_seconds"] * 44100),
                )
                .squeeze(0)
                .cpu()
                .numpy()
            )
        noop.append(
            {
                "source_id": row["source_id"],
                "id": row["id"],
                "methods": {
                    name: scores(pred, target, row) for name, pred in noops.items()
                },
            }
        )
        write_json(out / "progress.json", {"records": records, "noop": noop})
        if heartbeat is not None:
            heartbeat()
        print(f"evaluate {split}: {len(records)}/{len(rows)}", flush=True)
    write_jsonl(out / "scores.jsonl", records)
    write_jsonl(out / "noop.jsonl", noop)
    summary = {}
    for method in records[0]["methods"]:
        ok, attributes = retained_constraint(records, method)
        source_values = {}
        for r in records:
            source_values.setdefault(r["source_id"], []).append(
                r["methods"][method]["mel_ssim"]
            )
        summary[method] = {
            "mean_source_ssim": float(
                np.mean([np.mean(v) for v in source_values.values()])
            ),
            "constraint_met": ok,
            "attributes": attributes,
            "n_sources": len(source_values),
            "parameters": sum(p.numel() for p in heads[method][0].parameters())
            if method in heads
            else 0,
            "mean_head_rtf": float(
                np.mean(
                    [
                        r["head_seconds"][method] / r["evaluated_seconds"]
                        for r in records
                    ]
                )
            )
            if method in heads
            else None,
        }
    feasible_blends = [
        m for m in summary if m.startswith("blend_") and summary[m]["constraint_met"]
    ]
    best = (
        max(feasible_blends, key=lambda k: summary[k]["mean_source_ssim"])
        if feasible_blends
        else None
    )
    if split == "test":
        best = final_lock["scalar_blend"]
    write_json(
        out / "summary.json",
        {
            "split": split,
            "manifest_sha256": sha(manifest),
            "methods": summary,
            "selected_scalar_blend": best,
            "selection_valid": best is not None,
            "selection_source": "locked_validation"
            if split == "test"
            else "validation",
            "checkpoint_sha256": checkpoint_hashes,
            "code_sha256": source_digest(),
            "baseline_settings": settings,
            "metric_config": METRIC_CONFIG,
        },
    )
    from .analysis import diagnostics

    write_json(out / "diagnostics.json", diagnostics(records, noop))
    return summary


def final_statistics(
    score_file, method="refiner", blend="blend_1", no_preservation="no_preservation"
):
    records = read_jsonl(score_file)
    family = {
        c: paired_summary(records, method, c)
        for c in ["baseline", blend, no_preservation]
    }
    ordered = sorted(family, key=lambda c: family[c]["p_unadjusted"])
    running = 0
    for rank, c in enumerate(ordered):
        running = max(
            running, min(1, (len(ordered) - rank) * family[c]["p_unadjusted"])
        )
        family[c]["p_holm"] = running
    feasible, attrs = retained_constraint(records, method)
    return {
        "comparisons": family,
        "restoration_constraint_met": feasible,
        "attributes": attrs,
        "H1_point_threshold_met": family["baseline"]["mean_delta"] >= 0.03,
        "H2_point_threshold_met": family[blend]["mean_delta"] >= 0.02,
        "scope": "source-cluster exploratory subset; report CI and multi-seed completeness separately",
    }


def multiseed_statistics(score_file, blend):
    """Average metrics over fixed seeds per source; do not count seeds as songs."""
    import copy

    records = read_jsonl(score_file)
    names = records[0]["methods"]
    seeds = ["", "_s1203", "_s2203"]
    if not all(
        "refiner" + s in names and "no_preservation" + s in names for s in seeds
    ):
        return {"status": "incomplete", "required_seeds": [203, 1203, 2203]}
    averaged = copy.deepcopy(records)
    for row, original in zip(averaged, records):
        for kind in ["refiner", "no_preservation"]:
            variants = [original["methods"][kind + s] for s in seeds]
            row["methods"][kind] = {
                "mel_ssim": float(np.mean([v["mel_ssim"] for v in variants])),
                "wave_mae": float(np.mean([v["wave_mae"] for v in variants])),
                "attributes": {
                    key: float(np.mean([v["attributes"][key] for v in variants]))
                    for key in variants[0]["attributes"]
                },
            }
    family = {
        c: paired_summary(averaged, "refiner", c)
        for c in ["baseline", blend, "no_preservation"]
    }
    running = 0
    for rank, key in enumerate(sorted(family, key=lambda c: family[c]["p_unadjusted"])):
        running = max(running, min(1, (3 - rank) * family[key]["p_unadjusted"]))
        family[key]["p_holm"] = running
    ok, attributes = retained_constraint(averaged, "refiner")
    from .analysis import mean_by_source

    seed_means = {
        kind: [mean_by_source(records, kind + suffix, "mel_ssim") for suffix in seeds]
        for kind in ["refiner", "no_preservation"]
    }
    return {
        "status": "completed",
        "seed_sensitivity": {
            kind: {
                "means": values,
                "sample_sd": float(np.std(values, ddof=1)),
                "range": [min(values), max(values)],
            }
            for kind, values in seed_means.items()
        },
        "seeds": [203, 1203, 2203],
        "comparisons": family,
        "restoration_constraint_met": ok,
        "attributes": attributes,
        "per_seed": {
            str(seed): paired_summary(records, "refiner" + suffix, "baseline")
            for seed, suffix in zip([203, 1203, 2203], seeds)
        },
        "estimand": "per-source mean of metric across seeds; not an audio ensemble; CI resamples sources only",
    }
