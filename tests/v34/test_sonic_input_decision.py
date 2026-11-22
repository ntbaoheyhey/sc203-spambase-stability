"""C1 joins real C3/C4 table formats using synthetic measurements and retry timings."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / folder) for folder in ("scripts/v34", "scripts/lanes/c4", "src/lanes/c3")]
import select_sonic_input as c1
import selector_timing_v35 as c4
from sonic_selector_scores_v35 import paired, timing_evidence, write_csv


@pytest.fixture
def releases(tmp_path, request):
    render_gpus, pr5_gpus = getattr(request, "param", (2, 2))
    raw = c1.frozen("docs/v35/sonic_val/pipeline.json")
    pipeline = json.loads(raw)
    registration = pipeline["selection"]
    ids = c4.selector_ids()
    models = registration["tie_order"]
    arms = registration["input_separator_arm_ids"]
    measured = []
    stage_ref, first_ref, retry_ref = "fixture/pr5", "fixture/render", "fixture/retry"
    locator = dict(ref=stage_ref, version=1, path="selector_pr5/manifest.json", sha256="c"*64)
    settings = dict(device="cuda:0", dtype="float32", batch_size=1, tf32=True, tf32_cudnn=True, amp=False)
    run = dict(key=(first_ref, 1), image="fixture", summary={}, rows=[],
               manifest=dict(input_manifest=locator, rows=[]))
    hw = dict(image="fixture", active_gpu="Tesla T4", allocated_devices=["Tesla T4"]*pr5_gpus,
              torch_version="2.5.1", cuda_version="12.4", active_device="cuda:0", batch_rows=1,
              precision="FP32", tf32=True, amp=False, warm_up_rows=0)
    stage = dict(ref=stage_ref, version=1, file_sha256=locator["sha256"], hardware=hw,
                 pr5_worker_wall_s=900, setup_s=20, model_load_s=8, rows=[])
    for key, sid in ids.items():
        latent = dict(ref=stage_ref, version=1, path=f"selector_pr5/items/{key}/latents.npz")
        stage["rows"].append(dict(row_id=key, source_id=sid, status="READY", timing_ref=stage_ref,
                                  latent=latent, input_io_s=1, pr5_inference_s=2, output_io_s=1, row_wall_s=4))
    for j, m in enumerate(models):
        run["summary"][m] = dict(settings=settings, gpu="Tesla T4", allocated_gpus=render_gpus, used_gpus=1,
                                 torch="2.5.1", cuda="12.4", warmup_calls=0, decoder_load_s=1,
                                 separator_load_s=2, post_pr5_wall_s=(2000, 1800, 1600)[j],
                                 weight_sha256=pipeline["separator_set"]["weight_sha256"][m])
        for key, sid in ids.items():
            row = dict(row_id=key, source_id=sid, arm=arms[m], separator=m, reason="", status="READY",
                       measurement_ref=first_ref, measurement_version=1)
            digest = hashlib.sha256((key+arms[m]).encode()).hexdigest()
            run["manifest"]["rows"].append(dict(row, reused=False, audio={"sha256": digest}))
            run["rows"].append(dict(row, frames=1323000, sample_rate=44100, read_s=1, separator_s=2,
                                    decoder_s=3, inference_s=5, write_readback_s=1, row_wall_s=7))
            measured.append(dict(row_id=key, source_id=sid, model=m, arm=arms[m],
                                 pq=(7., 6.955, 6.90)[j], visqol=3., mel_ssim=.65))
    retry = deepcopy(run)
    retry["key"] = (retry_ref, 1)
    for row in retry["manifest"]["rows"]:
        row["reused"] = True
    for arm in retry["summary"].values():
        arm["post_pr5_wall_s"] = 15
    times, _ = c4.tables(ids, [run, retry], [stage])
    spec = dict(models=arms, render_ref=retry_ref, pr5=stage_ref)
    last_times, seconds = timing_evidence({"arms": retry["summary"]}, spec, measured, [])
    estimates, info = paired(measured, models, seconds, draws=11)
    assert info["fastest_supported_configuration"] is None
    summary = dict(info, status="COMPLETE", pipeline_sha256=hashlib.sha256(raw).hexdigest(),
                   roster_sha256=registration["roster"]["sha256"], render_ref=retry_ref,
                   expected_measurements=1512, completed_measurements=1512,
                   hardware_timing_protocol=registration["timing"]["protocol_id"])
    (tmp_path / "result.json").write_text(json.dumps(summary))
    write_csv(tmp_path / "paired.csv", list(estimates[0]), estimates)
    write_csv(tmp_path / "timing.csv", list(last_times[0]), last_times)
    return tmp_path, times


def join(releases):
    directory, times = releases
    path = directory / "selector_timing.csv"
    write_csv(path, list(times[0]), times)
    return c1.decision(directory, path)


def test_retries_use_all_attempts_after_quality_filtering(releases):
    result = join(releases)
    assert result["status"] == "READY"
    assert result["configuration_id"] == "IAD_PLABELS_VSTEM_SONIC_w0500__INPUT_SCNET_SMALL"
    assert result["seconds_per_audio_second"]["scnet_small"] == (1800+15+900-20)/5040
    assert result["quality_survivors"] == [["htdemucs", "scnet_small"]]*3
    assert result["timing_evidence"]["c2"] == ["fixture/render@1", "fixture/retry@1"]


def test_each_tolerance_uses_only_remaining_candidates():
    selection = json.loads(c1.frozen("docs/v35/sonic_val/pipeline.json"))["selection"]
    order = selection["tie_order"]
    values = [(7., 3., .60), (6.95, 3.019, .62), (6.96, 2.998, .99)]
    scores = {(model, metric): dict(n_tracks=24, n_rows=168, estimate=value)
              for model, means in zip(order, values)
              for metric, value in zip(("pq", "visqol", "mel_ssim"), means)}
    assert c1.quality_stages(scores, selection, order, 24, 168) == [
        order, ["htdemucs", "scnet_small"], ["scnet_small"]]


def test_ties_follow_registered_order_and_omitted_cost_remains_pending(releases):
    _, times = releases
    for row in times:
        row.update(full_staged_s=2500, full_staged_s_per_audio_s=2500/5040)
    times.reverse()
    assert join(releases)["input_separator"] == "htdemucs"
    times[-1]["full_staged_s"] = None
    result = join(releases)
    assert (result["status"], result["configuration_id"]) == ("PENDING_TIMING", None)


def test_rejects_timing_from_another_render(releases):
    releases[1][1]["c2_refs"] = "fixture/other@1"
    with pytest.raises(ValueError, match="different render"):
        join(releases)


def test_cannot_compare_different_retry_histories(releases):
    releases[1][1]["c2_refs"] = "fixture/retry@1"
    with pytest.raises(ValueError, match="different attempts"):
        join(releases)


def test_rejects_same_size_wrong_score_population(releases):
    path = releases[0] / "result.json"
    summary = json.loads(path.read_bytes())
    summary["paired_row_ids"][0] = "outside_selector_deg1"
    path.write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="registered rows"):
        join(releases)


def test_partial_scores_do_not_select_a_configuration(releases):
    path = releases[0] / "result.json"
    summary = json.loads(path.read_bytes())
    summary["status"] = "PARTIAL"
    path.write_text(json.dumps(summary))
    result = join(releases)
    assert (result["status"], result["configuration_id"]) == ("PENDING_SCORES", None)


@pytest.mark.parametrize("releases", [(2, 1), (1, 1)], indirect=True,
                         ids=["different-pr5-and-render-hardware", "one-t4-throughout"])
def test_single_t4_pr5_keeps_quality_survivors_and_leaves_timing_open(releases):
    _, times = releases
    result = join(releases)
    assert (result["paired_tracks"], result["paired_rows"]) == (24, 168)
    assert result["quality_survivors"][-1] == ["htdemucs", "scnet_small"]
    assert (result["status"], result["configuration_id"]) == ("PENDING_TIMING", None)
    assert result["missing_comparable_time"] == result["quality_survivors"][-1]
    if times[0]["protocol_hardware_and_batch"]:
        assert all(row["full_staged_s"] is None for row in times)
    else:
        assert all(row["full_staged_s"] > 0 for row in times)
