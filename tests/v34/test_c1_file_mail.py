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
