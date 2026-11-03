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
    elapsed = 0.0
    for job in lane:
        folder = campaign / args.stage / job["name"]
        receipt = folder / "job.json"
        prior_seconds = 0.0
        if receipt.exists():
            prev = read_json(receipt)
            prior_seconds = prev["seconds"]
            elapsed += prior_seconds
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
        }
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
                )
                evaluate(
                    args.manifest,
                    root / "audio",
                    root / "cache",
                    folder / "validation",
                    {"refiner": checkpoint},
                    device=f"cuda:{args.lane}",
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
            completed.append(dict(job, summary=summary))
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
        winner = max(
            valid,
            key=lambda j: (
                j["summary"]["methods"]["refiner"]["mean_source_ssim"],
                -int(j["name"].split("_")[1]),
            ),
        )
        write_json(
            out / "selection.json",
            {
                "winner": winner["name"],
                "winner_config": winner["config"],
                "feasible": len(valid),
                "completed": len(completed),
                "selection": "validation SSIM subject to each attribute retention >=95%",
                "search_plan_sha256": sha(plan),
                "manifest_sha256": sha(args.manifest),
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


def importance(completed, path):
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
    from sklearn.metrics import r2_score

    distributions = {k: CategoricalDistribution(v) for k, v in CATEGORIES.items()}
    distributions.update(
        {k: FloatDistribution(lo, hi, log=True) for k, (lo, hi) in LOGS.items()}
    )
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
    import pandas as pd

    frame = pd.DataFrame([j["params"] for j in completed])
    for key in LOGS:
        frame[key] = np.log(frame[key])
    x = pd.get_dummies(frame, columns=list(CATEGORIES)).to_numpy(dtype=float)
    y = np.array([t.value for t in study.trials])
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
    for _ in range(200):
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
                samples[key].append(values.get(key, 0.0))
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
        and failures <= 20
    )
    write_json(
        path,
        {
            "fANOVA": fanova,
            "PED_ANOVA": ped,
            "oof_r2": r2,
            "category_counts": counts,
            "bootstrap_resamples": 200,
            "bootstrap_failures": failures,
            "fANOVA_ci95": {
                k: np.quantile(v, [0.025, 0.975]).tolist() if v else None
                for k, v in samples.items()
            },
            "interpretation": "exploratory_main_effects"
            if reliable
            else "inconclusive",
            "objective": "raw validation SSIM; constraint feasibility reported separately",
            "pairwise_interactions": "not estimated; Optuna public fANOVA interface reports main effects only",
        },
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
