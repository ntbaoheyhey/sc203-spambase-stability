import numpy as np
import pytest
import torch
from sonic_refine.data import select_manifest, catalog, RangeFile
from sonic_refine.refiner import Refiner, infer_chunks
from sonic_refine.common import write_json, write_jsonl, sha
from sonic_refine.train import validate_rows
from sonic_refine.common import source_digest
from sonic_refine.backend import baseline_settings
from sonic_refine.metrics import METRIC_CONFIG
from sonic_refine.final import create_lock, open_test


def test_identity_and_parameter_cap():
    torch.set_num_threads(2)
    m = Refiner()
    x = torch.randn(2, 2, 4099)
    y = torch.randn_like(x)
    p = torch.randn(2, 1024)
    assert torch.equal(m(x, y, p), y)
    assert sum(t.numel() for t in m.parameters()) < 2000000
    loss = (m(x, y, p) - x).square().mean()
    loss.backward()
    assert m.output.weight.grad.abs().sum() > 0


def test_correction_bound_and_tail():
    torch.manual_seed(2)
    m = Refiner(bound=0.1)
    torch.nn.init.normal_(m.output.weight)
    x = torch.randn(1, 2, 4433) * 0.1
    y = x * 0.7
    p = torch.zeros(1, 1024)
    z = m(x, y, p)
    assert (z - y).square().mean().sqrt() <= 0.10001 * x.square().mean().add(
        1e-8
    ).sqrt()
    identity = Refiner()
    out = infer_chunks(identity, x, y, p, chunk=1024)
    torch.testing.assert_close(out, y, atol=1e-7, rtol=1e-5)
    assert out.shape[-1] == 4433


def test_prompt_control_and_gradients():
    m = Refiner(conditioning=False)
    x = torch.randn(1, 2, 3000)
    p = torch.randn(1, 1024)
    torch.testing.assert_close(m(x, x, p), m(x, x, p + 2))


def test_sampling_preserves_official_roles_and_sources():
    rows = []
    for official in ["train", "val", "test"]:
        for i in range(20):
            for group in ["EQ", "Dynamics"]:
                rows.append(
                    {
                        "id": f"{official}{i}{group}",
                        "source_id": f"{official}{i}",
                        "official_split": official,
                        "shard": f"{official}{i // 5}",
                        "group": group,
                        "clip_end": 30,
                        "clip_start": 0,
                        "input_sr": 44100,
                        "gt_sr": 44100,
                        "specifics": ["comp" if group == "Dynamics" else "bright"],
                    }
                )
    result, plan = select_manifest(rows, {"train": 8, "validation": 4, "test": 4})
    assert len({r["source_id"] for r in result}) == 16
    assert (
        result
        == select_manifest(
            list(reversed(rows)), {"train": 8, "validation": 4, "test": 4}
        )[0]
    )
    for split in ["train", "validation", "test"]:
        validate_rows([r for r in result if r["split"] == split], {split})


def test_test_rows_rejected_before_training():
    with pytest.raises(ValueError):
        validate_rows([{"split": "test", "official_split": "test"}], {"train"})
    with pytest.raises(ValueError):
        validate_rows(
            [{"split": "validation", "official_split": "train"}], {"validation"}
        )


def test_catalog_detects_cross_split(tmp_path):
    for i, split in enumerate(["train", "test"]):
        r = {
            "id": str(i),
            "input_sr": 44100,
            "gt_sr": 44100,
            "meta": {
                "source_id": "same",
                "split": split,
                "prompt": "a",
                "degradations": ["EQ"],
                "degradations_specifics": ["bright"],
                "clip_start": 0,
                "clip_end": 30,
            },
        }
        write_jsonl(tmp_path / f"{i:05d}.json", [r])
    with pytest.raises(ValueError, match="cross official"):
        catalog(tmp_path)


def test_lock_and_consumption_cannot_switch_checkpoint(tmp_path):
    manifest = tmp_path / "manifest.jsonl"
    write_jsonl(manifest, [{"split": "test", "official_split": "test"}])
    a = tmp_path / "a.pt"
    a.write_bytes(b"a")
    b = tmp_path / "b.pt"
    b.write_bytes(b"b")
    checkpoints = {"refiner": str(a), "no_preservation": str(b)}
    summary = tmp_path / "summary.json"
    write_json(
        summary,
        {
            "split": "validation",
            "manifest_sha256": sha(manifest),
            "selected_scalar_blend": "blend_1",
            "checkpoint_sha256": {k: sha(v) for k, v in checkpoints.items()},
            "code_sha256": source_digest(),
            "metric_config": METRIC_CONFIG,
            "baseline_settings": baseline_settings(),
        },
    )
    lock = tmp_path / "lock.json"
    with pytest.raises(ValueError, match="complete nine-checkpoint"):
        create_lock(manifest, summary, dict(checkpoints, refiner_s1203=str(a)), lock)
    create_lock(manifest, summary, checkpoints, lock)
    open_test(lock, manifest, tmp_path / "campaign", checkpoints)
    open_test(lock, manifest, tmp_path / "campaign", checkpoints)
    a.write_bytes(b"new")
    with pytest.raises(ValueError, match="checkpoint"):
        open_test(lock, manifest, tmp_path / "campaign", checkpoints)
    a.write_bytes(b"a")
    assert create_lock(manifest, summary, checkpoints, lock) == create_lock(
        manifest, summary, checkpoints, lock
    )
    with pytest.raises(ValueError, match="settings"):
        open_test(
            lock,
            manifest,
            tmp_path / "campaign",
            checkpoints,
            baseline_settings(amp=False),
        )


def test_range_refuses_unbounded_transfer(monkeypatch):
    class Response:
        status = 206
        headers = {"Content-Range": "bytes 0-3/100"}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def read(self, *a):
            return b"PAR1"

    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: Response())
    f = RangeFile("https://example.test/data", {"used": 0, "limit": 8})
    with pytest.raises(RuntimeError, match="budget"):
        f.read(10)


def test_attribute_constraint_rejects_input_copy():
    from sonic_refine.metrics import retained_constraint, mel_ssim

    a = np.random.default_rng(1).normal(size=(2, 4410)).astype(np.float32)
    assert mel_ssim(a, a) == pytest.approx(1)
    records = [
        {
            "methods": {
                "input": {"attributes": {"comp": 1}},
                "baseline": {"attributes": {"comp": 0.5}},
                "copy": {"attributes": {"comp": 1}},
            }
        }
    ]
    ok, detail = retained_constraint(records, "copy")
    assert not ok
    assert detail["comp"]["retained"] == 0


def test_no_invented_ratio_when_baseline_worse():
    from sonic_refine.metrics import retained_constraint

    records = [
        {
            "methods": {
                "input": {"attributes": {"comp": 1}},
                "baseline": {"attributes": {"comp": 2}},
                "head": {"attributes": {"comp": 0}},
            }
        }
    ]
    ok, detail = retained_constraint(records, "head")
    assert not ok
    assert detail["comp"]["retained"] is None


def test_search_design_and_confirmation_are_fixed():
    from sonic_refine.campaign import make_trials, make_confirmation, CATEGORIES
    from sonic_refine.common import read_json, ROOT
    from collections import Counter

    cfg = read_json(ROOT / "configs/kaggle/refiner.json")
    trials = make_trials(cfg)
    assert len(trials) == 32 and trials == make_trials(cfg)
    assert len({str(t["params"]) for t in trials}) == 32
    for key, choices in CATEGORIES.items():
        counts = Counter(t["params"][key] for t in trials)
        assert (
            set(counts) == set(choices)
            and max(counts.values()) - min(counts.values()) <= 1
        )
    jobs = make_confirmation(cfg)
    assert len(jobs) == 9
    assert sorted({j["config"]["seed"] for j in jobs}) == [203, 1203, 2203]
    assert (
        next(j for j in jobs if j["name"] == "no_preservation")["config"][
            "identity_weight"
        ]
        == 0
    )


def test_vae_geometry_is_fixed_prefix_not_padded_target():
    import math

    x = torch.empty(1, 1, 30 * 44100, device="meta")
    for stride in [2, 4, 4, 8, 8]:
        x = torch.nn.Conv1d(
            1,
            1,
            2 * stride,
            stride=stride,
            padding=math.ceil(stride / 2),
            device="meta",
        )(x)
    assert x.shape[-1] == 645
    for stride in [8, 8, 4, 4, 2]:
        x = torch.nn.ConvTranspose1d(
            1,
            1,
            2 * stride,
            stride=stride,
            padding=math.ceil(stride / 2),
            device="meta",
        )(x)
    assert x.shape[-1] == 1320960
