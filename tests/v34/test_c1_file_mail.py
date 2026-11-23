from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest


script = Path(__file__).resolve().parents[2] / "scripts/v34/c1_file_mail.py"
spec = spec_from_file_location("c1_file_mail", script)
mail = module_from_spec(spec)
spec.loader.exec_module(mail)


def test_resume_after_only_one_recipient_pointer(tmp_path):
    (tmp_path / "OUTBOX_C1.md").write_text("# Outbox\n")
    (tmp_path / "INBOX_C2.md").write_text("# Inbox\n")
    item = ("C1-fixture", ["C2", "C3"], "REQUEST", "Use the pinned 24-track roster.")
    with pytest.raises(FileNotFoundError):
        mail.deliver(tmp_path, item)
    (tmp_path / "INBOX_C3.md").write_text("# Inbox\n")
    mail.deliver(tmp_path)
    mail.deliver(tmp_path, item)
    for name in ("OUTBOX_C1.md", "INBOX_C2.md", "INBOX_C3.md"):
        assert (tmp_path / name).read_text().count("## ") == 1
    with pytest.raises(ValueError, match="Conflicting"):
        mail.deliver(tmp_path, (*item[:3], "Different evidence."))


def test_cutover_repairs_only_active_recipient_and_preserves_producer_id(tmp_path):
    coord = tmp_path / "sc203-lanes"
    coord.mkdir()
    handoff = tmp_path / "sc203/.worktrees/research-v5-panel/docs/v35/TWO_LANE_HANDOFF_20261123.md"
    handoff.parent.mkdir(parents=True)
    handoff.touch()
    retired = "## 2026-11-22T00:00:00Z FROM C1 TO C2 ID C1-old TYPE INFO\n\nOld item.\n"
    (coord / "OUTBOX_C1.md").write_text(retired)
    (coord / "INBOX_C3.md").touch()
    item = ("C4-VAL-v034-fixture", ["C3"], "REQUEST", "Read the released comparator manifest.")
    mail.deliver(coord, item)
    mail.deliver(coord, item)
    assert (coord / "INBOX_C3.md").read_text().count("ID C4-VAL-v034-fixture TYPE REQUEST") == 1
    assert not (coord / "INBOX_C2.md").exists()
    with pytest.raises(ValueError, match="Invalid handoff"):
        mail.deliver(coord, ("C1-new", ["C4"], "INFO", "An inactive recipient."))


def test_blend_delivery_keeps_its_key_through_cutover(tmp_path, monkeypatch):
    producer_file = script.parents[1] / "lanes/c4/notify_lane.py"
    producer_spec = spec_from_file_location("producer_file_mail", producer_file)
    producer = module_from_spec(producer_spec)
    producer_spec.loader.exec_module(producer)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    coord = tmp_path / "Documents/ChatGPT/sc203-lanes"
    coord.mkdir(parents=True)
    root = coord.parent / "sc203/.worktrees/research-v5-panel"
    (root / "docs/v35").mkdir(parents=True)
    (root / "docs/v35/TWO_LANE_HANDOFF_20261123.md").touch()
    (root / "scripts/v34").mkdir(parents=True)
    (root / "scripts/v34/c1_file_mail.py").symlink_to(script)
    for name in ("OUTBOX_C1.md", "OUTBOX_C4.md", "INBOX_C3.md"):
        (coord / name).touch()
    key = "C4-VAL-v034-fixture"
    assert producer.append("C3", key, "REQUEST", "Released manifest.")
    assert not producer.append("C3", key, "REQUEST", "Released manifest.")
    assert "FROM C1 TO C3" in (coord / "OUTBOX_C1.md").read_text()
    assert (coord / "OUTBOX_C4.md").read_bytes() == b""
    assert producer.inbox_ids("C3") == {key}
    (coord / "INBOX_C3.md").write_text("")
    assert producer.append("C3", key, "REQUEST", "Released manifest.")
    assert (coord / "OUTBOX_C1.md").read_text().count("## ") == 1

    # Resume four chats in the same mailboxes, including an interrupted legacy delivery.
    (root / "docs/v35/FOUR_LANE_HANDOFF_20261123.md").touch()
    for name in ("INBOX_C1.md", "INBOX_C2.md", "INBOX_C4.md"):
        (coord / name).touch()
    (coord / "INBOX_C3.md").write_text("")
    assert producer.append("C3", key, "REQUEST", "Released manifest.", initial_supplement="Coverage.")
    assert not producer.append("C3", key, "REQUEST", "Released manifest.")
    with pytest.raises(ValueError, match="Conflicting forwarded"):
        producer.append("C3", key, "REQUEST", "Another manifest.")
    assert not (coord / "OUTBOX_C4.md").read_text()
    (coord / "INBOX_C3.md").write_text("")
    assert producer.recover() == 1
    assert producer.recover() == 0
    assert "OUTBOX_C1.md" in (coord / "INBOX_C3.md").read_text()

    direct = "C4-VAL-v042-fixture"
    assert producer.append(["C1", "C2", "C3"], direct, "REQUEST", "New release.")
    assert not producer.append(["C1", "C2", "C3"], direct, "REQUEST", "New release.")
    (coord / "INBOX_C2.md").write_text("")
    assert producer.recover() == 1
    assert producer.inbox_ids("C3") == {key, direct}
    assert (coord / "OUTBOX_C4.md").read_text().count("## ") == 1
    item = ("C1-release", ["C2", "C3", "C4"], "INFO", "Transfer complete.")
    mail.deliver(coord, item)
    mail.deliver(coord, item)
    for lane in item[1]:
        assert (coord / f"INBOX_{lane}.md").read_text().count("ID C1-release TYPE") == 1
