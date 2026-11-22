"""Partition C1's immutable evaluation manifest for the frozen SonicMaster comparator."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
from ext_blend_v35 import LEVELS, VAL_ROSTER_PIN, VAL_ROSTER_SHA

EVAL_PATH = "docs/v35/sonic_val/evaluation.jsonl"
ANALYSIS_PIN = "541cd94dc9a4ac648ef8da477e4a5c164ccd1180"
ANALYSIS_PATH = "docs/v35/sonic_val/evaluation_c1_186.jsonl"
ANALYSIS_SHA = "34339c5182903b701170f47dd0e2216e2a56cdaad34bab813b2a2552638f1b5d"


def roster_bytes(commit, path, sha256):
    raw = subprocess.check_output(["git", "show", f"{commit}:{path}"])
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"SonicMaster VAL roster digest differs for {path}")
    return raw


def analysis_primary_rows():
    """Load eligible primary rows by original row_id from C1's separate analysis registration."""
    primary = {}
    for line in roster_bytes(ANALYSIS_PIN, ANALYSIS_PATH, ANALYSIS_SHA).splitlines():
        row = json.loads(line)
        if row["focus_union"]:
            primary[row["row_id"]] = row
    return primary


def eligible_counts(population, eligible, delivered):
    return dict(expected_sources=len({population[r]["source_id"] for r in eligible}),
                expected_rows=len(eligible), expected_keys=len(LEVELS) * len(eligible),
                ready_sources=len({population[r]["source_id"] for r in delivered}),
                ready_rows=len(delivered), ready_keys=len(LEVELS) * len(delivered),
                ready_aliases=2 * len(delivered), interior_waveforms=(len(LEVELS) - 2) * len(delivered))


def analysis_grid(population, expected, ready):
    eligible = population.keys() & expected
    excluded = set(expected) - eligible
    counts = eligible_counts(population, eligible, eligible.intersection(ready))
    counts.update(excluded_row_ids=sorted(excluded), excluded_expected_keys=len(LEVELS) * len(excluded),
                  excluded_ready_keys=len(LEVELS) * len(excluded.intersection(ready)))
    return counts


def annotate_val_coverage(index, batches, shards):
    """Project only delivered complete grids onto the amended population, within original batches."""
    population = analysis_primary_rows()
    source_by_id = {rid: row["source_id"] for batch in batches.values() for rid, row in batch.items()}
    all_ready = set()
    for shard in shards:
        expected = batches[shard["shard_id"]].keys()
        ready = expected - set(shard["missing_row_ids"])
        scope = analysis_grid(population, expected, ready)
        scope["missing_row_ids"] = [r for r in shard["missing_row_ids"] if r in population]
        shard["analysis_eligibility"] = scope
        all_ready.update(ready)

    index["execution_roster"] = dict(decision="C1-171", manifest_commit=VAL_ROSTER_PIN, manifest_path=EVAL_PATH,
                                     manifest_sha256=VAL_ROSTER_SHA, expected_rows=len(source_by_id),
                                     expected_sources=len(set(source_by_id.values())))
    scope = analysis_grid(population, source_by_id, all_ready)
    vocal = {rid for rid in population.keys() & source_by_id.keys() if population[rid]["vocal_label"] == "vocal"}
    scope.update(decision="C1-186", manifest_commit=ANALYSIS_PIN, manifest_path=ANALYSIS_PATH, manifest_sha256=ANALYSIS_SHA,
                 excluded_source_ids=sorted({source_by_id[rid] for rid in scope["excluded_row_ids"]}),
                 vocal=eligible_counts(population, vocal, vocal & all_ready))
    index["analysis_eligibility"] = scope


def registered_batches():
    tracks = defaultdict(dict)
    for line in roster_bytes(VAL_ROSTER_PIN, EVAL_PATH, VAL_ROSTER_SHA).splitlines():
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
        population = analysis_primary_rows()
        released = json.loads(args.release.read_bytes())
        release_ids = {r["row_id"] for r in released["rows"]}
    for shard, batch in batches.items():
        if released is None:
            print(shard, len(batch), *batch)
        elif batch.keys() & release_ids:
            view = val_release(released, shard, batch)
            rows = check_release(view, VAL_DESIGN, shard, batch, require_latent=False)
            ready = {rid for rid, row in rows.items() if row["status"] == "READY"}
            scope = analysis_grid(population, batch, ready)
            print(shard, len(batch), "registered,", len(ready), "READY",
                  f"({scope['ready_rows']}/{scope['expected_rows']} C1-186 eligible rows READY)")
