"""Regression checks for source selection, exact pass accounting and resume integrity."""

import numpy as np
import pytest

from sonic_panel.b0 import PASSES, ALPHAS, SAMPLES, append_event, summarize, validation_subset, verify_receipt
from sonic_refine.common import read_jsonl, sha, write_json, ROOT


def test_validation_is_nested_unique_and_order_independent():
    rows = read_jsonl(ROOT / "configs/kaggle/manifest_research.jsonl")
    small = validation_subset(rows, 32)
    large = validation_subset(rows, 64)
    assert small == validation_subset(list(reversed(rows)), 32)
    assert len({r["source_id"] for r in small}) == 32
    assert {r["id"] for r in small} <= {r["id"] for r in large}
    assert all(r["official_split"] == "val" for r in small)


def test_summary_uses_sd_of_pass_means_and_rejects_duplicate():
    rows = [{"id": str(i), "source_id": str(i)} for i in range(2)]
    records = []
    for index, (name, _) in enumerate(PASSES):
        for row in rows:
            records.append({
                "run_id": name, "id": row["id"], "mel_ssim": .5 + index * .01,
                "output_sha256": str(index), "timing": {"rtf": .2, "seconds": 6},
                "references": {"target": 1., "input": .8, "baseline": .5,
                               **{f"blend_{a:g}": .7 for a in ALPHAS}},
                "blend_out_of_range_fraction": {f"{a:g}": 0 for a in ALPHAS},
            })
    result = summarize(records, rows)
    assert result["cuda_sd_of_means"] == pytest.approx(.01)
    assert result["generation_sd_of_means"] == pytest.approx(.01)
    assert result["copy_input_ge_baseline"]
    assert result["n_inferences"] == 12
    with pytest.raises(ValueError, match="all six passes"):
        summarize(records[:-1], rows)
    with pytest.raises(ValueError, match="all six passes"):
        summarize(records[:-1] + [records[0]], rows)


def test_receipt_checks_output_hash_and_run_identity(tmp_path):
    audio = tmp_path / "clip.npy"
    np.save(audio, np.zeros((2, SAMPLES), dtype=np.float32))
    record = {"identity_sha256": "identity", "output_file": "clip.npy",
              "output_sha256": sha(audio), "mel_ssim": 1.}
    receipt = tmp_path / "clip.json"
    write_json(receipt, record)
    assert verify_receipt(tmp_path, receipt, "identity") == record
    with pytest.raises(ValueError, match="identity"):
        verify_receipt(tmp_path, receipt, "other")
    audio.write_bytes(b"corrupt")
    with pytest.raises(ValueError, match="Corrupt"):
        verify_receipt(tmp_path, receipt, "identity")


def test_registry_is_idempotent_and_rejects_event_rewrite(tmp_path):
    path = tmp_path / "registry.jsonl"
    event = {"event_id": "a", "status": "started"}
    append_event(path, event)
    original = path.read_bytes()
    append_event(path, event)
    assert path.read_bytes() == original
    with pytest.raises(ValueError, match="identity"):
        append_event(path, {**event, "status": "completed"})
