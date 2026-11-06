import json
from pathlib import Path

import pytest

from sonic_panel.b2 import read_carry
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
