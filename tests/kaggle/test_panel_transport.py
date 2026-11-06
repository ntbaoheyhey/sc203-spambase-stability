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
    # Kaggle's SDK omits the zero-valued QUEUED enum when serializing to a dict.
    statuses = Enum("KernelWorkerStatus", {"QUEUED": 0})
    response = SimpleNamespace(status=statuses.QUEUED, to_dict=lambda: {})
    api = SimpleNamespace(kernels_status=lambda kernel: response)
    monkeypatch.setitem(sys.modules, "kaggle", SimpleNamespace(api=api))
    path = Path("outputs/v5_panel_20261106T025157Z/b2/active-run.json")
    write_json(path, {"kernel": "aajayagh/sc203-v5-fixture", "attempt_id": "fixture",
                      "status": "submission_pending"})
    script["main"](wait=False)
    assert read_json(path)["status"] == "QUEUED"
    assert not (path.parent / "budget-ledger.json").exists()
