import pytest
from sonic_refine.common import sha, write_json
from sonic_refine.offline_assets import (
    REVISIONS,
    REPOSITORIES,
    REQUIRED,
    resolve_offline_assets,
)


def fixture_manifest(root):
    records = []
    for role, name in sorted(REQUIRED):
        flat = role + "__" + name.replace("/", "__")
        p = root / flat
        p.write_bytes((role + name).encode())
        records.append(
            {
                "role": role,
                "path": name,
                "file": flat,
                "bytes": p.stat().st_size,
                "sha256": sha(p),
            }
        )
    manifest = {
        "schema": "sc203-frozen-assets-1",
        "models": {
            role: {"repo": REPOSITORIES[role], "revision": rev}
            for role, rev in REVISIONS.items()
        },
        "files": records,
    }
    path = root / "SC203_ASSETS.json"
    write_json(path, manifest)
    return path, manifest


def test_offline_assets_verify_and_resolve_without_credentials(tmp_path, monkeypatch):
    monkeypatch.delenv("HF_TOKEN", raising=False)
    path, _ = fixture_manifest(tmp_path)
    result = resolve_offline_assets(path, tmp_path / "runtime")
    assert (tmp_path / "runtime").exists()
    from pathlib import Path

    assert Path(result["checkpoint"]).read_bytes() == b"sonicmastermodel.safetensors"
    assert (Path(result["vae"]) / "vae/config.json").is_file()
    assert resolve_offline_assets(path, tmp_path / "runtime") == result


def test_offline_assets_reject_mutated_weights(tmp_path):
    path, obj = fixture_manifest(tmp_path)
    (tmp_path / obj["files"][0]["file"]).write_bytes(b"changed")
    with pytest.raises(ValueError, match="hash mismatch"):
        resolve_offline_assets(path, tmp_path / "runtime")


@pytest.mark.parametrize("change", ["revision", "missing", "traversal"])
def test_offline_assets_reject_incomplete_or_wrong_inputs(tmp_path, change):
    path, obj = fixture_manifest(tmp_path)
    if change == "revision":
        obj["models"]["vae"]["revision"] = "wrong"
    elif change == "missing":
        obj["files"].pop()
    else:
        obj["files"][0]["path"] = "../escape"
    write_json(path, obj)
    with pytest.raises(ValueError):
        resolve_offline_assets(path, tmp_path / "runtime")
