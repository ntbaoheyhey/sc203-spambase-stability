"""Guard resource use and provenance at the account-switch boundary."""

from pathlib import Path
import runpy

import pytest

from sonic_refine.common import sha, write_json


@pytest.fixture
def driver():
    return runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/continue_sweep.py"))


def completed(root, *, completed=2000, projected=8.0, remaining=12.0):
    evidence = root / "evidence"
    write_json(evidence / "b2-carry.json", {"completed": completed})
    receipt = root / "receipt.json"
    write_json(receipt, {"status": "verified", "carry_sha256": sha(evidence / "b2-carry.json"),
                         "completed": completed})
    active = {"attempt_id": "sweep-a5", "status": "COMPLETE", "budget_charged": True,
              "pending_verification": False, "verification": str(receipt),
              "verification_sha256": sha(receipt), "evidence": str(evidence)}
    write_json(root / "b2/active-run.json", active)
    projection = root / "projection.json"
    write_json(projection, {"carry_sha256": sha(evidence / "b2-carry.json"),
        "completed_clips": completed, "remaining_phase_t4_hours": remaining,
        "projected_remaining_total_t4_hours": projected,
        "decision": "within_cap_conditional_b3" if projected <= remaining else "projection_exceeds_cap"})
    write_json(root / "b2/budget-ledger.json", {"projection_path": str(projection),
        "projection_sha256": sha(projection), "remaining_phase_t4_hours": remaining})
    return active


def test_waits_for_verification_without_stealing_predecessor(tmp_path, driver):
    active = completed(tmp_path)
    active["pending_verification"] = True
    write_json(tmp_path / "b2/active-run.json", active)
    assert driver["ready"](tmp_path, "sweep-a5") is None
    with pytest.raises(ValueError, match="Unexpected active"):
        driver["ready"](tmp_path, "sweep-a6")


def test_refuses_changed_carry_and_over_budget_projection(tmp_path, driver):
    completed(tmp_path, projected=13)
    with pytest.raises(ValueError, match="exceeds"):
        driver["ready"](tmp_path, "sweep-a5")
    completed(tmp_path)
    (tmp_path / "evidence/b2-carry.json").write_text("changed")
    with pytest.raises(ValueError, match="carry changed"):
        driver["ready"](tmp_path, "sweep-a5")


def test_complete_sweep_can_reach_cp3_without_additional_gpu(tmp_path, driver):
    completed(tmp_path, completed=3264, projected=3, remaining=2)
    assert driver["ready"](tmp_path, "sweep-a5")[1]["completed"] == 3264


def test_uses_current_account_until_quota_requires_switch(driver):
    choose = driver["choose_account"]
    assert choose("aajayagh", {"aajayagh": 4, "lquangnhtt": 30}, 4) == "aajayagh"
    assert choose("aajayagh", {"aajayagh": 3.99, "lquangnhtt": 30}, 4) == "lquangnhtt"
    assert choose("lquangnhtt", {"aajayagh": 30, "lquangnhtt": 4}, 4) == "lquangnhtt"
    assert choose("lquangnhtt", {"aajayagh": 3, "lquangnhtt": 3}, 4) is None


def test_personal_assets_require_cpu_proof_tied_to_mapping(tmp_path, driver):
    base = tmp_path / "accounts/lquangnhtt"
    mapping = base / "asset-map.json"
    write_json(mapping, {"account": "lquangnhtt", "status": "verified_private", "receipts": {}})
    write_json(base / "remote-smoke-verification.json", {"account": "lquangnhtt",
        "status": "verified_assets_cpu", "asset_map_sha256": "wrong"})
    with pytest.raises(ValueError, match="CPU hash"):
        driver["verify_personal_mapping"](tmp_path, "lquangnhtt")


@pytest.fixture
def heldout_driver(monkeypatch):
    scripts = Path(__file__).parents[2] / "scripts/v5"
    monkeypatch.syspath_prepend(str(scripts))
    return runpy.run_path(str(scripts / "continue_heldout.py"))


def test_heldout_waits_for_recorded_cp3_and_rejects_changed_selection(tmp_path, heldout_driver):
    assert heldout_driver["locked_cp3"](tmp_path) is None
    summary = tmp_path / "b2/analysis/summary.json"
    write_json(summary, {"fixture": "unchanged"})
    lock = tmp_path / "b2/cp3-lock.json"
    write_json(lock, {"status": "verified_selected", "selected": [{"run_id": "fixture"}],
                     "analysis_sha256": sha(summary)})
    write_json(tmp_path / "b2/continuation/cp3-checkpoint-recorded.json",
               {"status": "recorded", "cp3_lock_sha256": sha(lock)})
    assert heldout_driver["locked_cp3"](tmp_path)["selected"]
    write_json(summary, {"fixture": "changed"})
    with pytest.raises(ValueError, match="changed after CP3"):
        heldout_driver["locked_cp3"](tmp_path)


def test_heldout_budget_gate_requires_exact_spec_and_remaining_cap(tmp_path, heldout_driver):
    lock, spec = tmp_path / "b2/cp3-lock.json", tmp_path / "b3/heldout-spec.json"
    write_json(lock, {"fixture": "lock"})
    write_json(spec, {"fixture": "spec"})
    projection = tmp_path / "projection.json"
    write_json(projection, {"phase": "b3", "cp3_lock_sha256": sha(lock), "spec_sha256": sha(spec),
        "remaining_phase_t4_hours": 4, "b3_projected_t4_hours": 5, "decision": "projection_exceeds_cap"})
    ledger = tmp_path / "b2/budget-ledger.json"
    write_json(ledger, {"projection_path": str(projection), "projection_sha256": sha(projection),
                       "remaining_phase_t4_hours": 4})
    assert heldout_driver["allowed_projection"](tmp_path) is None
    write_json(spec, {"fixture": "changed"})
    with pytest.raises(ValueError, match="locks and ledger"):
        heldout_driver["allowed_projection"](tmp_path)


def test_no_selection_finalizes_without_heldout_preparation(tmp_path, heldout_driver, monkeypatch):
    implementation = heldout_driver["HeldoutDriver"]
    monkeypatch.setitem(implementation.execute.__globals__, "locked_cp3",
                        lambda root: {"status": "verified_no_selection", "selected": []})
    instance = implementation(tmp_path)
    observed = []
    monkeypatch.setattr(instance, "finalize", lambda lock: observed.append(lock["status"]))
    monkeypatch.setattr(instance, "run", lambda *args, **kwargs: pytest.fail("Unexpected held-out execution"))
    instance.execute()
    assert observed == ["verified_no_selection"]
