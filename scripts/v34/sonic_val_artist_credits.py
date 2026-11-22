"""Read outcome-free credited-artist groups for the frozen SonicMaster validation rosters."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import html
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "docs/v35/sonic_val"
SELECTOR = ROOT / "outputs/lanes/c3/sonic_val_v35/selector24.json"
SELECTOR_SHA = "b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee"
EVALUATION_SHA = "62b453c08515a07e2335814fbb8b957de8bcc230275d43e95a6ddaafe4413c37"
MTG = "https://github.com/MTG/mtg-jamendo-dataset/blob/cafd8e20c265ed84f1e61f1c875327971f43a62f/data/raw.meta.tsv#L"
MAXCAPS = "https://huggingface.co/datasets/amaai-lab/JamendoMaxCaps/blob/13090d785d071dcd617636deaa4a9775936ac995/"


def credit_name(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def title_key(text):
    return credit_name(html.unescape(text)).casefold()


def registered():
    selector = SELECTOR.read_bytes()
    evaluation = (DIRECTORY / "evaluation.jsonl").read_bytes()
    if (hashlib.sha256(selector).hexdigest() != SELECTOR_SHA
            or hashlib.sha256(evaluation).hexdigest() != EVALUATION_SHA):
        raise ValueError("Selector or evaluation roster differs from its release")
    return json.loads(selector)["rows"], [json.loads(line) for line in evaluation.splitlines()]


def track_url(url, source_id):
    address = urlsplit(url)
    return (address.scheme in ("https", "http") and address.hostname in ("www.jamendo.com", "jamendo.com")
            and re.fullmatch(r"/(?:[a-z]{2}/)?track/" + re.escape(source_id) + r"(?:/[^/]*)?/?", address.path) is not None)


def read_credits(path, selector, evaluation):
    roles = {r["source_id"]: "separator_selection" for r in selector}
    for row in evaluation:
        if roles.setdefault(row["source_id"], "held_out_for_design") != "held_out_for_design":
            raise ValueError("Artist metadata cannot join overlapping source roles")
    groups = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            sid = row["source_id"]
            if sid in groups or row["role"] != roles.get(sid) or not track_url(row["track_url"], sid):
                raise ValueError(f"Duplicate source, wrong role or wrong catalog track: {sid}")
            name = row["credited_artist"]
            if row["status"] == "UNRESOLVED":
                if name or row["artist_id"] or not row["reason"]:
                    raise ValueError(f"An unresolved credit must have only a reason: {sid}")
                groups[sid] = None
                continue
            if (row["status"] != "VERIFIED" or not name or name != credit_name(name) or row["reason"]
                    or not row["catalog_title"] or title_key(row["catalog_title"]) != title_key(row["release_title"])):
                raise ValueError(f"Artist credit or track title is inconsistent: {sid}")
            if row["catalog_duration_s"] and float(row["catalog_duration_s"]) != float(row["release_duration_s"]):
                raise ValueError(f"Catalog duration differs from the source: {sid}")
            if row["artist_id"] and not row["artist_id"].isdigit():
                raise ValueError(f"Invalid Jamendo artist ID: {sid}")
            url = row["evidence_url"]
            kind = row["source"]
            valid = ((kind == "Jamendo" and track_url(url, sid))
                     or (kind == "MTG-Jamendo" and url.startswith(MTG) and url[len(MTG):].isdigit())
                     or (kind == "JamendoMaxCaps" and url.startswith(MAXCAPS)
                         and re.fullmatch(r"[0-9-]{10}\.jsonl#L[1-9][0-9]*", url[len(MAXCAPS):]))
                     or (kind == "Openverse/Jamendo" and re.fullmatch(r"https://api\.openverse\.org/v1/audio/[0-9a-f-]{36}/", url)))
            if not valid:
                raise ValueError(f"Missing source evidence: {sid}")
            groups[sid] = name
    if groups.keys() != roles.keys():
        raise ValueError("Artist table must account for every registered source, including missing credits")
    return groups


def check_sidecars(path, directory, selector, evaluation):
    # One registered input row per track suffices to verify the original title and duration.
    shards = defaultdict(list)
    representatives = {}
    for row in [*selector, *evaluation]:
        representatives.setdefault(row["source_id"], row)
    with path.open(newline="") as stream:
        for credit in csv.DictReader(stream):
            row = representatives[credit["source_id"]]
            shards[row["metadata_shard"]].append((row, credit))
    for shard, members in shards.items():
        lines = (directory / shard).read_bytes().splitlines()
        for row, credit in members:
            raw = lines[row["row_ordinal_zero_based"]]
            meta = json.loads(raw)["meta"]
            if isinstance(meta, str):
                meta = json.loads(meta)
            if (hashlib.sha256(raw).hexdigest() != row["metadata_row_sha256"]
                    or str(meta["source_id"]) != row["source_id"] or meta["id"] != row["row_id"]
                    or meta["name"] != credit["release_title"]
                    or float(meta["duration"]) != float(credit["release_duration_s"])):
                raise ValueError(f"Credit row differs from the pinned SonicMaster metadata: {row['row_id']}")


def summarize(selector, evaluation, groups):
    faults = ("dark", "xband", "comp", "volume")
    panels = {"selector": selector, "evaluation": evaluation,
              "focus_union": [r for r in evaluation if r["focus_union"]],
              "vocal": [r for r in evaluation if r["vocal_label"] == "vocal"]}
    panels["vocal_any_focus_single"] = [r for r in panels["vocal"] if r["focus_fault"] in faults]
    for fault in faults:
        panels[fault] = [r for r in evaluation if r["focus_fault"] == fault]
        panels["vocal_" + fault] = [r for r in panels[fault] if r["vocal_label"] == "vocal"]
    selected_names = {groups[r["source_id"]] for r in selector} - {None}
    summary = {}
    for panel, rows in panels.items():
        ids = {r["source_id"] for r in rows}
        named = {sid for sid in ids if groups[sid] is not None}
        counts = Counter(groups[sid] for sid in named)
        shared = selected_names.intersection(counts)
        summary[panel] = dict(tracks=len(ids), variants=len(rows), named_tracks=len(named),
                              named_variants=sum(r["source_id"] in named for r in rows),
                              credits=len(counts), largest_credit=max(counts.values(), default=0),
                              shared_selector_credits=len(shared),
                              tracks_sharing_selector_credit=sum(counts[k] for k in shared))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--credits", type=Path, default=DIRECTORY / "artist_credits.csv")
    parser.add_argument("--verify-sidecars", type=Path, help="Directory of the pinned SonicMaster JSON sidecars")
    args = parser.parse_args()
    selection, held_out = registered()
    groups = read_credits(args.credits, selection, held_out)
    if args.verify_sidecars:
        check_sidecars(args.credits, args.verify_sidecars, selection, held_out)
    print(json.dumps(summarize(selection, held_out, groups), indent=2))
