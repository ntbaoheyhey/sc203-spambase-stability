"""Find catalog-title collisions around the frozen VAL roles using original metadata only."""
import argparse
import csv
from collections import defaultdict
import io
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

from release_sonic_val import META, REV, ROOT, digest, pinned, recorded_uses
from sonic_val_artist_credits import registered, title_key


CREDITS = "3071e92aef64bd68f770500e9b8f0cb7c04cd16e:docs/v35/sonic_val/artist_credits.csv"
FIELDS = (
    "val_id", "val_role", "val_title", "val_credit", "val_duration_s",
    "val_clip_start_s", "val_clip_end_s", "val_parquet", "val_row0",
    "other_id", "other_role", "other_title", "other_duration_s",
    "other_clip_start_s", "other_clip_end_s", "other_parquet", "other_row0",
    "other_project_groups", "other_in_e3_training_log", "same_duration",
    "nominal_overlap_s",
)


def title_words(title):
    return " ".join("".join(c if c.isalnum() else " " for c in title_key(title)).split())


def representatives(meta_dir, names):
    raw_receipt = (meta_dir / "receipt.json").read_bytes()
    receipt = json.loads(raw_receipt)
    census = json.loads(pinned("outputs/lanes/c3/splits_v33/lock.json"))["census"]
    if (digest(raw_receipt) != census["metadata_receipt_sha256"] or receipt["revision"] != REV
            or receipt["audio_accessed"] or receipt["dataset"] != "amaai-lab/SonicMasterDataset"):
        raise ValueError("Expected the pinned SonicMaster metadata receipt")
    ids = {"train": set(), "val": set()}
    matches = defaultdict(list)
    for shard in receipt["files"]:
        raw = (meta_dir / shard["path"]).read_bytes()
        if digest(raw) != shard["sha256"]:
            raise ValueError(f"Metadata shard differs from release: {shard['path']}")
        parquet = "data/" + Path(shard["path"]).with_suffix(".parquet").name
        for ordinal, line in enumerate(raw.splitlines()):
            record = json.loads(line)
            meta = record["meta"]
            if isinstance(meta, str):
                meta = json.loads(meta)
            split, sid = meta["split"], str(meta["source_id"])
            if split not in ids or record["id"] != sid + "_deg1":
                continue
            if sid in ids[split]:
                raise ValueError(f"Repeated clean-record locator for {sid}")
            ids[split].add(sid)
            key = title_words(meta["name"])
            if key in names:
                matches[key].append(dict(id=sid, split=split, title=meta["name"],
                                         duration_s=meta["duration"], clip_start_s=meta["clip_start"],
                                         clip_end_s=meta["clip_end"], parquet=parquet, row0=ordinal))
    if ids["val"] & ids["train"]:
        raise ValueError("Upstream TRAIN and VAL share a source ID")
    return matches, ids


def candidates(meta_dir):
    selector, evaluation = registered()
    roles = {r["source_id"]: "separator_selection" for r in selector}
    roles.update({r["source_id"]: "held_out_for_design" for r in evaluation})
    anchors = {r["source_id"]: r for r in selector + evaluation if r["row_id"] == r["source_id"] + "_deg1"}
    raw = subprocess.check_output(["git", "show", CREDITS], cwd=ROOT, text=True)
    credits = {r["source_id"]: r for r in csv.DictReader(io.StringIO(raw))}
    if credits.keys() != roles.keys() or anchors.keys() != roles.keys():
        raise ValueError("VAL title inventory differs from the frozen roles")
    names = {title_words(r["release_title"]) for r in credits.values()} - {""}
    matches, ids = representatives(meta_dir, names)
    groups, _ = recorded_uses()
    log = pinned("outputs/lanes/c2/jobs/c2-iad-e3-r1/collected/iad-train/train.jsonl")
    e3 = {str(s["source_id"]) for line in log.splitlines() for s in json.loads(line)["samples"]}
    result = []
    seen = set()
    for tracks in matches.values():
        for track in tracks:
            sid = track["id"]
            if sid in roles:
                credit = credits[sid]
                anchor = anchors[sid]
                if (track["split"] != "val" or track["title"] != credit["release_title"]
                        or float(track["duration_s"]) != float(credit["release_duration_s"])
                        or track["parquet"] != anchor["parquet_path"] or track["row0"] != anchor["row_ordinal_zero_based"]
                        or (track["clip_start_s"], track["clip_end_s"]) != (anchor["clip_start"], anchor["clip_end"])):
                    raise ValueError(f"Frozen VAL catalog identity differs for {sid}")
                seen.add(sid)
        for left, right in combinations(sorted(tracks, key=lambda r: r["id"]), 2):
            if left["id"] not in roles:
                left, right = right, left
            if left["id"] not in roles:
                continue
            other = right["id"]
            row = {"val_" + k: v for k, v in left.items() if k != "split"}
            row.update({"other_" + k: v for k, v in right.items() if k != "split"})
            row.update(val_role=roles[left["id"]], val_credit=credits[left["id"]]["credited_artist"],
                       other_role=roles.get(other, "historical_val" if right["split"] == "val" else "upstream_train"),
                       other_project_groups="|".join(sorted(k for k, members in groups.items() if other in members)),
                       other_in_e3_training_log=other in e3, same_duration=left["duration_s"] == right["duration_s"],
                       nominal_overlap_s=max(0, min(left["clip_end_s"], right["clip_end_s"])
                                               - max(left["clip_start_s"], right["clip_start_s"])))
            result.append(row)
    if seen != roles.keys():
        raise ValueError("Missing original titles for registered VAL sources")
    return sorted(result, key=lambda r: (r["val_id"], r["other_id"])), {k: len(v) for k, v in ids.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-dir", type=Path, default=META)
    args = parser.parse_args()
    rows, counts = candidates(args.metadata_dir)
    writer = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    print(json.dumps(dict(sources=counts, title_pairs=len(rows),
                          same_duration_pairs=sum(r["same_duration"] for r in rows))), file=sys.stderr)
