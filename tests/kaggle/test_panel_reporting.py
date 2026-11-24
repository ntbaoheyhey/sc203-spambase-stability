from pathlib import Path
import runpy

import pytest

from sonic_refine.common import read_json, sha, write_json


REPORT = Path(__file__).parents[2] / "scripts/v5/report.py"


def test_report_discloses_cpu_replay_and_checks_provenance(tmp_path):
    report = runpy.run_path(str(REPORT))
    assert report['replay_lines']([{'attempt_id': 'earlier'}]) == []
    replay = tmp_path / 'cpu.json'
    diagnostic = tmp_path / 'diagnostic.json'
    write_json(replay, {'status': 'passed'})
    write_json(diagnostic, {'key': 'config_39/source', 'absolute_error': 1.969102e-7,
                            'audit_tolerance': 1e-7})
    receipt = {'attempt_id': 'sweep-a5', 'independent_cpu_replay': {
        'receipt': str(replay), 'sha256': sha(replay), 'n_clips': 667,
        'local_mismatch_diagnostic': str(diagnostic),
        'local_mismatch_diagnostic_sha256': sha(diagnostic)}}
    text = '\n'.join(report['replay_lines']([receipt]))
    assert '667 clip' in text and 'macOS ARM' in text and 'còn chưa phân lập' in text
    write_json(replay, {'status': 'changed'})
    with pytest.raises(ValueError, match='replay evidence changed'):
        report['replay_lines']([receipt])


def test_report_requires_locked_validation_and_final_analysis(tmp_path):
    report = runpy.run_path(str(REPORT))
    assert report["verified_analyses"](tmp_path) == (None, None)
    summary = {"selection": {"selected": []}}
    path = tmp_path / "b2/analysis/summary.json"
    write_json(path, summary)
    # Provisional analysis must remain absent from report results until CP3.
    assert report["verified_analyses"](tmp_path) == (None, None)
    lock_path = tmp_path / "b2/cp3-lock.json"
    lock = {"status": "verified_no_selection", "selected": [],
            "analysis_sha256": sha(path), "analysis_files": {"summary.json": sha(path)}}
    write_json(lock_path, lock)
    assert report["verified_analyses"](tmp_path) == (summary, None)
    write_json(path, {"selection": {"selected": ["changed"]}})
    with pytest.raises(ValueError, match="validation analysis changed"):
        report["verified_analyses"](tmp_path)


def test_report_discloses_composite_replay_without_accepting_failed_cpu_clip(tmp_path):
    report = runpy.run_path(str(REPORT))
    diagnostic = tmp_path / 'diagnostic.json'
    composite = tmp_path / 'composite.json'
    cpu = tmp_path / 'cpu.json'
    t4 = tmp_path / 't4.json'
    stages = tmp_path / 'stages.json'
    write_json(diagnostic, {'key': 'config_39/source'})
    write_json(cpu, {'status': 'mismatch'})
    write_json(t4, {'status': 'passed'})
    write_json(stages, {'status': 'diagnostic'})
    write_json(composite, {'status': 'passed', 'audit_tolerance': 1e-7, 'n_clips': 667,
        'cpu_accepted_clips': 666, 't4_host_accepted_clips': 1, 'maximum_errors': {'mel_ssim': 8.9e-8}})
    replay = {'receipt': str(composite), 'sha256': sha(composite), 'n_clips': 667,
        'local_mismatch_diagnostic': str(diagnostic), 'local_mismatch_diagnostic_sha256': sha(diagnostic),
        'sources': {label: {'receipt': str(path), 'sha256': sha(path)} for label, path in [('cpu', cpu), ('t4', t4)]},
        'stage_comparison': str(stages), 'stage_comparison_sha256': sha(stages)}
    receipt = {'attempt_id': 'sweep-a5', 'independent_paired_replay': replay}
    text = '\n'.join(report['replay_lines']([receipt]))
    assert '666 clip đạt' in text and 'khớp chính xác' in text and 'host T4' in text
    write_json(t4, {'status': 'changed'})
    with pytest.raises(ValueError, match='paired replay evidence changed'):
        report['replay_lines']([receipt])


def test_report_no_selection_and_verified_final_tables():
    report = runpy.run_path(str(REPORT))
    validation = {"selection": {"selected": []}, "metrics": []}
    assert "kết thúc tại CP3" in "\n".join(report["validation_lines"](validation))
    assert "chưa chấm" in "\n".join(report["heldout_lines"](validation, None))
    comparison = {"method": "config_1", "metric": "mel_ssim", "status": "complete",
                  "n_sources": 128, "baseline_mean": .6, "candidate_mean": .64,
                  "mean_delta": .04, "ci95": [.03, .05], "p_unadjusted": .001,
                  "p_holm": .006, "practical_threshold": .02, "noise_threshold": 0,
                  "supported_under_preregistered_rule": True}
    conclusion = {"method": "config_1", "supported_metrics": ["mel_ssim"],
                  "improved_point_estimates": ["mel_ssim"], "worsened_point_estimates": ["pq"],
                  "practical_harms": [], "worth_continuing_under_rule": True}
    lines = report["heldout_lines"](validation, {"n_sources": 128, "comparisons": [comparison],
                                               "conclusions": [conclusion]})
    text = "\n".join(lines)
    assert "p Holm" in text and "[0.03, 0.05]" in text
    assert "point estimate xấu đi gồm pq" in text
    assert "10000 bootstrap" in text


def test_report_rejects_final_artifact_change(tmp_path):
    report = runpy.run_path(str(REPORT))
    selected = [{"run_id": "config_1"}]
    validation_path = tmp_path / "b2/analysis/summary.json"
    write_json(validation_path, {"selection": {"selected": selected}})
    lock_path = tmp_path / "b2/cp3-lock.json"
    write_json(lock_path, {"status": "verified_selected", "selected": selected,
                          "analysis_sha256": sha(validation_path),
                          "analysis_files": {"summary.json": sha(validation_path)}})
    summary_path = tmp_path / "b3/analysis/summary.json"
    write_json(summary_path, {"fixture": "verified final statistics"})
    verification = {"status": "verified", "identity": {"cp3_lock_sha256": sha(lock_path)},
                    "summary_sha256": sha(summary_path), "analysis_files": {"summary.json": sha(summary_path)}}
    write_json(tmp_path / "b3/analysis-verification.json", verification)
    assert report["verified_analyses"](tmp_path)[1] == read_json(summary_path)
    write_json(summary_path, {"fixture": "changed"})
    with pytest.raises(ValueError, match="verified final results"):
        report["verified_analyses"](tmp_path)
