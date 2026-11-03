"""Fixed Sobol search and three-seed confirmation. Validation only until final lock."""

import argparse
import copy
from pathlib import Path
import subprocess
import sys
import time
import traceback
import numpy as np
from scipy.stats import qmc
from .common import ROOT, read_json, write_json, sha, source_digest, now, run_record

CATEGORIES = {
    "width": [32, 64, 128],
    "depth": [1, 2, 3],
    "bound": [0.05, 0.1, 0.25],
    "smoothing": [1, 3, 7],
    "conditioning": [False, True],
    "chunk_seconds": [2.0, 4.0],
}
LOGS = {
    "learning_rate": (1e-5, 1e-3),
    "mrstft_weight": (0.5, 2.0),
    "attribute_weight": (0.1, 10.0),
    "identity_weight": (0.1, 10.0),
}
SEEDS = [203, 1203, 2203]


def make_trials(base, n=32, seed=203):
    if n != 32:
        raise ValueError("Prespecified search has exactly 32 trials")
    points = qmc.Sobol(d=len(LOGS), scramble=True, seed=seed).random_base2(5)
    rng = np.random.default_rng(seed)
    columns = {}
    for name, values in CATEGORIES.items():
        col = np.resize(np.array(values, dtype=object), n)
        rng.shuffle(col)
        columns[name] = col.tolist()
    trials = []
    for i, point in enumerate(points):
        params = {name: columns[name][i] for name in CATEGORIES}
        for j, (name, (low, high)) in enumerate(LOGS.items()):
            params[name] = float(np.exp(np.log(low) + point[j] * np.log(high / low)))
        cfg = copy.deepcopy(base)
        for name, value in params.items():
            if name in cfg["head"]:
                cfg["head"][name] = value
            else:
                cfg[name] = value
        cfg["seed"] = seed
        trials.append({"name": f"trial_{i:02d}", "params": params, "config": cfg})
    return trials


def make_confirmation(config):
    jobs = []
    for seed in SEEDS:
        for kind in ["refiner", "no_preservation", "no_prompt"]:
            cfg = copy.deepcopy(config)
            cfg["seed"] = seed
            if kind == "no_preservation":
                cfg["identity_weight"] = 0.0
            if kind == "no_prompt":
                cfg["head"]["conditioning"] = False
            name = kind if seed == SEEDS[0] else f"{kind}_s{seed}"
            jobs.append({"name": name, "config": cfg})
    return jobs


def run_lane(args):
    from .train import train
    from .evaluate import evaluate

    root = Path(args.root)
    campaign = root / "campaign"
    plan = read_json(campaign / f"{args.stage}-plan.json")
    lane = plan["jobs"][args.lane :: args.gpus]
    # Count every prior job before allowing a retry of an earlier failed job.
    elapsed = sum(
        float(read_json(p).get("seconds", 0.0))
        for job in lane
        if (p := campaign / args.stage / job["name"] / "job.json").exists()
    )
    for job in lane:
        folder = campaign / args.stage / job["name"]
        receipt = folder / "job.json"
        prior_seconds = 0.0
        prev = {}
        if receipt.exists():
            prev = read_json(receipt)
            prior_seconds = float(prev.get("seconds", 0.0))
            if prev["status"] == "completed":
                if sha(folder / "train/latest.pt") != prev["checkpoint_sha256"]:
                    raise ValueError("Completed campaign checkpoint changed")
                continue
            # A failed trial may resume the same config, but never be replaced by a new draw.
        if elapsed >= args.max_gpu_hours * 3600 / args.gpus:
            print(
                "Lane budget exhausted; export and review measured costs.", flush=True
            )
            break
        start = time.monotonic()
        folder.mkdir(parents=True, exist_ok=True)
        record = {
            "name": job["name"],
            "config": job["config"],
            "started_utc": now(),
            "status": "running",
            "seconds": prior_seconds,
            "attempt": int(prev.get("attempt", 0)) + 1,
            "time_accounting": "durable heartbeat lower bound after abrupt process death",
        }
        write_json(receipt, record)

        def heartbeat():
            record["seconds"] = prior_seconds + time.monotonic() - start
            record["heartbeat_utc"] = now()
            write_json(receipt, record)

        try:
            with run_record(
                root / "events" / f"campaign-{time.time_ns()}", "campaign_job", job
            ):
                checkpoint = train(
                    args.manifest,
                    root / "audio",
                    root / "cache",
                    folder / "train",
                    job["config"],
                    f"cuda:{args.lane}",
                    resume=(folder / "train/lock.json").exists(),
                    heartbeat=heartbeat,
                )
                evaluate(
                    args.manifest,
                    root / "audio",
                    root / "cache",
                    folder / "validation",
                    {"refiner": checkpoint},
                    device=f"cuda:{args.lane}",
                    heartbeat=heartbeat,
                )
            record.update(status="completed", checkpoint_sha256=sha(checkpoint))
        except Exception as exc:
            record.update(status="failed", error=type(exc).__name__ + ": " + str(exc))
            (folder / "traceback.txt").write_text(traceback.format_exc())
        finally:
            duration = time.monotonic() - start
            elapsed += duration
            record["seconds"] = duration + prior_seconds
            write_json(receipt, record)


def run_stage(args):
    root = Path(args.root)
    out = root / "campaign"
    out.mkdir(parents=True, exist_ok=True)
    if (root / "TEST_CONSUMPTION.json").exists():
        raise ValueError("Test already opened; development campaign is closed")
    base = read_json(args.config)
    if args.stage == "search":
        jobs = make_trials(base)
    else:
        selected = read_json(out / "selection.json")
        jobs = make_confirmation(selected["winner_config"])
    identity = {
        "schema": "sonic-campaign-1",
        "manifest_sha256": sha(args.manifest),
        "code_sha256": source_digest(),
        "jobs": jobs,
        "stage": args.stage,
        "max_gpu_hours": args.max_gpu_hours,
        "gpus": args.gpus,
    }
    plan = out / f"{args.stage}-plan.json"
    if plan.exists() and read_json(plan) != identity:
        raise ValueError("Campaign plan changed; do not rewrite existing trials")
    write_json(plan, identity)
    procs = []
    for lane in range(args.gpus):
        log = (out / f"{args.stage}-gpu{lane}.log").open("a")
        argv = [
            sys.executable,
            "-m",
            "sonic_refine.campaign",
            args.stage,
            "--root",
            str(root),
            "--manifest",
            args.manifest,
            "--config",
            args.config,
            "--gpus",
            str(args.gpus),
            "--max-gpu-hours",
            str(args.max_gpu_hours),
            "--lane",
            str(lane),
        ]
        procs.append(
            (subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT), log)
        )
    for proc, log in procs:
        proc.wait()
        log.close()
    if any(p.returncode for p, _ in procs):
        raise RuntimeError("Campaign lane failed; inspect preserved logs")
    completed = []
    for job in jobs:
        folder = out / args.stage / job["name"]
        if (folder / "job.json").exists() and read_json(folder / "job.json")[
            "status"
        ] == "completed":
            summary = read_json(folder / "validation/summary.json")
            completed.append(
                dict(
                    job,
                    summary=summary,
                    diagnostics=read_json(folder / "validation/diagnostics.json"),
                )
            )
    write_json(
        out / f"{args.stage}-status.json",
        {
            "completed": len(completed),
            "planned": len(jobs),
            "complete": len(completed) == len(jobs),
        },
    )
    if args.stage == "search":
        valid = [
            j for j in completed if j["summary"]["methods"]["refiner"]["constraint_met"]
        ]
        if len(completed) < 26 or not valid:
            raise RuntimeError(
                "Need >=26 completed trials and a feasible candidate; no selection/test unlock"
            )
        winner = select_winner(valid)
        write_json(
            out / "selection.json",
            {
                "winner": winner["name"],
                "winner_config": winner["config"],
                "feasible": len(valid),
                "completed": len(completed),
                "selection": "validation SSIM subject to attribute retention >=95%; within 0.005 prefer fewer parameters, then lower head RTF, then trial ID",
                "search_plan_sha256": sha(plan),
                "manifest_sha256": sha(args.manifest),
                "prompt_ablation_degenerate": not winner["config"]["head"][
                    "conditioning"
                ],
            },
        )
        importance(completed, out / "importance.json")
    else:
        if len(completed) != len(jobs):
            raise RuntimeError("Confirmation incomplete; preserve outputs and resume")
        checkpoints = {
            j["name"]: str(out / "confirm" / j["name"] / "train/latest.pt")
            for j in jobs
        }
        write_json(out / "checkpoints.json", checkpoints)
        from .evaluate import evaluate

        evaluate(
            args.manifest,
            root / "audio",
            root / "cache",
            out / "validation",
            checkpoints,
            device="cuda:0",
        )


def select_winner(valid):
    best_score = max(
        j["summary"]["methods"]["refiner"]["mean_source_ssim"] for j in valid
    )
    tied = [
        j
        for j in valid
        if best_score - j["summary"]["methods"]["refiner"]["mean_source_ssim"]
        <= 0.005 + 1e-12
    ]
    return min(
        tied,
        key=lambda j: (
            j["summary"]["methods"]["refiner"]["parameters"],
            j["summary"]["methods"]["refiner"]["mean_head_rtf"],
            j["name"],
        ),
    )


def main_importance(completed, resamples=200):
    """Optuna fANOVA + PED, OOF diagnostic, 200 bootstrap rank uncertainty."""
    import optuna
    from optuna.distributions import FloatDistribution, CategoricalDistribution
    from optuna.importance import (
        FanovaImportanceEvaluator,
        PedAnovaImportanceEvaluator,
        get_param_importances,
    )
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import KFold, cross_val_predict
    from sklearn.metrics import r2_score, mean_absolute_error

    distributions = {k: CategoricalDistribution(v) for k, v in CATEGORIES.items()}
    distributions.update(
        {k: FloatDistribution(lo, hi, log=True) for k, (lo, hi) in LOGS.items()}
    )
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(direction="maximize")
    for j in completed:
        study.add_trial(
            optuna.trial.create_trial(
                params=j["params"],
                distributions=distributions,
                value=j["summary"]["methods"]["refiner"]["mean_source_ssim"],
            )
        )
    # Balanced one-hot features for out-of-fold surrogate diagnostics; never training-set R2.
    from .interactions import encode

    x = encode([j["params"] for j in completed], CATEGORIES, LOGS)
    y = np.array([t.value for t in study.trials])
    if len(y) < 5 or np.ptp(y) <= 1e-15:
        return {
            "interpretation": "inconclusive",
            "reason": "too few trials or constant objective",
        }
    model = RandomForestRegressor(
        n_estimators=64, max_depth=16, random_state=4203, n_jobs=1
    )
    pred = cross_val_predict(model, x, y, cv=KFold(5, shuffle=True, random_state=4203))
    r2 = float(r2_score(y, pred))
    fanova = get_param_importances(
        study, evaluator=FanovaImportanceEvaluator(n_trees=64, max_depth=16, seed=4203)
    )
    ped = get_param_importances(
        study,
        evaluator=PedAnovaImportanceEvaluator(
            baseline_quantile=0.25, evaluate_on_local=False
        ),
    )
    rng = np.random.default_rng(4203)
    samples = {k: [] for k in distributions}
    failures = 0
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    for _ in range(resamples):
        boot = optuna.create_study(direction="maximize")
        for index in rng.integers(0, len(study.trials), size=len(study.trials)):
            boot.add_trial(study.trials[int(index)])
        try:
            values = get_param_importances(
                boot,
                evaluator=FanovaImportanceEvaluator(
                    n_trees=64, max_depth=16, seed=4203
                ),
            )
            for key in samples:
                if key in values:
                    samples[key].append(values[key])
        except (ValueError, RuntimeError):
            failures += 1
    counts = {
        k: {str(v): sum(j["params"][k] == v for j in completed) for v in choices}
        for k, choices in CATEGORIES.items()
    }
    reliable = (
        len(completed) >= 26
        and r2 >= 0.3
        and min(n for c in counts.values() for n in c.values()) >= 5
        and failures <= 0.1 * resamples
        and min(map(len, samples.values())) >= 0.9 * resamples
    )
    return {
        "fANOVA": fanova,
        "PED_ANOVA": ped,
        "oof_r2": r2,
        "oof_mae": float(mean_absolute_error(y, pred)),
        "category_counts": counts,
        "feasibility_by_category": {
            k: {
                str(v): sum(
                    j["params"][k] == v
                    and j["summary"]["methods"]["refiner"]["constraint_met"]
                    for j in completed
                )
                for v in choices
            }
            for k, choices in CATEGORIES.items()
        },
        "bootstrap_resamples": resamples,
        "bootstrap_valid_by_parameter": {k: len(v) for k, v in samples.items()},
        "bootstrap_failures": failures,
        "fANOVA_ci95": {
            k: np.quantile(v, [0.025, 0.975]).tolist() if v else None
            for k, v in samples.items()
        },
        "interpretation": "exploratory_main_effects" if reliable else "inconclusive",
        "objective": "raw validation SSIM; constraint feasibility reported separately",
        "pairwise_interactions": "see pairwise-surrogate.json; separate approximate estimator",
    }


def importance(completed, path, resamples=200):
    from .interactions import pairwise_analysis
    from scipy.stats import spearmanr

    overall = main_importance(completed, resamples)
    write_json(path, overall)
    reliable = overall["interpretation"] == "exploratory_main_effects"
    write_json(
        Path(path).with_name("pairwise-surrogate.json"),
        pairwise_analysis(completed, CATEGORIES, LOGS, reliable, resamples),
    )
    groups = sorted(
        set.intersection(*(set(j["diagnostics"]["by_group"]) for j in completed))
    )
    results = {}
    for group in groups:
        subset = [
            dict(j, summary={"methods": j["diagnostics"]["by_group"][group]})
            for j in completed
        ]
        results[group] = main_importance(subset, resamples)
    stability = {}
    from itertools import combinations

    for a, b in combinations(groups, 2):
        av, bv = results[a].get("fANOVA", {}), results[b].get("fANOVA", {})
        keys = sorted(set(av) & set(bv))
        if not keys:
            stability[a + " vs " + b] = {"interpretation": "inconclusive"}
            continue
        correlation = float(
            spearmanr([av[k] for k in keys], [bv[k] for k in keys]).statistic
        )
        stability[a + " vs " + b] = {
            "spearman": correlation if np.isfinite(correlation) else None,
            "top3_overlap": len(
                set(sorted(av, key=av.get, reverse=True)[:3])
                & set(sorted(bv, key=bv.get, reverse=True)[:3])
            ),
            "interpretation": "exploratory"
            if all(
                results[g]["interpretation"] == "exploratory_main_effects"
                for g in [a, b]
            )
            else "inconclusive",
            "uncertainty": "See paired trial-bootstrap intervals per group; rank correlation is descriptive only",
        }
    write_json(
        Path(path).with_name("importance-by-group.json"),
        {"groups": results, "stability": stability},
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["search", "confirm"])
    p.add_argument("--root", default="/kaggle/working/sc203_run")
    p.add_argument("--manifest", default=str(ROOT / "configs/kaggle/manifest.jsonl"))
    p.add_argument("--config", default=str(ROOT / "configs/kaggle/refiner.json"))
    p.add_argument("--gpus", type=int, default=2)
    p.add_argument("--max-gpu-hours", type=float, default=24)
    p.add_argument("--lane", type=int)
    args = p.parse_args()
    if args.gpus not in (1, 2) or args.max_gpu_hours <= 0:
        p.error("Use 1–2 GPUs and positive budget")
    if args.lane is None:
        run_stage(args)
    else:
        run_lane(args)


if __name__ == "__main__":
    main()
