"""Append a C2 handoff before its recipient pointer and repair interrupted deliveries."""
import argparse
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re

COORD = Path.home() / "Documents/ChatGPT/sc203-lanes"
HEADER = re.compile(r"^## (\S+) FROM C2 TO (C[134]) ID ([\w.-]+) TYPE ([\w-]+)$", re.M)


def entries(text, only=None):
    headings = list(re.finditer(r"^## .+$", text, re.M))
    result = {}
    for index, heading in enumerate(headings):
        match = HEADER.fullmatch(heading.group())
        if match:
            stamp, recipient, item_id, kind = match.groups()
            end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
            key = (recipient, item_id)
            if only is not None and key != only:
                continue
            if key in result:
                raise ValueError(f"Duplicate C2 file item {key}")
            result[key] = (stamp, kind, text[heading.end():end].strip())
    return result


def append_record(path, recipient, item_id, kind, body, stamp):
    with path.open("a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        old = entries(f.read(), only=(recipient, item_id)).get((recipient, item_id))
        if old:
            if (old[1], old[2]) != (kind, body):
                raise ValueError(f"Conflicting content for {recipient}/{item_id}")
            return old[0]
        f.write(f"\n## {stamp} FROM C2 TO {recipient} ID {item_id} TYPE {kind}\n\n{body}\n")
        f.flush()
        os.fsync(f.fileno())
        return stamp


def pointer(directory, recipient, item_id, kind, stamp):
    body = f"See OUTBOX_C2.md, ID {item_id}, for the full {kind} item addressed to {recipient}."
    append_record(directory / f"INBOX_{recipient}.md", recipient, item_id, kind, body, stamp)


def deliver(directory, recipient, item_id, kind, body):
    if recipient not in ("C1", "C3", "C4") or not re.fullmatch(r"[\w.-]+", item_id) or not re.fullmatch(r"[\w-]+", kind):
        raise ValueError("Expected an existing peer lane, a stable ID and an item type")
    body = body.strip()
    if not body or re.search(r"^## ", body, re.M):
        raise ValueError("One nonempty mailbox item required")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = append_record(directory / "OUTBOX_C2.md", recipient, item_id, kind, body, stamp)
    pointer(directory, recipient, item_id, kind, stamp)


def recover(directory):
    with (directory / "OUTBOX_C2.md").open(encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        outgoing = entries(f.read())
    for (recipient, item_id), (stamp, kind, _) in outgoing.items():
        pointer(directory, recipient, item_id, kind, stamp)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recover", action="store_true")
    parser.add_argument("--to", choices=["C1","C3","C4"])
    parser.add_argument("--id")
    parser.add_argument("--type")
    parser.add_argument("--body-file", type=Path)
    args=parser.parse_args()
    if args.recover:
        recover(COORD)
    elif all([args.to, args.id, args.type, args.body_file]):
        deliver(COORD,args.to,args.id,args.type,args.body_file.read_text())
    else:
        parser.error("Pass --recover or all four delivery arguments")
