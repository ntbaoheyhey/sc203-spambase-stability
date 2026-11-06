import numpy as np
import pytest
from pathlib import Path
import runpy

from sonic_panel.final_analysis import (
    adjust_and_decide,
    fad_comparison,
    sample_frechet,
    source_comparison,
)
from sonic_panel.metrics import frechet_distance
from sonic_panel.analysis import METRICS
from sonic_refine.common import digest, read_json, sha, write_json


def test_svd_fad_matches_locked_recipe_with_repeated_bootstrap_sources():
    rng = np.random.default_rng(9203)
    target = rng.normal(size=(12, 32))
    candidate = target + rng.normal(size=target.shape) * .1
    for scale in (1, 1e-3, 1e-7):
        for sampled in [np.arange(12), rng.integers(12, size=12), np.zeros(12, dtype=int)]:
            assert sample_frechet(scale * candidate[sampled], scale * target[sampled]) == pytest.approx(
                frechet_distance(scale * candidate[sampled], scale * target[sampled]), abs=1e-10)
    assert sample_frechet(target, target) < 1e-10
    with pytest.raises(ValueError, match="finite"):
        sample_frechet([[np.nan], [1]], [[0], [1]])


def test_source_bootstrap_keeps_seeds_together_and_handles_undefined_pairs():
    baseline = np.zeros((8, 3))
    candidate = baseline + np.array([-.3, .1, .5])
    source_ids = [str(i) for i in range(8)]
    result = source_comparison(candidate, baseline, source_ids, "mel_ssim", resamples=100)
    assert result["n_sources"] == 8
    assert result["mean_delta"] == pytest.approx(.1)
    assert result["ci95"] == pytest.approx([.1, .1])
    assert result["p_unadjusted"] == pytest.approx(2 / 256)
    same = source_comparison(baseline, baseline, source_ids, "mel_ssim", resamples=100)
    assert same["p_unadjusted"] == 1
    candidate[0, 0] = np.nan
    missing = source_comparison(candidate, baseline, source_ids, "si_sdr", resamples=100)
    assert missing["excluded_sources"] == ["0"]
    assert missing["n_sources"] == 7


def test_fad_bootstrap_uses_all_seed_embeddings_and_holm_family():
    rng = np.random.default_rng(7)
    target = rng.normal(size=(8, 4))
    candidate = np.repeat(target[:, None], 3, axis=1)
    baseline = candidate + 1
    result = fad_comparison(candidate, baseline, target, resamples=100)
    assert result["mean_delta"] == pytest.approx(4)
    assert result["ci95"] == pytest.approx([4, 4])
    same = fad_comparison(candidate, candidate, target, resamples=100)
    assert same["mean_delta"] == 0
    assert same["p_unadjusted"] == 1
    source_result = {"metric": "mel_ssim", "status": "complete", "p_unadjusted": .03,
                     "mean_delta": .04, "ci95": [.01, .05]}
    final = adjust_and_decide([result, source_result], {"fad_clap": 0, "mel_ssim": 0},
                              {"fad_clap": .04, "mel_ssim": .02})
    assert all(record["holm_family_size"] == 2 for record in final)
    assert final[0]["practical_threshold"] == pytest.approx(.4)
    assert final[0]["p_holm"] == pytest.approx(2 / 101)
    assert final[1]["p_holm"] == .03
    assert all(record["supported_under_preregistered_rule"] for record in final)


def final_analysis_fixture(tmp_path, monkeypatch):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/analyze_heldout.py"))
    monkeypatch.chdir(tmp_path)
    for name in ("src/sonic_panel/final_analysis.py", "src/sonic_refine/metrics.py", "src/msr_lab/research.py"):
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture source identity\n")
    root = Path("outputs/fixture")
    rows = [{"id": f"source_{i}", "source_id": f"source_{i}"} for i in range(128)]
    config = {"fixture": "baseline"}
    selected = [{"run_id": "config_1", "config": {"fixture": "candidate"}}]
    selection = {"selected": selected, "baseline_noise_sd": dict.fromkeys(METRICS, 0),
                 "practical_thresholds": dict.fromkeys(METRICS, .01)}
    analysis_path = root / "b2/analysis/summary.json"
    write_json(analysis_path, {"selection": selection})
    lock_path = root / "b2/cp3-lock.json"
    write_json(lock_path, {"status": "verified_selected", "selected": selected,
                          "baseline_config": config, "analysis_sha256": sha(analysis_path),
                          "heldout_rows_sha256": digest(rows)})
    points = [{"run_id": f"{method['run_id']}_{seed}", "method": method["run_id"],
               "generation_seed": seed, "config": method["config"]}
              for method in [{"run_id": "baseline", "config": config}, *selected]
              for seed in (203, 1203, 2203)]
    spec_path = root / "b3/heldout-spec.json"
    write_json(spec_path, {"cp3_lock_sha256": sha(lock_path), "rows": rows, "runs": points,
                          "scientific_files": {"src/sonic_refine/metrics.py": sha("src/sonic_refine/metrics.py")}})
    records = [{**point, **row, "attempt_id": "heldout-a1", "config_sha256": digest(point["config"]),
                "spec_sha256": sha(spec_path), "metrics": dict.fromkeys(METRICS, 1),
                "embedding": [1., 0.], "target_embedding": [1., 0.]}
               for point in points for row in rows]
    evidence = root / "evidence"
    write_json(evidence / "b2-carry.json", {"spec_sha256": sha(spec_path), "completed": len(records), "records": records})
    write_json(evidence / "session.json", {"fixture": "charged session"})
    receipt_path = root / "b3/verifications/heldout-a1.json"
    write_json(receipt_path, {"status": "verified", "spec_sha256": sha(spec_path),
                             "carry_sha256": sha(evidence / "b2-carry.json"),
                             "files": {"session.json": sha(evidence / "session.json"),
                                       "b2-carry.json": sha(evidence / "b2-carry.json")}})
    write_json(root / "b3/active-run.json", {"status": "COMPLETE", "budget_charged": True,
               "pending_verification": False, "verification": str(receipt_path),
               "verification_sha256": sha(receipt_path), "evidence": str(evidence)})
    write_json(root / "b2/budget-ledger.json", {"charged_t4_hours": 1, "phase_cap_t4_hours": 36,
               "attempts": {"heldout-a1": {"evidence": str(evidence),
                                           "session_sha256": sha(evidence / "session.json")}}})

    def comparison(metric):
        return {"metric": metric, "status": "complete", "n_sources": 128,
                "mean_delta": .1, "baseline_mean": 1., "candidate_mean": 1.1,
                "ci95": [.05, .15], "p_unadjusted": .001}

    namespace = script["main"].__globals__
    monkeypatch.setitem(namespace, "source_comparison", lambda candidate, baseline, ids, metric: comparison(metric))
    monkeypatch.setitem(namespace, "fad_comparison", lambda candidate, baseline, target: comparison("fad_clap"))
    return root, script["main"]


def test_final_analysis_audit_recomputes_and_seals_receipt(tmp_path, monkeypatch):
    root, main = final_analysis_fixture(tmp_path, monkeypatch)
    main(root)
    assert not (root / "b3/analysis-verification.json").exists()
    main(root, verify=True)
    path = root / "b3/analysis-verification.json"
    receipt = read_json(path)
    assert receipt["status"] == "verified" and receipt["completed_clips"] == 768
    assert receipt["summary_sha256"] == sha(root / "b3/analysis/summary.json")
    original = path.read_bytes()
    with pytest.raises(ValueError, match="immutable"):
        main(root)
    assert path.read_bytes() == original


def test_final_analysis_audit_rejects_changed_statistics_and_artifacts(tmp_path, monkeypatch):
    root, main = final_analysis_fixture(tmp_path, monkeypatch)
    main(root)
    path = root / "b3/analysis/config_1/mel_ssim.json"
    original = path.read_bytes()
    changed = read_json(path)
    changed["mean_delta"] = 1
    write_json(path, changed)
    with pytest.raises(ValueError, match="Recomputed final comparison differs"):
        main(root, verify=True)
    assert not (root / "b3/analysis-verification.json").exists()
    path.write_bytes(original)
    write_json(root / "evidence/session.json", {"fixture": "changed"})
    with pytest.raises(ValueError, match="verified, charged evidence"):
        main(root, verify=True)
    assert not (root / "b3/analysis-verification.json").exists()
