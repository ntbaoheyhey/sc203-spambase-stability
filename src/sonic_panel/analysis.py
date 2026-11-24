"""Locked v5 aggregation and validation-only selection rules."""

from statistics import mean, stdev

import numpy as np

from sonic_panel.metrics import frechet_distance

METRICS = ("mel_ssim", "mr_stft", "lsd", "si_sdr", "fad_clap", "pq")
DIRECTIONS = {"mel_ssim": 1, "mr_stft": -1, "lsd": -1, "si_sdr": 1, "fad_clap": -1, "pq": 1}
FACTORS = {"steps": [5, 10, 20, 50], "guidance": [1, 2, 3, 5],
           "solver": ["Euler", "rk4"], "prompt": ["original", "short", "empty"],
           "segment_seconds": [10, 20, 30]}


def aggregate(records, spec, target_embeddings):
    table = []
    by_key = {(record["run_id"], record["id"]): record for record in records}
    if len(by_key) != len(records) or len(records) != len(spec["runs"]) * len(spec["rows"]):
        raise ValueError("Complete unique source receipts are required before analysis")
    for point in spec["runs"]:
        rows = [by_key[(point["run_id"], row["id"])] for row in spec["rows"]]
        metrics, counts = {}, {}
        for name in METRICS:
            if name == "fad_clap":
                metrics[name] = frechet_distance([row["embedding"] for row in rows], target_embeddings)
                counts[name] = len(rows)
            else:
                values = [row["metrics"][name] for row in rows if row["metrics"][name] is not None]
                metrics[name] = float(np.mean(values)) if values else None
                counts[name] = len(values)
        table.append({**point, "metrics": metrics, "metric_counts": counts,
                      "mean_rtf": float(np.mean([row["timing"]["rtf"] for row in rows]))})
    return table


def select(table, baseline_config, b0_noise):
    repeats = [row for row in table if row["repeat"]]
    if len(repeats) != 3:
        raise ValueError("Three independent baseline repeat passes are required")
    baseline = {name: mean(row["metrics"][name] for row in repeats) for name in METRICS}
    noise_sd = {name: stdev(row["metrics"][name] for row in repeats) for name in METRICS}
    noise_sd["mel_ssim"] = max(noise_sd["mel_ssim"], b0_noise)
    thresholds = {"mel_ssim": 0.02, "mr_stft": 0.05, "lsd": 0.5, "si_sdr": 1.0,
                  "fad_clap": max(0.01, 0.1 * baseline["fad_clap"]), "pq": 0.10}
    candidates, evaluated = [], []
    for row in table:
        if row["repeat"]:
            continue
        if any(row["metric_counts"][name] != 64 for name in METRICS):
            evaluated.append({"run_id": row["run_id"], "eligible": False, "reason": "incomplete_metrics"})
            continue
        deltas = {name: DIRECTIONS[name] * (row["metrics"][name] - baseline[name]) for name in METRICS}
        improved = [name for name in METRICS if deltas[name] > thresholds[name] and deltas[name] > 3 * noise_sd[name]]
        harmed = [name for name in METRICS if deltas[name] < -thresholds[name]]
        score = float(np.mean([deltas[name] / thresholds[name] for name in METRICS]))
        decision = {"run_id": row["run_id"], "eligible": bool(improved) and not harmed,
                    "improved": improved, "harmed": harmed, "directed_deltas": deltas,
                    "normalized_mean_effect": score, "mean_rtf": row["mean_rtf"],
                    "config_sha256": row["config_sha256"], "config": row["config"]}
        evaluated.append(decision)
        if decision["eligible"] and row["config"] != baseline_config:
            candidates.append(decision)
    candidates.sort(key=lambda row: (-len(row["improved"]), -row["normalized_mean_effect"],
                                    row["mean_rtf"], row["config_sha256"]))
    return {"baseline_repeat_mean": baseline, "baseline_noise_sd": noise_sd,
            "practical_thresholds": thresholds, "evaluated": evaluated, "selected": candidates[:2],
            "baseline_rule": "Mean of the three additional baseline repeats; first unique baseline is the sensitivity analysis"}
