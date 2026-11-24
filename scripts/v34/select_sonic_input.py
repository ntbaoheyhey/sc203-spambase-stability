"""Apply C1-170 to C3's paired selector scores and C4's attempt-inclusive timings."""
import argparse
import csv
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[2]
RELEASE = "3696f8f3b91fa6f845835fa2fc24acfa289d9786"
TIMING = ROOT / "outputs/lanes/c4/sonic_val_v35/selector_timing.csv"
METRIC = {"Audiobox PQ": "pq", "ViSQOL": "visqol", "Mel-SSIM": "mel_ssim"}


def frozen(path):
    return subprocess.check_output(["git", "show", f"{RELEASE}:{path}"], cwd=ROOT)


def indexed_csv(path, *columns):
    result = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row[columns[0]] if len(columns) == 1 else tuple(row[col] for col in columns)
            if key in result:
                raise ValueError(f"Duplicate {key} in {path.name}")
            result[key] = row
    return result


def quality_stages(scores, selection, order, n_tracks, n_rows):
    if scores.keys() != {(m, k) for m in order for k in METRIC.values()}:
        raise ValueError("Expected one C3 estimate for each selector and endpoint")
    stages = []
    eligible = list(order)
    for rule in selection["rank_final_mix_in_sequence"][:-1]:
        metric = METRIC[rule["metric"]]
        means = {}
        for model in order:
            row = scores[model, metric]
            estimate = float(row["estimate"])
            if (int(row["n_tracks"]) != n_tracks or int(row["n_rows"]) != n_rows
                    or not math.isfinite(estimate)):
                raise ValueError(f"Invalid paired coverage or estimate for {model}/{metric}")
            means[model] = estimate
        best = max(means[m] for m in eligible)
        # Match C3's inclusive threshold at floating-point precision.
        eligible = [m for m in eligible if best - means[m] <= rule["tolerance"] + 1e-12]
        stages.append(eligible)
    return stages


def decision(score_dir=None, timing_path=TIMING, *, quality_pr5=None, timing_jobs=(), timing_pr5=()):
    replication = (bool(quality_pr5), bool(timing_jobs), bool(timing_pr5))
    if any(replication) and not all(replication):
        raise ValueError("Separate timing needs the scored PR5 manifest, timing C2 jobs and timing PR5 manifests")
    config = frozen("docs/v35/sonic_val/pipeline.json")
    pipeline = json.loads(config)
    selection = pipeline["selection"]
    roster_bytes = (ROOT / selection["roster"]["path"]).read_bytes()
    roster_sha = hashlib.sha256(roster_bytes).hexdigest()
    if roster_sha != selection["roster"]["sha256"]:
        raise ValueError("Frozen selector roster differs from its registration")
    roster = json.loads(roster_bytes)
    ids = sorted(row["row_id"] for row in roster["rows"])
    tracks = sorted(roster["source_ids"])
    audio_s = len(ids) * selection["timing"]["native_seconds_per_completed_row"]
    order = selection["tie_order"]
    arms = selection["input_separator_arm_ids"]
    timing = indexed_csv(timing_path, "separator")
    models = set(order)
    if timing.keys() != models or any(int(row["planned_rows"]) != len(ids)
            or int(row["planned_tracks"]) != len(tracks) for row in timing.values()):
        raise ValueError("C4 timing does not cover the registered selector roster")
    result = dict(release=selection["id"], status="PENDING_SCORES", configuration_id=None,
                  ready_rows_by_separator={m: int(timing[m]["ready_rows"]) for m in order})
    if score_dir is None:
        return result
    summary = json.loads((score_dir / "result.json").read_bytes())
    if (summary["pipeline_sha256"] != hashlib.sha256(config).hexdigest()
            or summary["roster_sha256"] != roster_sha or summary["status"] not in ("COMPLETE", "PARTIAL")):
        raise ValueError("C3 result does not belong to the registered selection study")
    if summary["status"] == "PARTIAL":
        return result
    expected = len(ids) * len(order) * len(METRIC)
    if (sorted(summary["paired_row_ids"]) != ids or sorted(summary["complete_track_ids"]) != tracks
            or summary["expected_measurements"] != expected or summary["completed_measurements"] != expected
            or summary["hardware_timing_protocol"] != selection["timing"]["protocol_id"]):
        raise ValueError("C3 completion differs from the registered rows or timing protocol")
    stages = quality_stages(indexed_csv(score_dir / "paired.csv", "model", "endpoint"),
                            selection, order, len(tracks), len(ids))
    if stages != summary["quality_survivors"]:
        raise ValueError("C3 survivors differ from the registered rule applied to its paired means")
    result.update(status="PENDING_TIMING", paired_tracks=len(tracks), paired_rows=len(ids),
                  quality_survivors=stages, render_ref=summary["render_ref"])
    origins = indexed_csv(score_dir / "timing.csv", "model")
    if origins.keys() != models:
        raise ValueError("Expected the C3 timing provenance for all selector arms")
    for model, origin in origins.items():
        if origin["arm"] != arms[model] or origin["timing_ref"] != summary["render_ref"]:
            raise ValueError(f"C3 arm or render ref differs for {model}")
    upstream_refs = {row["pr5_ref"] for row in origins.values()}
    if len(upstream_refs) != 1:
        raise ValueError("Selector scores refer to different upstream PR5 releases")
    scored_pr5, = upstream_refs
    result["quality_evidence"] = {"c2": summary["render_ref"] + "@1", "pr5": scored_pr5 + "@1"}
    measured = None
    if quality_pr5:
        from selector_timing_chain import verify_replication
        measured = verify_replication(quality_pr5, timing_jobs, timing_pr5, summary["render_ref"], scored_pr5, roster,
                                      summary["pipeline_sha256"], timing)
    elapsed = {}
    ratios = {}
    timing_evidence = None
    for model in stages[-1]:
        row = timing[model]
        origin = origins[model]
        if (row["protocol_hardware_and_batch"] != "True" or row["same_hardware_across_arms"] != "True"
                or row.get("shared_pr5_matches_registered_hardware", "True") != "True"
                or int(row["paired_rows"]) != len(ids) or int(row["ready_rows"]) != len(ids)
                or int(row["complete_tracks"]) != len(tracks) or not row["full_staged_s"]
                or not row["full_staged_s_per_audio_s"]):
            continue
        refs = dict(c2=sorted(row["c2_refs"].split("|")), pr5=sorted(row["pr5_refs"].split("|")),
                    hardware=json.loads(row["hardware"]))
        if measured is None:
            linked = origin["timing_ref"] + "@1" in refs["c2"] and origin["pr5_ref"] + "@1" in refs["pr5"]
        else:
            linked = refs["c2"] == measured["c2"] and refs["pr5"] == measured["pr5"]
        if not linked or row["weight_sha256"] != pipeline["separator_set"]["weight_sha256"][model]:
            raise ValueError(f"C4 time belongs to a different render, PR5 release or separator for {model}")
        if timing_evidence is not None and refs != timing_evidence:
            raise ValueError("C4 times cover different attempts or hardware across candidates")
        timing_evidence = refs
        wall = Decimal(row["full_staged_s"])
        ratio = float(row["full_staged_s_per_audio_s"])
        if (not wall.is_finite() or wall <= 0 or float(row["native_audio_s"]) != audio_s
                or not math.isclose(float(wall) / audio_s, ratio, rel_tol=1e-12, abs_tol=0)):
            raise ValueError(f"Invalid whole-pipeline duration or native denominator for {model}")
        # Every candidate has the same native denominator. The workers use nanosecond clocks.
        elapsed[model] = round(wall * 10**9)
        ratios[model] = ratio
    result["seconds_per_audio_second"] = ratios
    result["missing_comparable_time"] = [m for m in stages[-1] if m not in elapsed]
    if not result["missing_comparable_time"]:
        winner = min(stages[-1], key=elapsed.__getitem__)
        result.update(status="READY", input_separator=winner, configuration_id=arms[winner],
                      timing_evidence=timing_evidence, timing_chain="separate" if measured else "scored_render")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--c3-scores", type=Path, help="Collected C1-170 selector_scores directory")
    parser.add_argument("--c4-timing", type=Path, default=TIMING, help="C4 selector_timing.csv")
    parser.add_argument("--quality-pr5", type=Path, help="Scored PR5 manifest when timing was measured separately")
    parser.add_argument("--timing-c2-job", type=Path, action="append", default=[], help="Actual timed C2 job, repeat per attempt")
    parser.add_argument("--timing-pr5", type=Path, action="append", default=[], help="Actual timed PR5 manifest, repeat per attempt")
    args = parser.parse_args()
    print(json.dumps(decision(args.c3_scores, args.c4_timing, quality_pr5=args.quality_pr5,
                              timing_jobs=args.timing_c2_job, timing_pr5=args.timing_pr5), indent=2, allow_nan=False))
