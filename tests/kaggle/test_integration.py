"""Synthetic execution checks. These are not SonicMaster quality measurements."""

import copy
import importlib
import json
import subprocess
import sys
import numpy as np
import pytest
import soundfile as sf
import torch
from sonic_refine.common import (
    ROOT,
    write_json,
    write_jsonl,
    read_json,
    sha,
    digest,
    source_digest,
)
from sonic_refine.backend import baseline_settings
from sonic_refine.evaluate import evaluate, final_statistics
from sonic_refine.final import create_lock, open_test


def fixture_campaign(tmp_path):
    rows = []
    t = np.arange(8820) / 44100
    clean = np.stack([np.sin(2 * np.pi * 440 * t), np.sin(2 * np.pi * 448 * t)]).astype(
        "float32"
    ) * (0.08 + 0.04 * np.sin(2 * np.pi * 8 * t))
    for i, role in enumerate(["train", "validation", "test"]):
        row = {
            "id": f"fixture_{i}",
            "source_id": str(i),
            "split": role,
            "official_split": {"validation": "val"}.get(role, role),
            "group": "Dynamics",
            "specifics": ["comp"],
            "prompt": "Restore dynamics",
        }
        rows.append(row)
        a = tmp_path / "audio" / row["id"]
        c = tmp_path / "cache" / row["id"]
        a.mkdir(parents=True)
        c.mkdir(parents=True)
        for name, value in [("input.flac", clean * 2), ("target.flac", clean)]:
            sf.write(a / name, value.T, 44100, subtype="PCM_24")
        arrays = {
            "baseline.npy": clean * 1.5,
            "roundtrip.npy": clean * 2,
            "prompt.npy": np.zeros(1024, np.float32),
            "noop_baseline.npy": clean * 1.05,
            "noop_prompt.npy": np.zeros(1024, np.float32),
        }
        for name, value in arrays.items():
            np.save(c / name, value.astype("float32"), allow_pickle=False)
        identity = {
            "row": row,
            "settings": baseline_settings(),
            "input_sha": sha(a / "input.flac"),
            "target_sha": sha(a / "target.flac"),
        }
        write_json(
            c / "cache.json",
            {
                "identity": identity,
                "identity_sha256": digest(identity),
                "files": {n: sha(c / n) for n in arrays},
            },
        )
    manifest = tmp_path / "manifest.jsonl"
    write_jsonl(manifest, rows)
    cfg = read_json(ROOT / "configs/kaggle/refiner.json")
    cfg.update(steps=4, batch_size=1, chunk_seconds=0.1, checkpoint_every=1)
    cfg["head"].update(width=4, depth=1)
    return manifest, cfg


def test_train_resume_validation_lock_test_export(tmp_path, monkeypatch):
    module = importlib.import_module("sonic_refine.train")
    manifest, cfg = fixture_campaign(tmp_path)
    full = module.train(
        manifest, tmp_path / "audio", tmp_path / "cache", tmp_path / "train", cfg, "cpu"
    )
    original = module.get_pair
    calls = 0

    def interrupted(*args):
        nonlocal calls
        calls += 1
        if calls == 3:
            raise RuntimeError("simulated interruption")
        return original(*args)

    monkeypatch.setattr(module, "get_pair", interrupted)
    with pytest.raises(RuntimeError, match="interruption"):
        module.train(
            manifest,
            tmp_path / "audio",
            tmp_path / "cache",
            tmp_path / "resumed",
            cfg,
            "cpu",
        )
    monkeypatch.setattr(module, "get_pair", original)
    resumed = module.train(
        manifest,
        tmp_path / "audio",
        tmp_path / "cache",
        tmp_path / "resumed",
        cfg,
        "cpu",
        resume=True,
    )
    for key, tensor in torch.load(full, weights_only=True)["model"].items():
        torch.testing.assert_close(
            tensor, torch.load(resumed, weights_only=True)["model"][key], rtol=0, atol=0
        )
    noid = copy.deepcopy(cfg)
    noid["identity_weight"] = 0
    control = module.train(
        manifest,
        tmp_path / "audio",
        tmp_path / "cache",
        tmp_path / "no_preservation",
        noid,
        "cpu",
    )
    heads = {"refiner": full, "no_preservation": control}
    val = tmp_path / "validation"
    evaluate(manifest, tmp_path / "audio", tmp_path / "cache", val, heads, device="cpu")
    original_score = sha(val / "scores.jsonl")
    evaluate(manifest, tmp_path / "audio", tmp_path / "cache", val, heads, device="cpu")
    assert sha(val / "scores.jsonl") == original_score
    with pytest.raises(ValueError, match="settings changed"):
        evaluate(
            manifest,
            tmp_path / "audio",
            tmp_path / "cache",
            val,
            heads,
            device="cpu",
            alphas=(0.5,),
        )
    lock_path = tmp_path / "final-lock.json"
    create_lock(manifest, val / "summary.json", heads, lock_path)
    lock = open_test(lock_path, manifest, tmp_path, heads, baseline_settings())
    alpha = float(lock["scalar_blend"].split("_")[1])
    evaluation_module = importlib.import_module("sonic_refine.evaluate")
    constraint = evaluation_module.retained_constraint

    def fail_test_blend(records, method):
        ok, details = constraint(records, method)
        return (False if method.startswith("blend_") else ok), details

    # A test-side constraint failure must not erase/reselect the validation control.
    monkeypatch.setattr(evaluation_module, "retained_constraint", fail_test_blend)
    evaluate(
        manifest,
        tmp_path / "audio",
        tmp_path / "cache",
        tmp_path / "final",
        heads,
        split="test",
        device="cpu",
        alphas=(alpha,),
        final_lock=lock,
    )
    final_summary = read_json(tmp_path / "final/summary.json")
    assert final_summary["selected_scalar_blend"] == lock["scalar_blend"]
    assert final_summary["selection_source"] == "locked_validation"
    assert not final_summary["methods"][lock["scalar_blend"]]["constraint_met"]
    monkeypatch.setattr(evaluation_module, "retained_constraint", constraint)
    stats = final_statistics(
        tmp_path / "final/scores.jsonl", blend=lock["scalar_blend"]
    )
    assert len(stats["comparisons"]) == 3
    write_json(tmp_path / "final/statistics.json", stats)
    export = tmp_path / "export.zip"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts/kaggle/export_run.py"),
            str(tmp_path),
            str(export),
        ],
        check=True,
        capture_output=True,
    )
    import zipfile

    with zipfile.ZipFile(export) as z:
        hashes = json.loads(z.read("sc203_run/EXPORT_MANIFEST.json"))
        assert "TEST_CONSUMPTION.json" in hashes
        assert "train/latest.pt" in hashes
        for name, expected in hashes.items():
            import hashlib

            assert hashlib.sha256(z.read("sc203_run/" + name)).hexdigest() == expected
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/kaggle/report.py"), str(tmp_path)],
        check=True,
        capture_output=True,
    )
    assert set(read_json(tmp_path / "report/hypotheses.json")) == {"H1", "H2", "H3"}
    assert (tmp_path / "report/method-scores.png").stat().st_size > 0
    assert (
        "final/statistics.json"
        in read_json(tmp_path / "report/report-receipt.json")["inputs"]
    )
    restored = tmp_path / "restored"
    command = [
        sys.executable,
        str(ROOT / "scripts/kaggle/restore_run.py"),
        str(export),
        str(restored),
    ]
    subprocess.run(command, check=True, capture_output=True)
    assert sha(restored / "train/latest.pt") == sha(full)
    (restored / "train/latest.pt").write_bytes(b"new progress")
    subprocess.run(command, check=True, capture_output=True)
    assert (restored / "train/latest.pt").read_bytes() == b"new progress"
    (tmp_path / "cache/fixture_0/prompt.npy").write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="Corrupt cache"):
        module.train(
            manifest,
            tmp_path / "audio",
            tmp_path / "cache",
            tmp_path / "corrupt",
            cfg,
            "cpu",
        )


def test_fake_test_lock_rejected_before_audio(tmp_path):
    from sonic_refine.data import extract

    with pytest.raises(ValueError, match="valid final lock"):
        extract(
            tmp_path / "missing.jsonl",
            tmp_path / "audio",
            splits=("test",),
            final_lock={},
        )


def test_code_digest_is_stable():
    assert source_digest() == source_digest()


def test_common_prefix_uses_same_support_for_all_audio(tmp_path):
    from sonic_refine.train import get_pair
    from sonic_refine.common import read_jsonl

    manifest, _ = fixture_campaign(tmp_path)
    row = read_jsonl(manifest)[0]
    for name in ["baseline.npy", "roundtrip.npy", "noop_baseline.npy"]:
        p = tmp_path / "cache" / row["id"] / name
        np.save(p, np.load(p)[..., :7000], allow_pickle=False)
    pair = get_pair(row, tmp_path / "audio", tmp_path / "cache")
    assert all(pair[i].shape == (2, 7000) for i in [0, 1, 2, 4])
    assert sf.info(tmp_path / "audio" / row["id"] / "input.flac").frames == 8820
