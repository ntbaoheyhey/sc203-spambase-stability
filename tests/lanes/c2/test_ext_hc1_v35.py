"""C1-163 row membership, FLOAT transport and interruption handling on synthetic inputs."""
import copy
import csv
import io
import json
from pathlib import Path
import sys

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/lanes/c2"), str(ROOT / "src/lanes/c2")]
import package_ext_hc1 as package
import record_run_v34
from iad import ext_render as run


def test_ext_worker_error_uses_original_gpu_preflight(tmp_path, monkeypatch):
    folder = tmp_path/'outputs/lanes/c2/jobs/c2-ext-test'
    hardware = folder/'collected/iad-train'
    hardware.mkdir(parents=True)
    result = dict(status='ERROR', stage='runtime', wall_s=9.8)
    (folder/'collected/hc1').mkdir()
    (folder/'collected/hc1/result.json').write_text(json.dumps(result))
    assert record_run_v34.ext_allocation_failure(folder, result) is None
    (hardware/'gpu_preflight.json').write_text(json.dumps({'pass': False, 'device_count': 0}))
    (hardware/'result.json').write_text(json.dumps(dict(status='ERROR_GPU_ALLOCATION',
                                                       stage='GPU_PREFLIGHT', wall_s=0.009)))
    failure = record_run_v34.ext_allocation_failure(folder, result)
    assert failure['cuda_devices'] == failure['n_ready'] == failure['render_gpu_hours'] == 0
    assert failure['allocation_check_s'] == 0.009 and failure['worker_wall_s'] == 9.8
    assert record_run_v34.ext_allocation_failure(folder, dict(result, stage='export')) is None
    manifest = dict(authority_path='docs/lanes/c2/REQUEST_C2_v34.md', data_scope='EXT',
                    result_path='hc1/result.json', claim_id='H-C1', code_commit='a'*40,
                    kernel_ref='owner/sc203-c2-ext-test', purpose='EXT test', status='ERROR',
                    ext_preflight=failure, gpu_hours=0, gpu_hours_basis='No H-C1 inference')
    (folder/'kernel-metadata.json').write_text(json.dumps(dict(enable_gpu=True)))
    (tmp_path/'.qa/c2').mkdir(parents=True)
    target=tmp_path/'outputs/lanes/c2/RUNS.csv'
    target.write_text((ROOT/'outputs/lanes/c2/RUNS.csv').read_text().splitlines()[0]+'\n')
    monkeypatch.setattr(record_run_v34.subprocess, 'check_output', lambda *a, **kw: '')
    for _ in range(2):
        record_run_v34.record_run(tmp_path, folder, manifest)
    with target.open() as stream:
        row, = csv.DictReader(stream)
    assert (row['status'], row['n_sources'], row['gpu_hours']) == ('ERROR_GPU_ALLOCATION','0','0')


@pytest.mark.parametrize("shard_number", range(1, 9))
def test_registered_shard_and_partial_rows(shard_number):
    table = package.at(package.DESIGN_PIN, "docs/v34/EXT_FOCUS_RECIPES.csv")
    start = (shard_number-1) * 20
    recipes = sorted(csv.DictReader(io.StringIO(table.decode())), key=lambda r: r["row_id"])[start:start+20]
    ref = package.pin("a/b", 1, "inputs/X.flac")
    entries = [dict({k: r[k] for k in ("source_id","row_id","effect","prompt")},
                    status="READY", reason="", x=ref, s=ref, latent=ref) for r in recipes]
    spec = {"design_commit": package.DESIGN_PIN, "shard_id": f"s{shard_number:03d}", "status": "FINAL", "rows": entries}
    def parse(value):
        return package.parse_shard(json.dumps(value).encode(), package.DESIGN_PIN, table, ref)
    assert len(parse(spec)["rows"]) == 20
    partial = dict(spec, status="PARTIAL", rows=copy.deepcopy(entries[:2]))
    partial["rows"][1].update(status="PENDING", reason="PR5 pending", latent=None)
    result = parse(partial)
    assert len(result["rows"]) == 1 and result["unavailable"][0]["reason"] == "PR5 pending"
    for change in [dict(reason=None), dict(prompt="other"), dict(source_id="other"), dict(effect="other"),
                   dict(row_id=entries[1]["row_id"]), dict(latent=dict(ref,version=2)),
                   dict(x=dict(ref,path="../other")), dict(status="PENDING", reason="later")]:
        bad = copy.deepcopy(spec)
        bad["rows"][0].update(change)
        with pytest.raises(ValueError):
            parse(bad)
    with pytest.raises(ValueError):
        parse(dict(spec,rows=entries[:-1]))


def test_resume_and_float_reference(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "FRAMES", 64)
    monkeypatch.setattr(run, "SUPPORT", [0,48])
    monkeypatch.setattr(run, "SHAPE", [2,2,4])
    inp = tmp_path / "input"
    inp.mkdir()
    x = np.linspace(-0.5, 0.5, 128, dtype=np.float32).reshape(64,2)
    for name, wave in (("X",x), ("S_FLOAT",x), ("old_HC1",x/2)):
        sf.write(inp / (name + ".wav"), wave, run.RATE, subtype="FLOAT")
    np.savez(inp / "latents.npz", z_hat=np.ones((2,2,4), dtype=np.float32))
    def pin(name):
        return dict(path=name, sha256=run.file_hash(inp / name))
    row = dict(row_id="dev1", source_id="s1", split="DEV_FIT", effect="dark", prompt="restore",
               x=pin("X.wav"), z_hat=pin("latents.npz"), s_float=pin("S_FLOAT.wav"),
               hc1_reference=pin("old_HC1.wav"))
    spec = dict(rows=[row], split="DEV_FIT", system={"w":0.5}, design_commit="dev", recipe_sha256="fixture")
    calls = []
    def decode(wave, z, effect, off):
        assert np.array_equal(wave,x) and z.shape == (2,2,4) and effect == "dark" and off
        calls.append(1)
        return {0.: (wave, {}), 0.5: (wave/2, {})}
    first = tmp_path / "first"
    restored = tmp_path / "second"
    one, errors = run.render_rows(spec, inp, first, decode, reference_root=inp)
    assert not errors and not one[0]["reused"] and one[0]["off_vs_s_float"]["max_abs"] == 0
    two, errors = run.render_rows(spec, inp, restored, decode, previous=first, reference_root=inp)
    assert not errors and two[0]["reused"] and len(calls) == 1 and one[0]["sha256"] == two[0]["sha256"]
    (restored / two[0]["path"]).write_bytes(b"incomplete")
    three, errors = run.render_rows(spec, inp, restored, decode, reference_root=inp)
    assert not errors and not three[0]["reused"] and len(calls) == 2 and three[0]["prior_output_rejected"]
    row["x"]["sha256"] = "f"*64
    complete, errors = run.render_rows(spec, inp, restored, decode, reference_root=inp)
    assert not complete and errors[0]["row_id"] == "dev1" and len(calls) == 2


def test_development_fixture_uses_frozen_waveforms():
    _, frozen = package.bundle_files(package.JOBS / package.RENDER_JOB)
    result = package.fixture_plan(frozen)
    assert {r["effect"] for r in result["rows"]} == set(package.EFFECTS)
    assert result["split"] == "DEV_FIT" and all(r["hc1_reference"]["ref"] == frozen["kernel_ref"] for r in result["rows"])


def test_external_path_reads_only_x_and_predicted_latent(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "FRAMES", 32)
    monkeypatch.setattr(run, "SHAPE", [2,2,4])
    mixture = np.linspace(-0.5, 0.5, 64, dtype=np.float32).reshape(32,2)
    sf.write(tmp_path / "X.flac", mixture, run.RATE, subtype="PCM_16")
    np.savez(tmp_path / "latents.npz", z_hat=np.ones((2,2,4), np.float32))
    root = {"c3/s001": tmp_path}
    loc = lambda path: dict(ref="c3/s001", version=1, path=path)
    row = dict(row_id="ext_dark", source_id="ext", split="EXT", effect="dark", prompt="restore",
               x=loc("X.flac"), z_hat=loc("latents.npz"))
    spec = dict(rows=[row], split="EXT", system={"w":0.5}, design_commit="design", recipe_sha256="recipes")
    def decode(x, predicted, effect, off):
        assert not off and effect == "dark" and predicted.shape == (2,2,4)
        return {0.5:(x, {})}
    rows, errors = run.render_rows(spec, root, tmp_path / "out", decode)
    assert not errors and len(rows) == 1 and rows[0]["x_sha256"] == run.file_hash(tmp_path/"X.flac")
    assert "off_vs_s_float" not in rows[0] and rows[0]["arm"] == package.ARM
    # A late digest in the same C3 locator should preserve a valid earlier waveform.
    row["x"]["sha256"] = rows[0]["x_sha256"]
    again, errors = run.render_rows(spec, root, tmp_path / "out", decode)
    assert not errors and again[0]["reused"]
    # C3 copies completed artifacts into a later partial/final release under a fresh ref.
    root["c3/s001-r2"] = tmp_path
    for item in (row["x"], row["z_hat"]):
        item["ref"] = "c3/s001-r2"
    def never_decode(*args):
        raise AssertionError("Recomputed unchanged C3 assets on resume")
    moved, errors = run.render_rows(spec, root, tmp_path / "restored", never_decode, previous=tmp_path / "out")
    assert not errors and moved[0]["reused"] and moved[0]["sha256"] == rows[0]["sha256"]


def test_external_resume_keeps_producing_locator_through_two_handoffs(tmp_path):
    from ext_resume_locator import retained_locators
    previous=tmp_path/"hc1"
    folder=previous/"items"/"key"; folder.mkdir(parents=True)
    wave=folder/"H-C1.wav"; wave.write_bytes(b"frozen waveform")
    sha=run.file_hash(wave)
    original=dict(ref="c2/original",version=1,path="hc1/items/key/H-C1.wav",sha256=sha)
    output=dict(row_id="key",source_id="song",arm=package.ARM,status="READY",audio=dict(original,ref="c2/latest"))
    current=dict(design_commit=package.DESIGN_PIN,shard_id="s001",rows=[output])
    record=dict(row_id="key",arm=package.ARM,path="items/key/H-C1.wav",input_identity="binding",sha256=sha)
    (folder/"row.json").write_text(json.dumps(record))
    details={"details":[dict(record,reused=True)]}
    spec=dict(resume_ref="c2/previous",input_versions={"c2/previous":1})
    # An interrupted first producer can lack an overall manifest.
    retained_locators(spec,current,details,previous)
    assert output["audio"]==dict(original,ref="c2/previous")
    # A subsequent handoff preserves the established original locator, even after repackaging.
    (previous/"manifest.json").write_text(json.dumps(dict(current,rows=[dict(output,audio=original)])))
    retained_locators(spec,current,details,previous)
    assert output["audio"]==original and details["details"][0]["origin_audio"]==original


def test_ext_release_export_does_not_invalidate_frozen_render_identity(tmp_path,monkeypatch):
    from unittest.mock import patch
    job="c2-v35-ext-hc1-s001-r1"
    _, old=package.bundle_files(package.JOBS/job)
    row=old["rows"][0]
    sample={k:row[k] for k in ("row_id","source_id","effect","prompt")}
    sample.update(status="READY",reason="",x=row["x"],latent=row["z_hat"],
                  s=dict(row["x"],path=row["x"]["path"].replace("X.flac","S.wav")))
    release=tmp_path/"s001.json"
    release.write_text(json.dumps(dict(design_commit=package.DESIGN_PIN,shard_id="s001",status="PARTIAL",rows=[sample])))
    loc=old["input_manifest"]
    monkeypatch.setattr(sys,"argv",["package_ext_hc1.py","--shard-manifest",str(release),"--design-commit",
        package.DESIGN_PIN,"--input-ref",loc["ref"],"--input-version",str(loc["version"]),
        "--input-path",loc["path"],"--account","doanemily","--job-id","c2-test-only","--resume-job",job])
    with patch.object(package,"package_job") as sink:
        package.main()
    spec=sink.call_args.args[1]
    assert spec["system"]==old["system"]
    assert spec["resume_ref"]==old["kernel_ref"] and sink.call_args.args[4]=="main_ext_resume"
