"""C1 joins real C3/C4 table formats using synthetic measurements and retry timings."""
import ast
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


def synthetic_study(tmp_path, render_gpus=2, pr5_gpus=2):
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
    return times, run, stage


@pytest.fixture
def releases(tmp_path, request):
    times, _, _ = synthetic_study(tmp_path, *getattr(request, "param", (2, 2)))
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


@pytest.fixture
def separate_chain(tmp_path):
    _, run, template = synthetic_study(tmp_path)
    raw = c1.frozen("docs/v35/sonic_val/pipeline.json")
    protocol = json.loads(raw)
    pipeline_sha = hashlib.sha256(raw).hexdigest()
    roster = json.loads((ROOT / c4.ROSTER_PATH).read_bytes())
    rows = {r["row_id"]: r for r in roster["rows"]}
    native = json.loads((ROOT / c4.NATIVE_PATH).read_bytes())
    original = {r["row_id"]: r["x"]["sha256"] for r in native["rows"]}
    template.update(role="separator_selection", design_commit=c4.VAL_DESIGN, roster_sha256=c4.SELECTOR_SHA,
                    pipeline_sha256=pipeline_sha, dataset_revision=native["revision"], stage_ref=native["ref"],
                    stage_sha256=c4.NATIVE_SHA, native_frames=1323000, scoring_support=[0,1320960],
                    sample_rate=44100, n_requested=168, n_ready=168, n_new=168, n_reused=0,
                    new_audio_seconds=5040)
    # Same pinned image read by C4 from the C2 job's commit.
    image_line, = [line for line in c1.frozen("scripts/lanes/c2/job_c2.py").decode().splitlines()
                   if line.startswith("IMAGE = ")]
    template["hardware"]["image"] = ast.literal_eval(image_line.partition("=")[2].strip())
    template["hardware"].update(chunk_starts=[0, 880640], valid_samples=[1320960, 442360])
    paths = {}
    for label, ref, gpus in (("quality", "fixture/pr5", 1), ("timing", "fixture/timed-pr5", 2)):
        stage = deepcopy(template)
        stage["ref"] = ref
        stage["hardware"]["allocated_devices"] = ["Tesla T4"] * gpus
        stage["hardware"]["matches_registered_hardware"] = gpus == 2
        stage.pop("file_sha256")
        for row in stage["rows"]:
            key = row["row_id"]
            row.update(timing_ref=ref, types=rows[key]["types"], prompt=rows[key]["prompt"],
                       x=dict(ref=ref, version=1, path=f"selector_pr5/items/{key}/X.flac", sha256=original[key]))
            row["latent"].update(ref=ref, sha256=hashlib.sha256((ref + key).encode()).hexdigest())
        paths[label] = tmp_path / (label + "-pr5.json")
        paths[label].write_text(json.dumps(stage))
    upstream = c4.load_pr5(paths["timing"])
    run_ref = "fixture/timed-render"
    weights = protocol["separator_set"]["weight_sha256"]
    run["manifest"].update(role="VAL_SELECTOR", selection_release="C1-170", design_commit=c4.VAL_DESIGN,
                           pipeline_sha256=pipeline_sha, roster_sha256=c4.SELECTOR_SHA, native_frames=1323000,
                           scoring_support=[0,1320960], sample_rate=44100, w=.5, weights=weights,
                           freeze=protocol["primary_method"]["freeze"], checkpoint_sha256=c4.CHECKPOINT)
    run["manifest"]["input_manifest"].update(ref=upstream["ref"], sha256=upstream["file_sha256"])
    timed_rows = {r["row_id"]: r for r in upstream["rows"]}
    for row, timing in zip(run["manifest"]["rows"], run["rows"]):
        key, model = row["row_id"], row["separator"]
        row.update(w=.5, weight_sha256=weights[model], measurement_ref=run_ref, types=rows[key]["types"],
                   prompt=rows[key]["prompt"], x_sha256=original[key], latent_sha256=timed_rows[key]["latent"]["sha256"])
        timing["measurement_ref"] = run_ref
    folder = tmp_path / "timed-c2-job"
    out = folder / "collected/selector"
    out.mkdir(parents=True)
    (folder / "manifest.json").write_text(json.dumps(dict(kernel_ref=run_ref, version=1, code_commit=c4.VAL_ROSTER_PIN)))
    (out / "manifest.json").write_text(json.dumps(run["manifest"]))
    (out / "result.json").write_text(json.dumps(dict(split="VAL_SELECTOR", arms=run["summary"])))
    write_csv(out / "timing.csv", list(run["rows"][0]), run["rows"])
    quality = c4.load_pr5(paths["quality"])
    quality_locator = dict(ref=quality["ref"], version=1, path="selector_pr5/manifest.json", sha256=quality["file_sha256"])
    quality_run = dict(key=("fixture/retry", 1), manifest=dict(input_manifest=quality_locator),
                       manifest_sha256="c"*64, job_folder="quality-run")
    report, _ = c4.tables(c4.selector_ids(), [c4.load_c2(folder)], [upstream],
                          quality_runs=[quality_run], quality_stages=[quality])
    published = tmp_path / "selector_timing.csv"
    write_csv(published, list(report[0]), report)
    options = dict(quality_pr5=paths["quality"], timing_pr5=[paths["timing"]], timing_jobs=[folder])
    return tmp_path, published, options


def test_separate_chain_preserves_quality_and_timing_provenance(separate_chain):
    scores, timing, options = separate_chain
    with pytest.raises(ValueError, match="different render"):
        c1.decision(scores, timing)
    result = c1.decision(scores, timing, **options)
    assert (result["status"], result["timing_chain"], result["input_separator"]) == ("READY", "separate", "scnet_small")
    assert result["quality_evidence"] == {"c2": "fixture/retry@1", "pr5": "fixture/pr5@1"}
    assert result["timing_evidence"]["c2"] == ["fixture/timed-render@1"]
    assert result["timing_evidence"]["pr5"] == ["fixture/timed-pr5@1"]


@pytest.mark.parametrize("source,field", [("pr5", "x"), ("c2", "latent_sha256")])
def test_separate_chain_refuses_wrong_conditioning(separate_chain, source, field):
    scores, timing, options = separate_chain
    path = (options["timing_pr5"][0] if source == "pr5" else
            options["timing_jobs"][0] / "collected/selector/manifest.json")
    content = json.loads(path.read_bytes())
    if source == "pr5":
        content["rows"][0][field]["sha256"] = "f"*64
    else:
        content["rows"][0][field] = "f"*64
    path.write_text(json.dumps(content))
    with pytest.raises(ValueError, match="different original X|different conditioning row"):
        c1.decision(scores, timing, **options)


def test_separate_chain_refuses_time_unrelated_to_workers(separate_chain):
    scores, timing, options = separate_chain
    rows = list(c1.indexed_csv(timing, "separator").values())
    for row in rows:
        row.update(full_staged_s=5040, full_staged_s_per_audio_s=1.)
    write_csv(timing, list(rows[0]), rows)
    with pytest.raises(ValueError, match="differs from the measured chain"):
        c1.decision(scores, timing, **options)


def test_replication_requires_the_same_runtime_as_quality(separate_chain):
    scores, timing, options = separate_chain
    path = options["quality_pr5"]
    manifest = json.loads(path.read_bytes())
    manifest["hardware"]["cuda_version"] = "other"
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="configurations differ in cuda_version"):
        c1.decision(scores, timing, **options)


def test_c4_quality_metadata_must_identify_the_scored_render(separate_chain):
    scores, timing, options = separate_chain
    rows = list(c1.indexed_csv(timing, "separator").values())
    chain = json.loads(rows[0]["quality_chain"])
    chain["c2"][0]["input_manifest"]["sha256"] = "a"*64
    rows[0]["quality_chain"] = json.dumps(chain)
    write_csv(timing, list(rows[0]), rows)
    with pytest.raises(ValueError, match="quality chain differs"):
        c1.decision(scores, timing, **options)


def test_explicit_pr5_hardware_exception_keeps_selection_open(releases):
    _, times = releases
    for row in times:
        assert row["full_staged_s"] > 0
        row["shared_pr5_matches_registered_hardware"] = False
    result = join(releases)
    assert (result["status"], result["configuration_id"]) == ("PENDING_TIMING", None)
