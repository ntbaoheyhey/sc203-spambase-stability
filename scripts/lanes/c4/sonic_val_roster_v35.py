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
INPUTS_PIN = "e283c4a1e182827f13a827f401718ec752c1ad5e"
INPUTS_PATH = "docs/v35/sonic_val/pr5_releases.json"
INPUTS_SHA = "2eb27b343d5e0a98bbbc152e4326483dedcf4b7eb4e94e4ec6e14304ecbf1df0"


def roster_bytes(commit, path, sha256):
    raw = subprocess.check_output(["git", "show", f"{commit}:{path}"])
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"SonicMaster VAL digest differs for {path}")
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


def annotate_input_releases(index, shards, source_by_id, population, delivered):
    """Attribute each row to its canonical X/S release, including rows in split C4 batches."""
    releases = json.loads(roster_bytes(INPUTS_PIN, INPUTS_PATH, INPUTS_SHA))
    # C3 assigned each consecutive 24 tracks before C1-186 excluded any tracks.
    tracks = sorted({row["source_id"] for batch in registered_batches().values() for row in batch.values()})
    shard_by_track = {track: f"e{i // 24 + 1:03d}" for i, track in enumerate(tracks)}
    registered = defaultdict(set)
    for rid, track in source_by_id.items():
        registered[shard_by_track[track]].add(rid)
    pending_reasons = {}
    groups = []
    by_shard = {}
    for release in releases["batch_releases"]:
        pr5 = release["pr5"]
        slug = pr5["ref"].split("/")[1]
        path = Path("outputs/lanes/c3/sonic_eval_v35") / slug / Path(pr5["path"]).name
        manifest = json.loads(roster_bytes(INPUTS_PIN, path, pr5["sha256"]))
        ready_inputs = set()
        for row in manifest["rows"]:
            rid = row["row_id"]
            if rid not in source_by_id:
                continue
            if (rid in pending_reasons or source_by_id[rid] != row["source_id"]
                    or shard_by_track[source_by_id[rid]] not in release["shards"]):
                raise ValueError(f"Conflicting C1-198 input for {rid}")
            if row["status"] == "READY":
                ready_inputs.add(rid)
                pending_reasons[rid] = "C3 đã phát hành X/S. C4 chưa giao lưới BLEND."
            else:
                pending_reasons[rid] = row["reason"]
        ready_outputs = ready_inputs & delivered
        for name in release["shards"]:
            rows = registered[name]
            eligible = rows & population.keys()
            ready = rows & ready_outputs
            eligible_ready = eligible & ready
            missing = len(eligible) - len(eligible_ready)
            by_shard[name] = dict(execution_rows=len(rows), delivered_execution_rows=len(ready),
                                  analysis_rows=len(eligible), delivered_analysis_rows=len(eligible_ready),
                                  missing_analysis_rows=missing, missing_interior_waveforms=missing * (len(LEVELS) - 2))
        groups.append(dict(shards=release["shards"], pr5=pr5, input_ready_rows=len(ready_inputs),
                           analysis_input_ready_rows=len(ready_inputs & population.keys()), delivered_rows=len(ready_outputs),
                           awaiting_output_rows=len(ready_inputs - ready_outputs),
                           delivered_sources=len({source_by_id[rid] for rid in ready_outputs}),
                           delivered_keys=len(LEVELS) * len(ready_outputs),
                           analysis_delivered_keys=len(LEVELS) * len(ready_outputs & population.keys())))

    for shard in shards:
        reasons = shard.get("missing_reasons", {})
        for rid, reason in reasons.items():
            if reason is None:
                reasons[rid] = pending_reasons.get(rid, "Chưa có hàng X/S trong chỉ mục C1-198.")
    index["input_releases"] = dict(decision=releases["release"], manifest_commit=INPUTS_PIN,
                                   manifest_path=INPUTS_PATH, manifest_sha256=INPUTS_SHA, groups=groups, by_shard=by_shard)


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
    eligible = population.keys() & source_by_id.keys()
    vocal = {rid for rid in eligible if population[rid]["vocal_label"] == "vocal"}
    scope.update(decision="C1-186", manifest_commit=ANALYSIS_PIN, manifest_path=ANALYSIS_PATH, manifest_sha256=ANALYSIS_SHA,
                 excluded_source_ids=sorted({source_by_id[rid] for rid in scope["excluded_row_ids"]}),
                 vocal=eligible_counts(population, vocal, vocal & all_ready))
    panels = {}
    for fault in ("dark", "xband", "comp", "volume"):
        rows = {rid for rid in eligible if population[rid]["focus_fault"] == fault}
        vocal_rows = rows & vocal
        counts = eligible_counts(population, rows, rows & all_ready)
        counts["vocal"] = eligible_counts(population, vocal_rows, vocal_rows & all_ready)
        panels[fault] = counts
    scope["focus_faults"] = panels
    index["analysis_eligibility"] = scope
    annotate_input_releases(index, shards, source_by_id, population, all_ready)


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
