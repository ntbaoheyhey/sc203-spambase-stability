"""Partition C1's immutable evaluation manifest for the frozen SonicMaster comparator."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
from ext_blend_v35 import VAL_ROSTER_PIN, VAL_ROSTER_SHA

EVAL_PATH = "docs/v35/sonic_val/evaluation.jsonl"


def registered_batches():
    raw = subprocess.check_output(["git", "show", f"{VAL_ROSTER_PIN}:{EVAL_PATH}"])
    if hashlib.sha256(raw).hexdigest() != VAL_ROSTER_SHA:
        raise ValueError("SonicMaster VAL roster differs from C1-171")
    tracks = defaultdict(dict)
    for line in raw.splitlines():
        row = json.loads(line)
        if row["design_role"] != "held_out_for_design" or row["inner_split"] != "val":
            raise ValueError("Non-evaluation source in C1-171")
        if row["focus_union"]:
            rid, sid = row["row_id"], row["source_id"]
            tracks[sid][rid] = dict(row_id=rid, source_id=sid, effect="|".join(row["types"]), prompt=row["prompt"])
    if len(tracks) != 279 or sum(map(len, tracks.values())) != 1580:
        raise ValueError("Unexpected FOCUS/vocal denominator")
    # A batch can contain up to 21 variants. A track stays entirely in one batch.
    batches, current = {}, {}
    for sid in sorted(tracks):
        if len(current) + len(tracks[sid]) > 21:
            batches[f"v{len(batches)+1:03}"] = current
            current = {}
        current.update(tracks[sid])
    if current:
        batches[f"v{len(batches)+1:03}"] = current
    return batches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, help="C3 JSON manifest to intersect with the method panel")
    args = parser.parse_args()
    batches = registered_batches()
    released = None
    if args.release:
        from ext_blend_v35 import VAL_DESIGN, check_release, val_release
        released = json.loads(args.release.read_bytes())
        release_ids = {r["row_id"] for r in released["rows"]}
    for shard, batch in batches.items():
        if released is None:
            print(shard, len(batch), *batch)
        elif batch.keys() & release_ids:
            view = val_release(released, shard, batch)
            rows = check_release(view, VAL_DESIGN, shard, batch, require_latent=False)
            print(shard, len(batch), "registered,", sum(r["status"] == "READY" for r in rows.values()), "READY")
