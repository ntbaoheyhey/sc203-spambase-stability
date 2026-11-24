"""Small explicit contracts for C3 inputs and C2 matched DFT0 budgets."""
import hashlib
import json
import math
from pathlib import PurePosixPath
import re
from src.lanes.c4.baselines.v33_precision import validate_precision

SM5_COMMIT = "cdf43061f2474e54ec91bd0b4903eb3e5d15a229"
DEGRADATIONS = set("airy boom bright clarity dark mud warm vocal mic xband small big mix real clip volume comp punch stereo".split())
BUDGET_FIELDS = (
    "iad_commit", "round_id", "latent_kind", "latent_manifest_sha256",
    "pool_train_manifest_sha256", "sample_order_sha256", "seed", "crop",
    "optimizer", "optimizer_steps", "learning_rate", "schedule", "warmup_steps",
    "batch_size", "gradient_accumulation", "losses", "precision", "gradient_clip",
    "validation_cadence", "checkpoint_policy", "initial_decoder_sha256",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value, size=64):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{"+str(size)+r"}", value), "Invalid hash/commit")
    return value


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def validate_fit(manifest):
    require(manifest.get("schema") == "sc203-c4-fit-input-v1", "Unknown input schema")
    require(manifest.get("study") == "v33" and manifest.get("data_owner") == "C3", "Not C3 v33 data")
    require(manifest.get("split") == "DEV_FIT" and manifest.get("official_split") == "train", "Only DEV_FIT from TRAIN is admitted")
    for key in ("c3_contract_sha256", "cohort_sha256"):
        digest(manifest.get(key))
    for key in ("c3_commit", "harness_commit"):
        digest(manifest.get(key), 40)
    require(manifest.get("sm5_commit") == SM5_COMMIT, "S must use the pinned SM5")
    validate_precision(manifest.get("sm5_precision"))
    geometry = manifest.get("waveform", {})
    require(geometry.get("sample_rate") == 44100 and geometry.get("channels") == 2, "C3 stereo 44.1 kHz contract required")
    require(geometry.get("frames") == 1320960 and geometry.get("input_frames") == 1323000,
            "C3 full clip1323000 and scoring prefix1320960 must stay distinct")
    require(geometry.get("export") == "FLOAT" and geometry.get("confirmed_by") == "C3", "C3 must confirm the common export before a run")
    rows = manifest.get("rows")
    require(isinstance(rows, list) and len(rows) > 0, "No DEV_FIT rows")
    ids = set()
    for row in rows:
        key = row.get("pair_id")
        require(isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]+", key) and key not in ids, "Unsafe/duplicate pair ID")
        ids.add(key)
        require(isinstance(row.get("source_id"), str) and bool(row["source_id"]), "Missing source ID")
        labels = row.get("degradations")
        require(isinstance(labels, list) and 0 < len(labels) == len(set(labels)) and set(labels) <= DEGRADATIONS, "Unknown or duplicate degradation labels")
        require(isinstance(row.get("prompt"), str) and bool(row["prompt"]), "Missing common prompt")
        require(type(row.get("seed")) is int and row["seed"] == 0, "Only the fixed seed is registered")
        for arm in ("X", "S", "V"):
            pin = row.get("inputs", {}).get(arm, {})
            path = PurePosixPath(pin.get("path", ""))
            require(str(path) not in ("", ".") and not path.is_absolute() and ".." not in path.parts
                    and not any(c in str(path) for c in "*?[]\\"), "Invalid mounted input path")
            digest(pin.get("sha256"))
            require(pin.get("sample_rate") == 44100 and pin.get("channels") == 2, "Input geometry disagrees with contract")
            require(type(pin.get("frames")) is int and pin["frames"] == geometry["input_frames"],
                    "Full C3 input is required; no truncation or padding before model inference")
            require(pin.get("subtype") in {"PCM_16", "PCM_24", "PCM_32", "FLOAT"}, "Input storage subtype must be pinned")
            if arm in {"S", "V"}:
                require(pin["subtype"] == {"S": "PCM_16", "V": "FLOAT"}[arm],
                        "Use author S PCM16 and Cv FLOAT; S_FLOAT is a separate parity artifact")
    return manifest


def validate_budget(iad, dft0):
    for record in (iad, dft0):
        require(set(BUDGET_FIELDS) <= set(record), "Incomplete C2 budget recipe")
        digest(record["iad_commit"], 40)
        for key in ("latent_manifest_sha256", "pool_train_manifest_sha256", "sample_order_sha256", "initial_decoder_sha256"):
            digest(record[key])
        for key in ("optimizer_steps", "batch_size", "gradient_accumulation"):
            require(type(record[key]) is int and record[key] > 0, "Invalid optimizer budget")
        lr = record["learning_rate"]
        require(isinstance(lr, (int, float)) and not isinstance(lr, bool) and math.isfinite(lr) and lr > 0, "Invalid learning rate")
        require(record["latent_kind"] in ("E2_ORACLE", "E3_REALISTIC"), "Unknown latent experiment")
        require(isinstance(record.get("trainable_parameters"), dict) and bool(record["trainable_parameters"]), "Disclose actual trainable parameter groups")
    require(iad.get("no_x") is False and dft0.get("no_x") is True, "DFT0 must disable direct X conditioning")
    mismatches = [key for key in BUDGET_FIELDS if iad[key] != dft0[key]]
    require(not mismatches, "Unmatched DFT0 fields: "+", ".join(mismatches))
    return {"matched_fields": list(BUDGET_FIELDS),
            "recipe_sha256": canonical_hash({key: iad[key] for key in BUDGET_FIELDS}),
            "trainable_parameters_equal": iad["trainable_parameters"] == dft0["trainable_parameters"],
            "scope": "Metadata budget equality; runtime --no-x independence must also be tested by C2"}
