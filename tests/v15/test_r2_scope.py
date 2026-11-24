"""The baseline exception must never open method selection on held-out sources."""
import ast
import importlib.util
from pathlib import Path
import pytest

SPEC = importlib.util.spec_from_file_location("r2_scope", "scripts/v15/r2_roster.py")
roster = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roster)


def fixture_rows():
    rows = []
    for split, count in [("train", 247), ("val", 82), ("test", 83), ("quarantine_consumed", 62)]:
        for _ in range(count):
            sid = str(len(rows))
            rows.append({"id": sid + "_deg1", "source_id": sid, "v11_split": split})
    return rows


def test_baseline_exception_is_explicit_and_does_not_change_p1():
    rows = fixture_rows()
    with pytest.raises(AssertionError, match="Explicit baseline"):
        roster.select_rows(rows, "fixed_baseline474")
    assert len(roster.select_rows(rows, "fixed_baseline474", True)) == 474
    for allowed in [False, True]:
        selected = roster.select_rows(rows, "p1_trainval329", allowed)
        assert len(selected) == 329
        assert {r["v11_split"] for r in selected} == {"train", "val"}
        assert not {r["id"] for r in selected} & {
            r["id"] for r in rows if r["v11_split"] in ("test", "quarantine_consumed")
        }


def test_real_locked_split_is_filtered_before_audio_access():
    selected = roster.load_roster("p1_trainval329")
    assert len(selected) == 329
    assert sum(r["v11_split"] == "train" for r in selected) == 247
    assert sum(r["v11_split"] == "val" for r in selected) == 82


@pytest.mark.parametrize("problem", ["duplicate_source", "duplicate_id", "missing", "wrong_split"])
def test_corrupt_roster_is_rejected(problem):
    rows = fixture_rows()
    if problem == "duplicate_source":
        rows[-1]["source_id"] = rows[0]["source_id"]
    elif problem == "duplicate_id":
        rows[-1]["id"] = rows[0]["id"]
    elif problem == "missing":
        rows.pop()
    else:
        rows[-1]["v11_split"] = "val"
    with pytest.raises(AssertionError):
        roster.select_rows(rows, "p1_trainval329", True)


def test_baseline_permission_cannot_authorize_another_scope():
    with pytest.raises(ValueError):
        roster.select_rows(fixture_rows(), "new_method_test83", True)


def test_r2_entrypoints_compile_before_launch():
    for name in ["full_metric_runtime", "score_r2_alt", "r2_roster"]:
        path = Path("scripts/v15") / (name + ".py")
        ast.parse(path.read_text(), filename=str(path))
