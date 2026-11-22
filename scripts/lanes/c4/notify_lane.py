"""Deliver C4 file mail durably, outbox first, and recover missing inbox pointers."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re

LANES = {"C1", "C2", "C3"}
KINDS = {"INFO", "ACK", "REJECT", "FINDING", "MERGE_READY", "FREEZE", "CHANGE_REQUEST", "REQUEST"}
HEADER = re.compile(
    r"^## ([^\s]+) FROM C4 TO (C[1-3](?:,C[1-3])*) ID (C4-[\w.-]+) TYPE ([\w-]+)[ \t]*$",
    re.MULTILINE,
)


@contextmanager
def locked(path):
    with path.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        yield stream


def write_entry(stream, stamp, recipients, message_id, kind, body):
    stream.seek(0, os.SEEK_END)
    stream.write(f"\n## {stamp} FROM C4 TO {recipients} ID {message_id} TYPE {kind}\n\n{body.rstrip()}\n")
    stream.flush()
    os.fsync(stream.fileno())


def received(stream, lane, message_id):
    stream.seek(0)
    return any(message_id == match[3] and lane in match[2].split(",")
               for match in HEADER.finditer(stream.read()))


def inbox_ids(lane):
    """Include legacy full items and new pointers under the same stable IDs."""
    path = Path.home() / "Documents/ChatGPT/sc203-lanes" / f"INBOX_{lane}.md"
    if not path.is_file():
        return set()
    with path.open(encoding="utf-8") as inbox:
        fcntl.flock(inbox, fcntl.LOCK_SH)
        return {m[3] for m in HEADER.finditer(inbox.read()) if lane in m[2].split(",")}


def pointer(directory, stamp, lane, message_id, kind):
    with locked(directory / f"INBOX_{lane}.md") as inbox:
        if received(inbox, lane, message_id):
            return False
        write_entry(inbox, stamp, lane, message_id, kind, f"Xem OUTBOX_C4.md, ID {message_id}.")
    return True


def entries(text):
    headings = list(HEADER.finditer(text))
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        yield (*match.groups(), text[match.end():end].strip())


def recover():
    """Run on wake, including after a crash between the outbox and any inbox."""
    directory = Path.home() / "Documents/ChatGPT/sc203-lanes"
    repaired = 0
    with locked(directory / "OUTBOX_C4.md") as outbox:
        for stamp, recipients, message_id, kind, _ in entries(outbox.read()):
            for lane in recipients.split(","):
                repaired += pointer(directory, stamp, lane, message_id, kind)
    return repaired


def append(lane, message_id, kind, body, *, initial_supplement=""):
    """Include a supplement on first publication and preserve an exact earlier unsupplemented item on replay."""
    original = body.strip()
    message = original + "\n\n" + initial_supplement.strip() if initial_supplement.strip() else original
    recipients = sorted({lane} if isinstance(lane, str) else set(lane))
    if (not recipients or not set(recipients) <= LANES or not re.fullmatch(r"C4-[\w.-]+", message_id)
            or kind not in KINDS or not original or HEADER.search(message)):
        raise ValueError("Invalid C4 lane mail")
    directory = Path.home() / "Documents/ChatGPT/sc203-lanes"
    with locked(directory / "OUTBOX_C4.md") as outbox:
        existing = {target: (stamp, saved_kind, saved_body)
                    for stamp, targets, mid, saved_kind, saved_body in entries(outbox.read())
                    if mid == message_id for target in targets.split(",")}
        new = []
        for target in recipients:
            if target in existing:
                if existing[target][1:] not in ((kind, message), (kind, original)):
                    raise ValueError(f"Conflicting mail for {target}, ID {message_id}")
                continue
            # Legacy full deliveries are already complete. Never replay them as new.
            with locked(directory / f"INBOX_{target}.md") as inbox:
                if not received(inbox, target, message_id):
                    new.append(target)
        if new:
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            write_entry(outbox, stamp, ",".join(new), message_id, kind, message)
            existing.update({target: (stamp, kind, message) for target in new})
        delivered = False
        for target in recipients:
            if target in existing:
                delivered |= pointer(directory, existing[target][0], target, message_id, kind)
        return delivered


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", help="C1,C2,C3 or recover")
    parser.add_argument("message_id", nargs="?")
    parser.add_argument("kind", nargs="?")
    parser.add_argument("body_file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.lane == "recover":
        print(recover())
    elif args.body_file:
        print(append(args.lane.split(","), args.message_id, args.kind, args.body_file.read_text()))
    else:
        parser.error("Supply recipient(s), message ID, kind and body file")
