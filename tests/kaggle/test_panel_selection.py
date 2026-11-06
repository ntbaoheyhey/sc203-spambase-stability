import pytest

from sonic_panel.analysis import METRICS, select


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

