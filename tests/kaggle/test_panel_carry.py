import json
from pathlib import Path

import pytest

from sonic_panel.b2 import read_carry, validate_design
from sonic_panel.merge_b2 import main as merge
from sonic_refine.common import digest, read_json, sha, write_json


def test_carry_preserves_previous_receipts_and_rejects_changed_artifact(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    row = {"id": "fixture", "source_id": "source"}
    point = {"run_id": "config_01", "config": {"steps": 10}, "generation_seed": 0}
    spec = Path("run-input/spec.json")
    write_json(spec, {"rows": [row], "runs": [point]})
    out = Path("outputs/attempt-1")
    folder = out / "worker-0/clips/config_01/fixture"
    folder.mkdir(parents=True)
    artifact = folder / "audio.npy"
    artifact.write_bytes(b"fixture")
    record = {**row, **point, "config_sha256": digest(point["config"]),
              "spec_sha256": sha(spec), "artifacts": {str(artifact.relative_to(out)): sha(artifact)}}
    write_json(folder / "receipt.json", record)
    merge(out)
    first = read_json(out / "b2-carry.json")
    assert first["completed"] == 1
    assert first["records"] == [record]
    merge(out)
    assert len((out / "worker-0/registry.jsonl").read_text().splitlines()) == 1
    artifact.write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="artifact"):
        merge(out)
    next_out = Path("outputs/attempt-2")
    write_json(next_out / "previous-carry.json", first)
    merge(next_out)
    assert read_json(next_out / "b2-carry.json")["records"] == first["records"]
    with pytest.raises(ValueError, match="specification"):
        read_carry(next_out / "previous-carry.json", "wrong")
    first["records"].append(record)
    write_json(next_out / "previous-carry.json", first)
    with pytest.raises(ValueError, match="Duplicate"):
        read_carry(next_out / "previous-carry.json", sha(spec))
    assert json.loads((out / "worker-0/registry.jsonl").read_text()) == record


def test_heldout_requires_cp3_lock_and_all_three_seeds(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rows = [{"id": str(index), "source_id": str(index), "split": "heldout_pending"}
            for index in range(128)]
    baseline = {"steps": 10, "guidance": 1, "solver": "Euler",
                "segment_seconds": 30, "prompt": "original"}
    candidate = dict(baseline, steps=5)
    lock = {"status": "verified_selected", "heldout_rows_sha256": digest(rows),
            "baseline_config": baseline, "selected": [{"run_id": "config_02", "config": candidate}]}
    lock_path = Path("run-input/cp3-lock.json")
    write_json(lock_path, lock)
    points = [{"run_id": f"{method}_{seed}", "method": method, "config": config,
               "config_sha256": digest(config), "generation_seed": seed,
               "repeat": method == "baseline"}
              for method, config in [("baseline", baseline), ("config_02", candidate)]
              for seed in (203, 1203, 2203)]
    spec = {"phase": "b3", "rows": rows, "runs": points, "baseline_config": baseline,
            "cp3_lock_sha256": sha(lock_path)}
    validate_design(spec)
    spec["runs"] = points[:-1]
    with pytest.raises(ValueError, match="all three seeds"):
        validate_design(spec)
    spec["runs"] = points
    points[-1]["config"] = baseline
    with pytest.raises(ValueError, match="configuration differs"):
        validate_design(spec)
    points[-1]["config"] = candidate
    rows[0]["source_id"] = "unregistered"
    with pytest.raises(ValueError, match="sources differ"):
        validate_design(spec)
    lock["status"] = "provisional"
    write_json(lock_path, lock)
    with pytest.raises(ValueError, match="CP3 selection lock"):
        validate_design(spec)
