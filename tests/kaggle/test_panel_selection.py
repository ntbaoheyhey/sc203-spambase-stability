from pathlib import Path
import runpy

import pytest

from sonic_panel.analysis import METRICS, select
from sonic_refine.common import sha, write_json


def test_registered_selection_excludes_harm_and_breaks_ties_by_rtf():
    baseline = {"mel_ssim": 0.6, "mr_stft": 0.8, "lsd": 14.0,
                "si_sdr": 2.0, "fad_clap": 0.4, "pq": 7.8}
    table = [{"run_id": f"repeat_{i}", "repeat": True, "metrics": baseline} for i in range(3)]
    for index, (metrics, rtf) in enumerate([
        (dict(baseline, mel_ssim=0.64), 0.5),
        (dict(baseline, mel_ssim=0.64), 0.2),
        (dict(baseline, mel_ssim=0.66, pq=7.5), 0.1),
        (dict(baseline, mel_ssim=0.61), 0.1),
    ]):
        table.append({"run_id": f"config_{index}", "repeat": False, "metrics": metrics,
                      "config": {"fixture": index}, "config_sha256": str(index),
                      "metric_counts": {name: 64 for name in METRICS}, "mean_rtf": rtf})
    result = select(table, {"fixture": "baseline"}, b0_noise=0.0)
    assert [row["run_id"] for row in result["selected"]] == ["config_1", "config_0"]
    assert result["practical_thresholds"]["fad_clap"] == pytest.approx(0.04)
    assert all(value == 0 for value in result["baseline_noise_sd"].values())
    harmful = next(row for row in result["evaluated"] if row["run_id"] == "config_2")
    assert harmful["harmed"] == ["pq"]
    assert not harmful["eligible"]


def test_cp3_lock_rejects_running_unverified_and_partial_sweep(tmp_path, monkeypatch):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/lock_cp3.py"))
    monkeypatch.chdir(tmp_path)
    active = {"status": "RUNNING", "pending_verification": True, "budget_charged": False}
    for status, pending, charged in [("RUNNING", True, False), ("COMPLETE", True, True),
                                     ("COMPLETE", False, False)]:
        active.update(status=status, pending_verification=pending, budget_charged=charged)
        write_json(tmp_path / "b2/active-run.json", active)
        with pytest.raises(ValueError, match="Finish, charge, and verify"):
            script["main"](tmp_path)
        assert not (tmp_path / "b2/cp3-lock.json").exists()
    spec = tmp_path / "b2/sweep-spec.json"
    write_json(spec, {})
    evidence = tmp_path / "evidence"
    write_json(evidence / "b2-carry.json", {"completed": 1, "spec_sha256": sha(spec)})
    receipt = tmp_path / "verification.json"
    write_json(receipt, {"completed": 1, "carry_sha256": sha(evidence / "b2-carry.json")})
    active.update(status="COMPLETE", pending_verification=False, budget_charged=True,
                  evidence="evidence", verification="verification.json", verification_sha256=sha(receipt))
    write_json(tmp_path / "b2/active-run.json", active)
    with pytest.raises(ValueError, match="3264 verified"):
        script["main"](tmp_path)
    assert not (tmp_path / "b2/cp3-lock.json").exists()


def test_cp3_lock_preserves_existing_checkpoint(tmp_path):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/lock_cp3.py"))
    path = tmp_path / "b2/cp3-lock.json"
    write_json(path, {"fixture": "previous lock"})
    original = path.read_bytes()
    with pytest.raises(ValueError, match="immutable CP3 lock"):
        script["main"](tmp_path)
    assert path.read_bytes() == original

