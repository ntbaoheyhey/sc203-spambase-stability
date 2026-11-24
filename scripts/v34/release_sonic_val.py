"""Reproduce C1's two outcome-blind VAL row manifests from pinned metadata and the C3 role roster."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/lanes/c3"))
from sonic_val_population_v35 import EFFECTS, REV, recorded_uses
from splits_v33 import META, row_from_metadata

ROLE_PIN = "e86c43c5171c26214ea84aa6e76497b2f732548b"
ROLE_FILE = "outputs/lanes/c3/sonic_val_v35/source_history.csv"
DUP_DIR = "outputs/v14_20261107T161546Z/near-duplicates"
C1_185_PAIRS_SHA = "67f8dd57c666711931ed8e823f809202510e9631eb90039cdbe82a13bdee8896"
STAGES = {"selection": "separator_selection", "evaluation": "held_out_for_design"}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{ROLE_PIN}:{path}"], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def published_val(meta_dir):
    receipt_bytes = (meta_dir / "receipt.json").read_bytes()
    lock = json.loads(pinned("outputs/lanes/c3/splits_v33/lock.json"))
    if digest(receipt_bytes) != lock["census"]["metadata_receipt_sha256"]:
        raise ValueError("Metadata receipt differs from the frozen source audit")
    receipt = json.loads(receipt_bytes)
    if receipt["revision"] != REV or receipt["dataset"] != "amaai-lab/SonicMasterDataset":
        raise ValueError("Unexpected upstream revision")
    tracks = defaultdict(list)
    for shard in receipt["files"]:
        raw = (meta_dir / shard["path"]).read_bytes()
        lines = raw.splitlines()
        if digest(raw) != shard["sha256"] or len(lines) != shard["rows"]:
            raise ValueError(f"Invalid metadata shard {shard['path']}")
        for ordinal, line in enumerate(lines):
            obj = json.loads(line)
            meta = obj["meta"]
            if isinstance(meta, str):
                meta = json.loads(meta)
            if meta["split"] != "val":
                continue
            row = row_from_metadata(obj, shard, ordinal, line)
            row["parquet_path"] = "data/" + Path(shard["path"]).with_suffix(".parquet").name
            tracks[row["source_id"]].append(row)
    return tracks


def duplicate_evidence():
    report = json.loads(pinned(DUP_DIR + "/report.json"))
    if report["status"] != "complete":
        raise ValueError("Incomplete recording-identity audit")
    pairs = [r["source_ids"] for r in report["candidate_pairs"] if r["flag"] or r["exact_pcm"]]
    # The historic montage includes official VAL recordings. Read identities, never signal or scores.
    items = json.loads(pinned(DUP_DIR + "/plan.json"))["items"]
    fingerprint_ids = set()
    pcm = defaultdict(list)
    archive = subprocess.check_output(["git", "archive", ROLE_PIN, "--", DUP_DIR], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        for index in range(items):
            fp = json.load(files.extractfile(f"{DUP_DIR}/{index}-fingerprint.json"))
            sid = str(fp["source_id"])
            fingerprint_ids.add(sid)
            if fp["pcm_sha256"] and not fp["zero_variance"]:
                pcm[fp["pcm_sha256"]].append(sid)
    pairs.extend([ids[0], sid] for ids in pcm.values() for sid in ids[1:] if ids[0] != sid)
    return fingerprint_ids, pairs


def retained_sources(roles, history, pairs):
    """Historical use takes precedence, then selection, then a single ID within evaluation."""
    adjacent = defaultdict(set)
    for left, right in pairs:
        adjacent[str(left)].add(str(right))
        adjacent[str(right)].add(str(left))
    retained = {sid for sid, role in roles.items() if role in STAGES.values() and sid not in history}
    seen = set()
    for sid in sorted(adjacent):
        if sid in seen:
            continue
        group, todo = set(), [sid]
        while todo:
            current = todo.pop()
            if current not in group:
                group.add(current)
                todo.extend(adjacent[current] - group)
        seen.update(group)
        candidates = sorted(group & retained)
        if candidates:
            retained.difference_update(candidates)
            if not group & history:
                chosen = min(candidates, key=lambda k: (roles[k] != STAGES["selection"], k))
                retained.add(chosen)
    return retained


def c1_185_links(path):
    """Read the verified edges from C3's completed, outcome-blind identity study."""
    raw = path.read_bytes()
    if digest(raw) != C1_185_PAIRS_SHA:
        raise ValueError("Expected the C1-185 recording identity pairs.csv from C3")
    return [(row["val_id"], row["train_id"]) for row in csv.DictReader(io.StringIO(raw.decode()))
            if row["verdict"] == "VERIFIED_MATCH"]


def release(meta_dir, stage, recording_pairs=()):
    tracks = published_val(meta_dir)
    roster = list(csv.DictReader(io.StringIO(pinned(ROLE_FILE).decode())))
    if len(roster) != len(tracks) or {r["source_id"] for r in roster} != set(tracks):
        raise ValueError("C3 roster differs from upstream VAL source membership")
    known, _ = recorded_uses()
    historical_ids = set().union(*known.values())
    roles = {r["source_id"]: r["design_role"] for r in roster}
    vocal = []
    for record in roster:
        sid = record["source_id"]
        variants = tracks[sid]
        ids = {r["row_id"] for r in variants}
        if (len(variants) != 7 or ids != {f"{sid}_deg{v}" for v in range(1, 8)}
                or len({(r["vocal_label"], r["clip_start"], r["clip_end"]) for r in variants}) != 1):
            raise ValueError(f"Incomplete or inconsistent variants for {sid}")
        flags = Counter()
        for row in variants:
            if (row["sample_rate"] != 44100 or row["target_sample_rate"] != 44100
                    or row["clip_end"] - row["clip_start"] != 30 or not row["prompt"].strip()
                    or row["vocal_label"] not in ("vocal", "instrumental")):
                raise ValueError(f"Invalid source geometry or label: {row['row_id']}")
            single = row["types"][0] if len(row["types"]) == 1 and not row["hidden_clipping"][0] else None
            row["focus_fault"] = single if single in EFFECTS else None
            row["focus_union"] = row["vocal_label"] == "vocal" or row["focus_fault"] is not None
            flags[row["focus_fault"]] += 1
        labels = sorted(k for k, members in known.items() if sid in members)
        old_labels = sorted(record["historical_groups"].split("|")) if record["historical_groups"] else []
        is_vocal = variants[0]["vocal_label"] == "vocal"
        if (labels != old_labels or (record["outside_known_lists"] == "True") != (not labels)
                or (record["vocal"] == "True") != is_vocal or int(record["n_variants"]) != 7
                or any(int(record[k]) != flags[k] for k in EFFECTS)
                or int(record["focus_union_rows"]) != sum(r["focus_union"] for r in variants)):
            raise ValueError(f"History or analysis membership differs for {sid}")
        if is_vocal and not labels:
            vocal.append(sid)
    ranked = sorted(vocal, key=lambda s: (digest(("SC203-VAL-SELECT-v1|" + s).encode()), s))
    selection = set(ranked[:24])
    for sid in roles:
        expected = "historical" if sid in historical_ids else (
            STAGES["selection"] if sid in selection else STAGES["evaluation"])
        if roles[sid] != expected:
            raise ValueError(f"Source does not have its prespecified role: {sid}")
    fingerprints, pairs = duplicate_evidence()
    pairs.extend(recording_pairs)
    retained = retained_sources(roles, historical_ids | fingerprints, pairs)
    ids = sorted(sid for sid in retained if roles[sid] == STAGES[stage])
    rows = [dict(row, design_role=roles[sid]) for sid in ids
            for row in sorted(tracks[sid], key=lambda r: r["row_id"])]
    removed = sorted(sid for sid in roles if roles[sid] in STAGES.values() and sid not in retained)
    public = dict(stage=stage, sources=len(ids), variants=len(rows), vocal_sources=len(set(ids) & set(vocal)),
                  focus_sources=len({r["source_id"] for r in rows if r["focus_union"]}),
                  focus_rows=sum(r["focus_union"] for r in rows), historical_val=len(set(tracks) & historical_ids),
                  v14_val_overlap=len(set(tracks) & fingerprints), verified_pairs=len(pairs),
                  held_out_sources=sum(roles[sid] == STAGES["evaluation"] for sid in retained),
                  additional_excluded_ids=removed)
    return rows, public


def check_selector(raw, rows, summary):
    selector = json.loads(raw)
    expected = {r["row_id"]: r for r in rows}
    actual = selector["rows"]
    if (selector["dataset"] != "amaai-lab/SonicMasterDataset" or selector["revision"] != REV
            or selector["role"] != STAGES["selection"] or selector["design_commit"] != ROLE_PIN
            or selector["source_history_sha256"] != digest(pinned(ROLE_FILE))
            or selector["columns"] != {"x": "input_flac", "c": "gt_flac"}
            or selector["native_frames"] != 1323000 or selector["scoring_support"] != [0, 1320960]
            or selector["n_sources"] != summary["sources"] or selector["n_variants"] != len(rows)
            or selector["n_held_out_sources"] != summary["held_out_sources"]
            or set(selector["source_ids"]) != {r["source_id"] for r in rows}
            or len(selector["source_ids"]) != summary["sources"]
            or len(actual) != len(rows) or {r["row_id"] for r in actual} != set(expected)):
        raise ValueError("C3 selector does not match the pinned design and row identities")
    for record in actual:
        row = expected[record["row_id"]]
        for field in row.keys() - {"design_role", "focus_fault", "focus_union"}:
            if record.get(field) != row[field]:
                raise ValueError(f"Selector locator or metadata differs: {row['row_id']} {field}")


def publish(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        temp.chmod(0o644)
        try:
            os.link(temp, path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError(f"Existing manifest {path} differs from this release")
    finally:
        temp.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    parser.add_argument("--metadata", type=Path, default=META)
    parser.add_argument("--c1-185-pairs", type=Path,
                        help="Apply C3's verified TRAIN/VAL recording links to the original release")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--output", type=Path, help="Write the deterministic row manifest (JSONL)")
    action.add_argument("--verify-selector", type=Path, help="Audit C3's canonical selection manifest in place")
    args = parser.parse_args()
    if args.c1_185_pairs and args.stage != "evaluation":
        parser.error("C1-185 updates the evaluation release only")
    meta_dir = args.metadata.resolve()
    path = (args.output or args.verify_selector).resolve()
    links = c1_185_links(args.c1_185_pairs) if args.c1_185_pairs else ()
    os.chdir(ROOT)  # The C3 historical-audit routine reads this repository's Git objects.
    rows, summary = release(meta_dir, args.stage, links)
    if args.c1_185_pairs:
        summary.update(c1_185_pairs_sha256=C1_185_PAIRS_SHA,
                       vocal_rows=sum(row["vocal_label"] == "vocal" for row in rows))
    if args.verify_selector:
        if args.stage != "selection":
            parser.error("--verify-selector applies to selection only")
        data = path.read_bytes()
        check_selector(data, rows, summary)
    else:
        data = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False) + "\n" for r in rows).encode()
        publish(path, data)
    print(json.dumps(dict(summary, sha256=digest(data)), sort_keys=True))


if __name__ == "__main__":
    main()
