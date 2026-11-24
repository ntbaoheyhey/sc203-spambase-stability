"""C1-186 delivery counts from immutable C1-171 packages and waveform locators."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/lanes/c2"))
import primary_coverage as coverage
import record_run_v34


def test_original_shards_and_prepared_e001(tmp_path):
    source = ROOT / "outputs/lanes/c2/jobs/c2-v35-val-hc1-e001-r1/run.py"
    shutil.copyfile(source, tmp_path / "run.py")
    report = coverage.primary_coverage([tmp_path], by_shard=True)
    full = report["focus_or_vocal"]
    assert full["execution"]["registered"] == {"rows": 1580, "tracks": 279}
    assert full["analysis"]["registered"] == {"rows": 1562, "tracks": 275}
    assert report["vocal"]["analysis"]["registered"] == {"rows": 1477, "tracks": 211}
    removed = {k: len(v["excluded_row_ids"]) for k, v in report["shards"].items() if v["excluded_row_ids"]}
    assert removed == {"e007": 2, "e008": 7, "e009": 7, "e010": 2}
    e001 = report["shards"]["e001"]
    assert e001["execution"] == e001["analysis"]
    assert e001["analysis"]["in_packages"] == e001["analysis"]["registered"] == {"rows": 141, "tracks": 24}
    assert e001["analysis"]["ready"] == {"rows": 0, "tracks": 0}
    assert report["excluded_input_recordings"] == {}
    with pytest.raises(ValueError, match="C1-171"):
        coverage.primary_coverage([ROOT / "outputs/lanes/c2/jobs/c2-v35-selector-val24-r1"])


def test_e005_e008_keeps_excluded_inputs_and_verified_recording_reasons(tmp_path):
    source = ROOT / "outputs/lanes/c2/jobs/c2-v35-val-hc1-e005-e008-r1/run.py"
    shutil.copyfile(source, tmp_path / "run.py")
    report = coverage.primary_coverage([tmp_path, tmp_path])
    grids = report["focus_or_vocal"]
    assert grids["execution"]["in_packages"] == {"rows": 504, "tracks": 96}
    assert grids["analysis"]["in_packages"] == {"rows": 495, "tracks": 94}
    assert grids["execution"]["ready"]["rows"] == grids["analysis"]["ready"]["rows"] == 0
    excluded = report["excluded_input_recordings"]
    assert set(excluded) == {"1808180", "1879672"}
    assert excluded["1808180"] == {
        "row_ids": ["1808180_deg2", "1808180_deg4"],
        "verified_train_links": [{"train_id": "1534935", "reason": "EXACT_ACTIVE_STEREO_PCM"}],
    }
    assert excluded["1879672"]["row_ids"] == [f"1879672_deg{i}" for i in range(1, 8)]
    assert {(r["train_id"], r["reason"]) for r in excluded["1879672"]["verified_train_links"]} == {
        ("1907216", "EXACT_ACTIVE_STEREO_PCM"), ("2035796", "ALIGNED_ACTIVE_V14"),
    }


def test_collection_and_retries_count_original_keys_once(tmp_path, monkeypatch):
    execution, eligible = coverage.primary_populations()
    observed = {min(eligible), min(execution.keys() - eligible)}
    rows = [dict(row_id=rid, source_id=r["source_id"]) for rid, r in execution.items()]
    upstream = dict(ref="fixture/pr5", version=1, path="input.json", sha256="a"*64)
    system = dict(checkpoint_sha256=coverage.CHECKPOINT, freeze=coverage.C2_ROUND2_FREEZE, w=0.5)
    spec = dict(split="VAL_PRIMARY", selection_release="C1-171", roster_sha256=coverage.EVAL_SHA,
                arm_names={"htdemucs": coverage.ARM}, system=system, input_manifest=upstream,
                rows=rows, unavailable=[])
    jobs = tmp_path / "outputs/lanes/c2/jobs"
    for attempt in (1, 2):
        folder = jobs / f"c2-test-{attempt}"
        out = folder / "collected/hc1_val"
        out.mkdir(parents=True)
        (folder/"run.py").write_text("SPEC=json.loads(" + repr(json.dumps(spec)) + ")\n")
        outputs = []
        for row in rows:
            key = row["row_id"]
            ready = key in observed or attempt == 2
            locator = dict(ref="fixture/first" if key in observed else "fixture/second",
                           version=1, path=f"items/{key}.wav", sha256="b"*64)
            outputs.append(dict(**row, arm=coverage.ARM, w=0.5, status="READY" if ready else "PENDING",
                                reused=attempt == 2 and key in observed, audio=locator if ready else None))
        manifest = dict(role="VAL_PRIMARY", roster_sha256=coverage.EVAL_SHA, selection_release="C1-171",
                        input_manifest=upstream, rows=outputs, **system)
        (out/"manifest.json").write_text(json.dumps(manifest))
    first, second = jobs/"c2-test-1", jobs/"c2-test-2"
    original = (second/"collected/hc1_val/manifest.json").read_bytes()
    both = coverage.primary_coverage([first, second, second])
    assert both["focus_or_vocal"]["execution"]["ready"] == {"rows": 1580, "tracks": 279}
    assert both["focus_or_vocal"]["analysis"]["ready"] == {"rows": 1562, "tracks": 275}
    assert both["vocal"]["analysis"]["ready"] == {"rows": 1477, "tracks": 211}
    assert (second/"collected/hc1_val/manifest.json").read_bytes() == original

    (tmp_path/".qa/c2").mkdir(parents=True)
    runs = jobs.parent/"RUNS.csv"
    header = (ROOT/"outputs/lanes/c2/RUNS.csv").read_bytes().splitlines()[0]
    runs.write_bytes(header+b"\n")
    (first/"kernel-metadata.json").write_text(json.dumps({"enable_gpu": True}))
    (first/"collected/hc1_val/result.json").write_text(json.dumps(dict(status="PARTIAL_RENDER", n_ready=2, n_sources=2)))
    job = dict(authority_path="docs/lanes/c2/REQUEST_C2_v34.md", result_path="hc1_val/result.json",
               primary_request="C1-171", data_scope="VAL_PRIMARY", status="COMPLETE", purpose="fixture",
               kernel_ref="fixture/first", code_commit="fixture", claim_id="H-C1")
    monkeypatch.setattr(record_run_v34, "subprocess", SimpleNamespace(
        check_output=lambda *args, **kwargs: "fixture", CalledProcessError=subprocess.CalledProcessError))
    record_run_v34.record_run(tmp_path, first, job)
    with runs.open(newline="") as stream:
        metrics = json.loads(next(csv.DictReader(stream))["main_metrics"])
    report = metrics["held_out_coverage"]
    assert report["analysis_roster"]["sha256"] == coverage.ANALYSIS_SHA
    assert report["execution_roster"]["sha256"] == coverage.EVAL_SHA
    assert report["focus_or_vocal"]["execution"]["ready"]["rows"] == 2
    assert report["focus_or_vocal"]["analysis"]["ready"]["rows"] == 1
