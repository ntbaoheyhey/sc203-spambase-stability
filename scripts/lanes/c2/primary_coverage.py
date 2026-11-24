"""Report frozen H-C1 execution and analysis coverage from local VAL job metadata."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

from frozen_training import read_spec
from package_ext_hc1 import ARM, CHECKPOINT, at, locator
from package_selector import EVAL_COMMIT, EVAL_FILE, EVAL_SHA, primary_targets
from package_v34 import C2_ROUND2_FREEZE

ANALYSIS_COMMIT = "541cd94dc9a4ac648ef8da477e4a5c164ccd1180"
ANALYSIS_FILE = "docs/v35/sonic_val/evaluation_c1_186.jsonl"
ANALYSIS_SHA = "34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d"
RECORDING_LINKS = "outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-train-recording-id7-r1/pairs.csv"


def primary_populations():
    original = at(EVAL_COMMIT, EVAL_FILE)
    effective = at(ANALYSIS_COMMIT, ANALYSIS_FILE)
    if sha256(original).hexdigest() != EVAL_SHA or sha256(effective).hexdigest() != ANALYSIS_SHA:
        raise ValueError("Held-out roster differs from its published digest")
    rows = [json.loads(line) for line in original.splitlines()]
    execution = primary_targets({row["row_id"]: row for row in rows})
    eligible = {json.loads(line)["row_id"] for line in effective.splitlines()}
    return execution, eligible.intersection(execution)


def job_keys(folder, execution):
    _, spec = read_spec((folder / "run.py").read_text())
    if (spec.get("split") != "VAL_PRIMARY" or spec.get("selection_release") != "C1-171"
            or spec.get("roster_sha256") != EVAL_SHA or spec.get("arm_names") != {"htdemucs": ARM}
            or spec["system"]["checkpoint_sha256"] != CHECKPOINT or spec["system"]["freeze"] != C2_ROUND2_FREEZE
            or spec["system"]["w"] != 0.5):
        raise ValueError(f"Expected an original C1-171 H-C1 package in {folder}")
    requested = set()
    for row in [*spec["rows"], *spec["unavailable"]]:
        key = row["row_id"]
        if key not in execution or row["source_id"] != execution[key]["source_id"] or key in requested:
            raise ValueError(f"Unregistered or repeated package row: {key}")
        requested.add(key)

    path = folder / "collected/hc1_val/manifest.json"
    ready = set()
    if path.is_file():
        release = json.loads(path.read_bytes())
        if (release.get("role") != "VAL_PRIMARY" or release.get("roster_sha256") != EVAL_SHA
                or release.get("checkpoint_sha256") != CHECKPOINT or release.get("freeze") != C2_ROUND2_FREEZE
                or release.get("w") != 0.5 or release.get("selection_release") != "C1-171"
                or release.get("input_manifest") != spec["input_manifest"]):
            raise ValueError(f"H-C1 output belongs to a different execution in {folder}")
        seen = set()
        for row in release["rows"]:
            key = row["row_id"]
            if (key not in requested or key in seen or row["source_id"] != execution[key]["source_id"]
                    or row["arm"] != ARM or row["w"] != 0.5):
                raise ValueError(f"Unexpected H-C1 output key: {key}")
            seen.add(key)
            if row["status"] == "READY":
                audio = row.get("audio")
                if not isinstance(audio, dict) or not locator(audio).get("sha256"):
                    raise ValueError(f"READY row has no complete waveform locator: {key}")
                ready.add(key)
    return requested, ready


def excluded_recordings(execution, excluded):
    groups = {}
    for key in sorted(excluded):
        sid = execution[key]["source_id"]
        groups.setdefault(sid, {"row_ids": [], "verified_train_links": []})["row_ids"].append(key)
    if not groups:
        return groups
    pairs = csv.DictReader(at(ANALYSIS_COMMIT, RECORDING_LINKS).decode().splitlines())
    for pair in pairs:
        if pair["verdict"] == "VERIFIED_MATCH" and pair["val_id"] in groups:
            groups[pair["val_id"]]["verified_train_links"].append(
                {"train_id": pair["train_id"], "reason": pair["reason"]}
            )
    if any(not group["verified_train_links"] for group in groups.values()):
        raise ValueError("Excluded C1-186 inputs lack a verified link in the pinned recording table")
    return groups


def primary_coverage(folders, *, by_shard=False):
    execution, eligible = primary_populations()
    requested, ready = set(), set()
    for folder in folders:
        inputs, outputs = job_keys(Path(folder), execution)
        requested.update(inputs)
        ready.update(outputs)

    def count(keys):
        return dict(rows=len(keys), tracks=len({execution[k]["source_id"] for k in keys}))

    def coverage(keys):
        return dict(registered=count(keys), in_packages=count(keys & requested), ready=count(keys & ready))

    def both_grids(keys):
        return dict(execution=coverage(keys), analysis=coverage(keys & eligible))

    report = dict(
        execution_roster=dict(decision="C1-171", commit=EVAL_COMMIT, path=EVAL_FILE, sha256=EVAL_SHA),
        analysis_roster=dict(decision="C1-186", commit=ANALYSIS_COMMIT, path=ANALYSIS_FILE,
                             sha256=ANALYSIS_SHA, recording_links_path=RECORDING_LINKS),
        excluded_input_recordings=excluded_recordings(execution, requested - eligible),
        focus_or_vocal=both_grids(set(execution)),
        vocal=both_grids({k for k, row in execution.items() if row["vocal_label"] == "vocal"}),
    )
    if by_shard:
        # C3 assigned the original 279 sorted sources in groups of 24 before the exclusions.
        sources = sorted({r["source_id"] for r in execution.values()})
        shard_of = {source: f"e{1 + i // 24:03d}" for i, source in enumerate(sources)}
        batches = defaultdict(set)
        for key, row in execution.items():
            batches[shard_of[row["source_id"]]].add(key)
        report["shards"] = {
            shard: dict(**both_grids(keys), excluded_row_ids=sorted(keys - eligible))
            for shard, keys in sorted(batches.items())
        }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", type=Path, nargs="+", help="C2 primary job directories; multiple attempts are counted by unique row ID")
    parser.add_argument("--by-shard", action="store_true", help="Include both grids on the original C1-171 shard assignments")
    args = parser.parse_args()
    print(json.dumps(primary_coverage(args.jobs, by_shard=args.by_shard), indent=2))
