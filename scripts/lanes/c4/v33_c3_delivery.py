"""Bind a prepared baseline shard to C3's committed DEV_FIT identities."""
import hashlib
import json
from pathlib import Path
import subprocess
from plan_v33_shards import C3_COMMIT, C3_DIR, EXPECTED

PLAN = Path("outputs/lanes/c4/provenance/dev_fit_shards_v33.json")


def validate_c3_delivery(manifest, arm, shard_index):
    plan = json.loads(PLAN.read_text())
    assert plan["c3_commit"] == C3_COMMIT and plan["c3_metadata_sha256"] == EXPECTED
    assert manifest["cohort_sha256"] == EXPECTED["DEV_FIT.json"]
    raw = subprocess.check_output(["git", "show", C3_COMMIT+":"+C3_DIR+"DEV_FIT_rows.jsonl"])
    assert hashlib.sha256(raw).hexdigest() == EXPECTED["DEV_FIT_rows.jsonl"]
    c3_rows = {row["row_id"]: row for row in map(json.loads, raw.splitlines())}
    arm_plan = next(row for row in plan["plans"] if row["arm"] == arm)
    shard = next(row for row in arm_plan["shards"] if row["index"] == shard_index)
    assert [row["pair_id"] for row in manifest["rows"]] == shard["pair_ids"], "Keep the committed shard's complete source/row order"
    for row in manifest["rows"]:
        original = c3_rows[row["pair_id"]]
        assert original["split"] == "DEV_FIT" and original["inner_split"] == "train"
        assert row["source_id"] == original["source_id"]
        assert row["degradations"] == original["types"] and row["prompt"] == original["prompt"]
        assert row.get("vocal_panel") is (original["vocal_label"] == "vocal")
    return dict(c3_commit=C3_COMMIT, c3_rows_sha256=EXPECTED["DEV_FIT_rows.jsonl"],
                shard_plan_sha256=hashlib.sha256(PLAN.read_bytes()).hexdigest(),
                arm=arm, shard_index=shard_index, n_sources=len(shard["source_ids"]),
                n_pairs=len(shard["pair_ids"]), scope="C3 metadata membership; waveform hashes checked on Kaggle")
