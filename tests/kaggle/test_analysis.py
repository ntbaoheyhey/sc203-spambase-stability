"""Regression tests use synthetic records; no dataset/model quality claims."""

from types import SimpleNamespace
import importlib
import numpy as np
import pytest
from sonic_refine.common import write_json, read_json, write_jsonl
from sonic_refine.metrics import paired_summary
from sonic_refine.analysis import hypothesis_decisions, values_by_source
from sonic_refine.interactions import interaction_design, pair_variances
from sonic_refine.campaign import select_winner, run_lane


def test_pairwise_removes_main_effects_and_detects_product():
    design = interaction_design({"a": [-1, 1], "b": [-1, 1], "c": [-1, 1]}, {})
    additive, _ = pair_variances(lambda x: x[:, 1] + 2 * x[:, 3] + x[:, 5], design)
    assert max(v["variance"] for v in additive.values()) < 1e-25
    interaction, _ = pair_variances(
        lambda x: (2 * x[:, 1] - 1) * (2 * x[:, 3] - 1) + x[:, 5], design
    )
    assert interaction["a × b"]["variance"] == pytest.approx(1)
    assert interaction["a × c"]["variance"] < 1e-25
    constant, _ = pair_variances(lambda x: np.ones(len(x)), design)
    assert all(v["variance_fraction"] is None for v in constant.values())


def test_rank_effect_clusters_and_zero_handling():
    rows = [
        {
            "source_id": str(i),
            "methods": {"ours": {"mel_ssim": v}, "base": {"mel_ssim": 0}},
        }
        for i, v in enumerate([1, 2, -3, 0])
    ]
    summary = paired_summary(rows, "ours", "base", resamples=100)
    assert summary["rank_biserial"] == 0
    assert summary["n_nonzero"] == 3
    duplicate = paired_summary(rows * 2, "ours", "base", resamples=100)
    assert summary == duplicate
    zero = paired_summary([rows[-1]], "ours", "base", resamples=100)
    assert zero["rank_biserial"] is None and zero["p_unadjusted"] == 1
    assert len(values_by_source(rows * 2, "ours", "mel_ssim")) == 4


def test_hypothesis_requires_effect_ci_holm_and_restoration():
    evidence = {"mean_delta": 0.04, "ci95": [0.01, 0.07], "p_holm": 0.01}
    stats = {
        "restoration_constraint_met": True,
        "comparisons": {
            c: dict(evidence) for c in ["baseline", "blend_1", "no_preservation"]
        },
    }
    assert all(
        v["supported_under_prespecified_rule"]
        for v in hypothesis_decisions(stats, "blend_1").values()
    )
    stats["comparisons"]["baseline"]["ci95"][0] = -0.01
    assert not hypothesis_decisions(stats, "blend_1")["H1"][
        "supported_under_prespecified_rule"
    ]
    stats["restoration_constraint_met"] = False
    assert not any(
        v["supported_under_prespecified_rule"]
        for v in hypothesis_decisions(stats, "blend_1").values()
    )


def test_tie_rule_prefers_small_then_fast_then_id():
    def candidate(name, score, params, rtf):
        return {
            "name": name,
            "summary": {
                "methods": {
                    "refiner": {
                        "mean_source_ssim": score,
                        "parameters": params,
                        "mean_head_rtf": rtf,
                    }
                }
            },
        }

    best = candidate("trial_00", 0.8, 100, 0.1)
    small = candidate("trial_02", 0.795, 50, 0.2)
    too_low = candidate("trial_01", 0.794, 1, 0.01)
    assert select_winner([best, small, too_low]) is small
    fast = candidate("trial_03", 0.796, 50, 0.1)
    assert select_winner([best, small, fast]) is fast


def test_campaign_recovers_running_receipt_without_seconds(tmp_path, monkeypatch):
    folder = tmp_path / "campaign/search/trial_00"
    cfg = {"seed": 203}
    write_json(
        tmp_path / "campaign/search-plan.json",
        {"jobs": [{"name": "trial_00", "config": cfg}]},
    )
    write_json(folder / "job.json", {"status": "running", "config": cfg})
    observed = []

    def train(*args, **kwargs):
        kwargs["heartbeat"]()
        observed.append(read_json(folder / "job.json"))
        p = folder / "train/latest.pt"
        p.parent.mkdir(parents=True)
        p.write_bytes(b"fixture")
        return p

    monkeypatch.setattr(importlib.import_module("sonic_refine.train"), "train", train)
    monkeypatch.setattr(
        importlib.import_module("sonic_refine.evaluate"),
        "evaluate",
        lambda *a, **kw: kw["heartbeat"](),
    )
    args = SimpleNamespace(
        root=tmp_path,
        stage="search",
        lane=0,
        gpus=1,
        max_gpu_hours=1,
        manifest="unused",
    )
    run_lane(args)
    assert observed[0]["seconds"] >= 0
    assert read_json(folder / "job.json")["status"] == "completed"
    # The completed checkpoint is reused, not trained again.
    run_lane(args)
    assert len(observed) == 1


def test_campaign_counts_later_completed_jobs_before_retry(tmp_path, monkeypatch):
    jobs = [{"name": f"trial_{i:02d}", "config": {}} for i in range(2)]
    write_json(tmp_path / "campaign/search-plan.json", {"jobs": jobs})
    write_json(
        tmp_path / "campaign/search/trial_00/job.json",
        {"status": "failed", "seconds": 1},
    )
    write_json(
        tmp_path / "campaign/search/trial_01/job.json",
        {"status": "completed", "seconds": 3600},
    )

    def forbidden(*a, **k):
        pytest.fail("Prior lane budget must prevent new work")

    monkeypatch.setattr(
        importlib.import_module("sonic_refine.train"), "train", forbidden
    )
    run_lane(
        SimpleNamespace(
            root=tmp_path,
            stage="search",
            lane=0,
            gpus=1,
            max_gpu_hours=1,
            manifest="unused",
        )
    )
    assert (
        read_json(tmp_path / "campaign/search/trial_00/job.json")["status"] == "failed"
    )


def test_multiseed_does_not_multiply_source_count(tmp_path):
    from sonic_refine.evaluate import multiseed_statistics

    rows = []
    for i in range(4):
        methods = {}
        for name, ssim, error in [
            ("input", 0.4, 1.0),
            ("baseline", 0.5, 0.5),
            ("blend_1", 0.5, 0.5),
        ] + [
            (kind + suffix, 0.55, 0.5)
            for kind in ["refiner", "no_preservation"]
            for suffix in ["", "_s1203", "_s2203"]
        ]:
            methods[name] = {
                "mel_ssim": ssim,
                "wave_mae": error,
                "attributes": {"comp": error},
            }
        rows.append({"source_id": str(i), "methods": methods})
    path = tmp_path / "scores.jsonl"
    write_jsonl(path, rows)
    result = multiseed_statistics(path, "blend_1")
    assert result["comparisons"]["baseline"]["n_sources"] == 4
    assert result["comparisons"]["no_preservation"]["p_holm"] == 1
