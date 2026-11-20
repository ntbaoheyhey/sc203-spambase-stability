"""Independent TRAIN verification. Concatenated after independent_stats.py on Kaggle.

Only the data schemas are adapted from C1 artifacts. No C1 analysis is imported.
The factory copies records; every scientific operation below runs on Kaggle.
"""
import json
import platform
import time
from pathlib import Path

METRICS = {"pq": "PQ", "visqol": "ViSQOL", "mel_ssim": "Mel-SSIM", "kl": "KL"}


def interval_check(a, b, ids, seed, expected):
    got = paired_summary(a, b, ids, seed)
    point = matches_point(got["mean"], expected["mean"])
    exact = [got["lower"], got["upper"]] == expected["ci95"]
    status = "MATCH_INDEPENDENT" if point and exact else "MISMATCH"
    if point and not exact:
        got = paired_summary(a, b, ids, seed, mc=True)
        delta = [abs(got["lower"]-expected["ci95"][0]),
                 abs(got["upper"]-expected["ci95"][1])]
        if all(d <= t for d, t in zip(delta, got["mc"]["three_se_tolerance"])):
            status = "MATCH_WITHIN_MC"
        got["ci_endpoint_abs_difference"] = delta
    return dict(status=status, point_match=point, expected=expected, recomputed=got)


def row_index(rows):
    index = {}
    for row in rows:
        key = (row["source_id"], row["arm"], row["aligned"], row["region"])
        if key in index:
            raise ValueError("Duplicate source/arm/region record: "+str(key))
        index[key] = row
    return index


def paired_columns(index, ids, candidate, baseline, aligned, region, metric):
    a, b = [], []
    for sid in ids:
        x = index[(sid, candidate, aligned, region)]
        y = index[(sid, baseline, aligned, region)]
        # Candidate support may have its own lag; reference support must match.
        for key in ("reference_start", "reference_stop", "frames"):
            assert x["support"][key] == y["support"][key], (sid, region, key)
        assert x.get("support_id", "common") == y.get("support_id", "common")
        a.append(x[metric]); b.append(y[metric])
    paired_values(a, b, ids)
    return a, b


def h2_check(payload):
    a, b = payload["independent"], payload["expected"]
    checks = []
    for left, right in [("unique_ids", "catalog_n"), ("valid_durations", "valid_n"),
                        ("archive_sha1", "metadata_sha1"),
                        ("archive_sha256", "archive_sha256"),
                        ("tracks_sha256", "tracks_csv_sha256")]:
        checks.append(dict(field=left, independent=a[left], expected=b[right],
                           match=a[left] == b[right]))
    checks.append(dict(field="invalid_ids", match=
                       sorted(x["track_id"] for x in a["invalid_durations"]) ==
                       sorted(b["invalid"])))
    index = {(r["clock"], r["shift_frames"], r["bucket"]): r for r in b["tables"]}
    for summary in a["summaries"]:
        for row in [dict(summary, bin="ALL"), *summary["bins"]]:
            key = (summary["clock"], summary["duration_shift_seconds"]*44100, row["bin"])
            expected = index[key]
            fields = [("n", "n"), ("affected", "affected"),
                      ("calls_original", "original_calls"), ("calls_extra", "extra_calls"),
                      ("affected_fraction", "affected_fraction")]
            if row["bin"] == "ALL":
                fields.append(("extra_call_fraction", "extra_call_fraction"))
            checks.append(dict(table=list(key), fields={
                left: dict(independent=row[left], expected=expected[right],
                           match=row[left] == expected[right]) for left, right in fields},
                required_calls_match=row["calls_original"]-row["calls_extra"] ==
                                     expected["required_calls"]))
    matches = [x["match"] for x in checks if "match" in x]
    matches += [v["match"] for x in checks for v in x.get("fields", {}).values()]
    matches += [x["required_calls_match"] for x in checks if "required_calls_match" in x]
    return dict(status="MATCH_INDEPENDENT" if all(matches) else "MISMATCH",
                checks=checks, scientific_recomputation="c3-h2g-r1 from original tracks.csv")


def scalar_check(payload, study):
    expected = payload["expected"]; ids = expected["source_ids"]
    assert ids == payload["cohort"]["source_ids"] and len(ids) == 64
    index = row_index(payload["rows"])
    seed = 20261117 if study == "K1+" else 20261119
    assert expected["seed"] == seed and expected["bootstrap_draws"] == B
    comparisons = []; posthoc = []
    for mode in ("raw", "aligned"):
        aligned = mode == "aligned"
        contrasts = {"S_on-S_off": ("S_on", "S_off")} if study == "K1+" else {
            "P5_minus_S_off": ("P5", "S_off"), "S_on_minus_P5": ("S_on", "P5"),
            "S_on_minus_S_off": ("S_on", "S_off")}
        for contrast, (candidate, baseline) in contrasts.items():
            regions = expected["primary_scalars"][mode] if study == "K1+" else expected["contrasts"][mode][contrast]
            for region, metrics in regions.items():
                for metric, claim in metrics.items():
                    if metric not in METRICS:
                        continue
                    a, b = paired_columns(index, ids, candidate, baseline, aligned, region, metric)
                    check = interval_check(a, b, ids, seed, claim)
                    check.update(study=study, mode=mode, contrast=contrast, region=region, metric=metric)
                    comparisons.append(check)
                    if region == "tail" and metric in ("pq", "visqol"):
                        posthoc.append(dict(mode=mode, contrast=contrast, metric=metric,
                                            **influence(np.asarray(a)-np.asarray(b), ids)))
    # Report only the four independently recomputed scalar NI gates here.
    # No FAD bootstrap supplied by C1 is promoted to independent evidence.
    primary = "S_on-S_off" if study == "K1+" else "P5_minus_S_off"
    gates = {}
    for mode in ("raw", "aligned"):
        selected = [c for c in comparisons if c["mode"] == mode and c["contrast"] == primary]
        whole = {METRICS[c["metric"]]: c["recomputed"] for c in selected if c["region"] == "whole"}
        target = {METRICS[c["metric"]]: c["recomputed"] for c in selected if c["region"] == "tail"}
        gates[mode] = dict(tail_superiority=any(target[k]["lower"] > 0 for k in ("PQ", "ViSQOL")),
                          scalar_ni={k: (whole[k][side] >= margin if side == "lower"
                                        else whole[k][side] <= margin)
                                     for k, (side, margin) in NI.items() if k != "FAD"},
                          full_five_gate_status="INCOMPLETE_INDEPENDENT_FAD_PENDING")
    runtimes = {}
    by_source = {}
    for source in payload["inference_rows"]:
        sid = source["source_id"]
        assert sid not in by_source
        by_source[sid] = source
    for arm, claim in expected["runtime"]["per_arm"].items():
        values = [by_source[s]["arms"][arm]["record"]["pipeline_s_including_export"] for s in ids]
        runtimes["per_arm/"+arm] = interval_check(values, np.zeros(len(ids)), ids, seed, claim)
    for contrast, claim in expected["runtime"]["contrasts"].items():
        separator = "-" if study == "K1+" else "_minus_"
        a_name, b_name = contrast.split(separator)
        a = np.array([by_source[s]["arms"][a_name]["record"]["pipeline_s_including_export"] for s in ids])
        b = np.array([by_source[s]["arms"][b_name]["record"]["pipeline_s_including_export"] for s in ids])
        if study == "K1+":
            runtimes[contrast+"/seconds"] = interval_check(a, b, ids, seed, claim["seconds"])
            runtimes[contrast+"/mean_source_relative_delta"] = interval_check((a-b)/b, np.zeros(len(ids)), ids, seed, claim["relative_delta"])
            runtimes[contrast+"/ratio_of_means_descriptive"] = float(a.mean()/b.mean()-1)
        else:
            runtimes[contrast] = interval_check(a, b, ids, seed, claim)
    structure = None
    if study == "H1":
        checks = []
        for sid in ids:
            source = by_source[sid]; p5 = source["arms"]["P5"]; alias = source["arms"]["P5K1"]
            length = p5["record"]["input_frames"]
            normal = list(range(0, length, 880640))
            early = []
            for start in normal:
                early.append(start)
                if start+1320960 >= length:
                    break
            checks.append(dict(source_id=sid, normal_plan=normal, early_stop_plan=early,
                               same_plan=normal == early == p5["record"]["starts"],
                               alias_bytes=p5["sha256"] == alias["sha256"],
                               alias_record=p5["record"] == alias["record"],
                               alias_label=alias.get("alias_of") == "P5",
                               one_execution=source["new_execution_arms"] == ["P5"]))
        structure = dict(status="MATCH_INDEPENDENT" if all(
            all(c[k] for k in ("same_plan", "alias_bytes", "alias_record", "alias_label", "one_execution"))
            for c in checks) else "MISMATCH", checks=checks,
            interpretation="Structural identity on this length, not empirical equivalence")
    return dict(comparisons=comparisons, scalar_gates=gates, runtime=runtimes,
                structural=structure, post_hoc_influence=posthoc,
                limitations=["Independent FAD pending; no complete WIN certification",
                             "Runtime numerical reproduction does not prove hardware matching"])


def h5_check(payload):
    order = [("K1+", "S_on", "S_off", "tail", 64), ("K2", "peak", "hard", "whole", 56),
             ("K3", "Z646", "B645", "last3", 56), ("K5", "R10", "U10", "whole", 56),
             ("K7a", "N10", "L10", "blend_mean", 56), ("K7b", "L_grid", "W_grid", "blend_mean", 56)]
    rows = []; details = []
    for label, candidate, baseline, region, n in order:
        p = payload[label]; claim = p["expected"]; ids = p["original"]["source_ids"]
        assert ids == claim["source_ids"] and len(ids) == n
        if label != "K1+":
            assert ids == p["original"]["all_source_ids"][8:]
            assert not set(ids) & set(p["original"]["selection_source_ids"])
        assert (claim["chosen"], claim["baseline"], claim["target"]) == (candidate, baseline, region)
        index = row_index(p["rows"]); endpoints = {}
        for metric in ("pq", "visqol"):
            regions = ["blend_%02d" % i for i in range(9)] if label.startswith("K7") else [region]
            pairs = [paired_columns(index, ids, candidate, baseline, False, r, metric) for r in regions]
            # Form window-paired differences before the within-source average.
            d = np.mean(np.asarray([np.asarray(a)-np.asarray(b) for a, b in pairs]), axis=0)
            got = bootstrap_t_p(d, source_plan(n, 20261117))
            got.update(mean=float(d.mean()), sd=float(d.std(ddof=1)))
            e = claim["endpoints"][metric]
            exact = (got["status"] == e["status"] and got["p"] == e["p_used"] and
                     got.get("exceedances") == e.get("null_exceedances") and
                     matches_point(got["mean"], e["mean"]) and
                     matches_point(got["sd"], e["sd"]) and
                     matches_point(got.get("T", 0), e.get("t", 0)))
            endpoints[metric] = dict(status="MATCH_INDEPENDENT" if exact else "MISMATCH",
                                     recomputed=got, expected=e)
        rows.append(dict(claim=label, p_PQ=endpoints["pq"]["recomputed"]["p"],
                         p_ViSQOL=endpoints["visqol"]["recomputed"]["p"]))
        details.append(dict(claim=label, n=n, endpoints=endpoints))
    adjusted = holm_six(rows)
    for row, detail in zip(adjusted, details):
        expected = payload[row["claim"]]["expected"]
        same = row["p_claim"] == expected["p_claim"] and row["p_Holm"] == expected["p_holm"] and row["target_holm"] == expected["h5_verdict"]
        detail.update(holm=row, family_comparison="MATCH_INDEPENDENT" if same else "MISMATCH")
    return dict(rows=details, scope="Retrospective six target claims; composite WIN FWER not established",
                original_verdicts_changed=False)


def run_verification(payload):
    assert Path.cwd().parts[:3] == ("/", "kaggle", "working"), "Scientific code is Kaggle-only"
    assert np.__version__ == "2.1.3", "Use pinned NumPy from original runtime"
    start = time.monotonic()
    out = Path("c3-primary"); out.mkdir(exist_ok=True)
    result = dict(status="COMPLETE_C3_PRIMARY_VERIFICATION", python=platform.python_version(),
                  numpy=np.__version__, test60_opened=False, compute_location="Kaggle",
                  h2=h2_check(payload["h2"]), k1=scalar_check(payload["k1"], "K1+"),
                  h1=scalar_check(payload["h1"], "H1"), h5=h5_check(payload["h5"]))
    result["wall_s"] = time.monotonic()-start
    (out/"result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(json.dumps(dict(status=result["status"], h2=result["h2"]["status"], wall_s=result["wall_s"])))
