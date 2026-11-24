from enum import Enum
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

from sonic_refine.common import read_json, write_json


def test_collector_handles_queued_status_omitted_from_serialized_response(tmp_path, monkeypatch):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/collect_panel.py"))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("KAGGLE_API_TOKEN", "fixture")
    token = tmp_path / ".config/sc203/kaggle-token"
    token.parent.mkdir(parents=True)
    token.write_text("fixture")
    token.chmod(0o600)
    write_json(token.parent / "kaggle-profiles.json", {"accounts": {"aajayagh": {"token_file": "kaggle-token"}}})
    # Kaggle's SDK omits the zero-valued QUEUED enum when serializing to a dict.
    statuses = Enum("KernelWorkerStatus", {"QUEUED": 0})
    response = SimpleNamespace(status=statuses.QUEUED, to_dict=lambda: {})
    api = SimpleNamespace(kernels_status=lambda kernel: response, authenticate=lambda: None,
                          CONFIG_NAME_USER="username", config_values={"username": "aajayagh"})
    monkeypatch.setitem(sys.modules, "kaggle", SimpleNamespace(api=api))
    path = Path("outputs/v5_panel_20261106T025157Z/b2/active-run.json")
    write_json(path, {"kernel": "aajayagh/sc203-v5-fixture", "attempt_id": "fixture",
                      "status": "submission_pending"})
    script["main"](wait=False)
    assert read_json(path)["status"] == "QUEUED"
    assert not (path.parent / "budget-ledger.json").exists()


def test_account_identity_and_sources_fail_closed():
    import pytest
    from sonic_panel.kaggle_accounts import require_identity, sources_for

    api = SimpleNamespace(CONFIG_NAME_USER="username", config_values={"username": "aajayagh"})
    with pytest.raises(ValueError, match="username"):
        require_identity(api, "lquangnhtt")
    with pytest.raises(ValueError, match="mapping"):
        sources_for("lquangnhtt")
    mapping = {"account": "lquangnhtt", "status": "verified_private",
               "dataset_sources": ["lquangnhtt/models", "lquangnhtt/audio", "lquangnhtt/offline"],
               "kernel_sources": []}
    with pytest.raises(ValueError, match="personal account"):
        sources_for("lquangnhtt", mapping, resume_kernel="aajayagh/previous")
    datasets, kernels = sources_for("lquangnhtt", mapping, resume_dataset="lquangnhtt/carry")
    assert len(datasets) == 4 and kernels == []
    assert mapping["dataset_sources"] == datasets[:3]


def test_profile_rejects_exposed_credentials(tmp_path, monkeypatch):
    import pytest
    from sonic_panel.kaggle_accounts import authenticate

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    directory = tmp_path / ".config/sc203"
    write_json(directory / "kaggle-profiles.json", {"accounts": {"fixture": {"token_file": "token"}}})
    (directory / "token").write_text("not-a-real-token")
    (directory / "token").chmod(0o644)
    with pytest.raises(ValueError, match="owner"):
        authenticate("fixture")
