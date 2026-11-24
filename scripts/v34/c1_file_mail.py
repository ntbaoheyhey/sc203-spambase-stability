"""Deliver C1 handoffs via the shared files and repair interrupted pointer deliveries."""
import argparse
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re


COORD = Path.home() / "Documents/ChatGPT/sc203-lanes"
LANES = {"C2", "C3", "C4"}
TYPES = {"INFO", "REQUEST", "FINDING", "FREEZE", "GATE_REQUEST", "GATE_VERDICT", "MERGE_READY"}
HEADER = re.compile(r"^## (\S+) FROM C1 TO (C[234](?:,C[234])*) ID ([\w.-]+) TYPE (\w+)$", re.M)


def records(text):
    headers = list(HEADER.finditer(text))
    for index, match in enumerate(headers):
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        stamp, recipients, key, kind = match.groups()
        yield stamp, recipients.split(","), key, kind, text[match.end():end].strip()


def append_locked(file, text):
    file.seek(0, os.SEEK_END)
    file.write("\n" + text.rstrip() + "\n")
    file.flush()
    os.fsync(file.fileno())


def repair_pointer(coord, stamp, lane, key, kind):
    with (coord / f"INBOX_{lane}.md").open("r+") as inbox:
        fcntl.flock(inbox, fcntl.LOCK_EX)
        header = f"## {stamp} FROM C1 TO {lane} ID {key} TYPE {kind}"
        old = re.search(rf"^## \S+ FROM C1 TO {lane} ID {re.escape(key)} TYPE \S+$",
                        inbox.read(), re.M)
        if old:
            if old[0] != header:
                raise ValueError(f"Inbox ID collision for {lane}: {key}")
            return False
        append_locked(inbox, header + f"\n\nSee OUTBOX_C1.md, ID {key}, for the full {kind} item.")
        return True


def deliver(coord, message=None):
    """Persist the full item before pointers. Replaying identical mail is idempotent."""
    docs = coord.parent / "sc203/.worktrees/research-v5-panel/docs/v35"
    two_lanes = ((docs / "TWO_LANE_HANDOFF_20261123.md").is_file()
                 and not (docs / "FOUR_LANE_HANDOFF_20261123.md").is_file())
    active = {"C3"} if two_lanes else LANES
    with (coord / "OUTBOX_C1.md").open("r+") as outbox:
        fcntl.flock(outbox, fcntl.LOCK_EX)
        items = list(records(outbox.read()))
        if message:
            key, recipients, kind, body = message
            recipients = sorted(set(recipients))
            body = body.strip()
            if (not recipients or not set(recipients) <= active or kind not in TYPES
                    or not re.fullmatch(r"[\w.-]+", key) or not body or HEADER.search(body)):
                raise ValueError("Invalid handoff ID, recipients, type or body")
            existing = [item for item in items if item[2] == key]
            if existing:
                if len(existing) != 1 or existing[0][1:] != (recipients, key, kind, body):
                    raise ValueError(f"Conflicting handoff {key}")
            else:
                stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                header = f"## {stamp} FROM C1 TO {','.join(recipients)} ID {key} TYPE {kind}"
                append_locked(outbox, header + "\n\n" + body)
                items.append((stamp, recipients, key, kind, body))
        for stamp, recipients, key, kind, _ in items:
            for lane in recipients:
                if lane in active:
                    repair_pointer(coord, stamp, lane, key, kind)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    sub.add_parser("repair")
    send = sub.add_parser("send")
    send.add_argument("id")
    send.add_argument("type", choices=sorted(TYPES))
    send.add_argument("body", type=Path)
    send.add_argument("recipients", nargs="+", choices=sorted(LANES))
    args = parser.parse_args()
    item = None
    if args.operation == "send":
        item = (args.id, args.recipients, args.type, args.body.read_text())
    deliver(COORD, item)
